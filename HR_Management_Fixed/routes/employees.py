from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db
import bcrypt

employees_bp = Blueprint('employees', __name__, url_prefix='/employees')

@employees_bp.route('/')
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
    
    return render_template('employees.html', employees=employees)

@employees_bp.route('/add', methods=['GET', 'POST'])
def add():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        department = request.form.get('department')
        position = request.form.get('position')
        salary = request.form.get('salary')
        join_date = request.form.get('join_date')
        
        username = request.form.get('username')
        role = request.form.get('role', 'Employee')
        password = phone  # Password is auto-set to phone number
        
        db = get_db()
        
        try:
            # Determine collection and ID prefix based on role
            if role == 'HR':
                collection_name = 'users-hr'
                id_prefix = 'HR'
            else:
                collection_name = 'users-emp'
                id_prefix = 'EMP'

            # Generate custom ID
            existing_count = len(list(db.collection(collection_name).stream()))
            new_user_id = f"{id_prefix}-{(existing_count + 1):06d}"
            
            # 1. Create user account with custom ID in the appropriate collection
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=10)).decode('utf-8')
            user_ref = db.collection(collection_name).document(new_user_id)
            user_ref.set({
                'username': username,
                'password': hashed,
                'role': role,
                'email': email,
                'designation': position
            })
            
            # 2. Add employee details linked to user with same custom ID
            db.collection('employees').document(new_user_id).set({
                'user_id': new_user_id,
                'name': name,
                'email': email,
                'phone': phone,
                'department': department,
                'position': position,
                'salary': salary,
                'join_date': join_date,
                'role': role,
                'bank_name': request.form.get('bank_name'),
                'account_no': request.form.get('account_no'),
                'ifsc_code': request.form.get('ifsc_code')
            })
            
            flash(f'{role} added successfully with ID {new_user_id}. Password is set to phone number.', 'success')
            return redirect(url_for('employees.index'))
        except Exception as e:
            flash(f"Error adding employee: {e}", 'danger')
            
    return render_template('add_employee.html')
