from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db
import csv
import io
import bcrypt
from datetime import datetime

teams_bp = Blueprint('teams', __name__, url_prefix='/teams')

@teams_bp.route('/')
def index():
    if 'user_id' not in session or session.get('role') != 'HR':
        flash('Access denied. HR Admin only.', 'danger')
        return redirect(url_for('dashboard'))
        
    db = get_db()
    employees_ref = db.collection('employees').stream()
    employees = []
    for emp in employees_ref:
        emp_data = emp.to_dict()
        emp_data['id'] = emp.id
        employees.append(emp_data)
        
    # Get designations from the new Designations collection
    des_ref = db.collection('Designations').stream()
    designations = [d.to_dict().get('title') for d in des_ref]
    
    return render_template('teams.html', employees=employees, designations=sorted(list(designations)))

@teams_bp.route('/add', methods=['POST'])
def add():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    name = request.form.get('name')
    phone = request.form.get('phone')
    position = request.form.get('position')
    new_position = request.form.get('new_position') # If user adds a new one
    
    final_position = new_position if new_position else position
    role = request.form.get('role', 'Employee')
    if not final_position:
        flash('Please provide a designation', 'warning')
        return redirect(url_for('teams.index'))

    db = get_db()
    
    try:
        # Save new designation if needed
        if new_position:
            doc_id = new_position.replace(' ', '_').upper()
            db.collection('Designations').document(doc_id).set({
                'title': new_position,
                'code': new_position[:2].upper()
            })
            
        # Determine collection and ID prefix based on role
        if role == 'HR':
            collection_name = 'users-hr'
            prefix = 'HR'
        else:
            collection_name = 'users-emp'
            prefix = final_position[:2].upper() if final_position else 'EM'
        
        # Get count from collection
        existing_count = len(list(db.collection(collection_name).stream()))
        custom_id = f"{prefix}{existing_count + 1:04d}"
        
        # Password is phone number
        hashed_pw = bcrypt.hashpw(phone.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # 1. Create User Account in the appropriate collection
        db.collection(collection_name).document(custom_id).set({
            'username': custom_id,
            'password': hashed_pw,
            'role': role,
            'phone': phone,
            'designation': final_position
        })
        
        # 2. Create Employee Profile in Employees collection
        db.collection('employees').document(custom_id).set({
            'user_id': custom_id,
            'name': name,
            'phone': phone,
            'position': final_position,
            'department': 'General', # Default
            'join_date': request.form.get('join_date', ''),
            'role': role
        })
        
        flash(f'{role} {name} added! Login ID: {custom_id}, Password: {phone}', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        
    return redirect(url_for('teams.index'))

@teams_bp.route('/send_notif', methods=['POST'])
def send_notif():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    title = request.form.get('title')
    message = request.form.get('message')
    
    db = get_db()
    db.collection('Notifications').add({
        'title': title,
        'message': message,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'sender': session.get('username'),
        'type': 'broadcast'
    })
    
    flash('Notification broadcasted successfully!', 'success')
    return redirect(url_for('teams.index'))

@teams_bp.route('/delete/<emp_id>')
def delete(emp_id):
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    try:
        # 1. Delete from Employees collection
        db.collection('employees').document(emp_id).delete()
        # 2. Try deleting from Users-Emp
        db.collection('users-emp').document(emp_id).delete()
        # 3. Try deleting from Users-HR (in case an HR user is being removed)
        db.collection('users-hr').document(emp_id).delete()
        flash('Employee/Admin deleted successfully', 'success')
    except Exception as e:
        flash(f'Error deleting employee: {e}', 'danger')
        
    return redirect(url_for('teams.index'))

@teams_bp.route('/export')
def export():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    employees_ref = db.collection('employees').stream()
    
    import csv
    from io import StringIO
    from flask import make_response
    
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['Employee ID', 'Name', 'Phone', 'Designation', 'Department', 'Join Date'])
    
    for emp in employees_ref:
        data = emp.to_dict()
        cw.writerow([
            emp.id,
            data.get('name', ''),
            data.get('phone', ''),
            data.get('position', ''),
            data.get('department', ''),
            data.get('join_date', '')
        ])
    
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=employees_export.csv"
    output.headers["Content-type"] = "text/csv"
    return output
