from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db
from datetime import datetime

attendance_bp = Blueprint('attendance', __name__, url_prefix='/attendance')

@attendance_bp.route('/')
def index():
    if 'user_id' not in session or session.get('role') != 'HR':
        flash('Access denied. HR Admin only.', 'danger')
        return redirect(url_for('dashboard'))
        
    db = get_db()
    # Fetch all employees
    employees_ref = db.collection('employees').stream()
    employees = []
    
    today_dt = datetime.now()
    today_str = today_dt.strftime('%Y-%m-%d')
    doc_id = f"AT-{today_dt.strftime('%Y%m%d')}"
    
    # Fetch today's bulk document
    today_doc = db.collection('Attendence').document(doc_id).get()
    att_data = today_doc.to_dict() if today_doc.exists else {}

    for emp in employees_ref:
        emp_data = emp.to_dict()
        emp_data['id'] = emp.id
        emp_data['today_status'] = att_data.get(emp.id, 'Unmarked')
        employees.append(emp_data)
    
    return render_template('attendance.html', employees=employees, today=today_dt.strftime('%d %B %Y'))

@attendance_bp.route('/mark', methods=['POST'])
def mark():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    today_dt = datetime.now()
    doc_id = f"AT-{today_dt.strftime('%Y%m%d')}"
    
    # Collect all statuses from form
    new_attendance = {}
    for key, value in request.form.items():
        if key.startswith('status_'):
            emp_id = key.replace('status_', '')
            new_attendance[emp_id] = value
            
    try:
        # Save to collection 'Attendence' with ID 'AT-YYYYMMDD'
        db.collection('Attendence').document(doc_id).set({
            'date': today_dt.strftime('%Y-%m-%d'),
            'marked_by': session.get('username'),
            **new_attendance
        }, merge=True)
        
        flash(f'Attendance recorded in {doc_id} successfully', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        
    return redirect(url_for('attendance.index'))
