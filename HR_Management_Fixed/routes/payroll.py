from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db

payroll_bp = Blueprint('payroll', __name__, url_prefix='/payroll')

@payroll_bp.route('/')
def index():
    if 'user_id' not in session or session.get('role') != 'HR':
        flash('Access denied.', 'danger')
        return redirect(url_for('dashboard'))
        
    db = get_db()
    employees = db.collection('employees').stream()
    payroll_data = []
    
    from datetime import datetime
    month_id = datetime.now().strftime('%Y%m')
    
    for emp in employees:
        data = emp.to_dict()
        emp_id = emp.id
        data['id'] = emp_id
        
        # Check if payroll is already processed for this month
        payroll_id = f"PR-{month_id}-{emp_id}"
        payroll_doc = db.collection('Payroll').document(payroll_id).get()
        
        if payroll_doc.exists:
            data['payment_status'] = 'Paid'
        else:
            data['payment_status'] = 'Pending'

        # Safe salary handling
        try:
            salary = float(data.get('salary', 0))
        except (ValueError, TypeError):
            salary = 0.0
            
        data['salary'] = salary
        data['tax'] = salary * 0.1
        data['net_salary'] = salary - data['tax']
        
        # Include bank details for HR verification
        data['bank_name'] = data.get('bank_name', 'Not Set')
        data['account_no'] = data.get('account_no', 'Not Set')
        data['ifsc_code'] = data.get('ifsc_code', 'Not Set')
        
        payroll_data.append(data)
        
    return render_template('payroll.html', payroll=payroll_data)

@payroll_bp.route('/process', methods=['POST'])
def process():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    from datetime import datetime
    month_year = datetime.now().strftime('%B %Y') # e.g. May 2024
    month_id = datetime.now().strftime('%Y%m')    # e.g. 202405
    
    employees = db.collection('employees').stream()
    processed_count = 0
    
    for emp in employees:
        data = emp.to_dict()
        emp_id = emp.id
        
        try:
            salary = float(data.get('salary', 0))
        except (ValueError, TypeError):
            salary = 0.0
            
        tax = salary * 0.1
        net_salary = salary - tax
        
        # Create payroll record
        payroll_id = f"PR-{month_id}-{emp_id}"
        db.collection('Payroll').document(payroll_id).set({
            'emp_id': emp_id,
            'emp_name': data.get('name'),
            'month': month_year,
            'base_salary': salary,
            'tax': tax,
            'net_salary': net_salary,
            'status': 'Paid',
            'processed_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        # Create notification for employee
        db.collection('Notifications').add({
            'user_id': emp_id,
            'title': 'Salary Credited',
            'message': f"Your salary of ₹{net_salary:,.2f} for {month_year} has been successfully credited.",
            'type': 'success',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        processed_count += 1
        
    flash('Payroll processed and digital payments initiated!', 'success')
    return redirect(url_for('payroll.index'))

@payroll_bp.route('/update_bank_details', methods=['POST'])
def update_bank_details():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    emp_id = request.form.get('emp_id')
    bank_name = request.form.get('bank_name')
    account_no = request.form.get('account_no')
    ifsc_code = request.form.get('ifsc_code')
    
    db = get_db()
    try:
        db.collection('employees').document(emp_id).update({
            'bank_name': bank_name,
            'account_no': account_no,
            'ifsc_code': ifsc_code
        })
        flash('Bank details updated successfully!', 'success')
    except Exception as e:
        flash(f'Error updating bank details: {e}', 'danger')
        
    return redirect(url_for('payroll.index'))
        
@payroll_bp.route('/update_salary', methods=['POST'])
def update_salary():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    emp_id = request.form.get('emp_id')
    new_salary = request.form.get('salary')
    
    db = get_db()
    try:
        db.collection('employees').document(emp_id).update({
            'salary': float(new_salary)
        })
        flash('Salary updated successfully!', 'success')
    except Exception as e:
        flash(f'Error updating salary: {e}', 'danger')
        
    flash('Salary updated successfully!', 'success')
    return redirect(url_for('payroll.index'))

@payroll_bp.route('/reset_month')
def reset_month():
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    from datetime import datetime
    month_id = datetime.now().strftime('%Y%m')
    
    payroll_ref = db.collection('Payroll').stream()
    count = 0
    for doc in payroll_ref:
        if doc.id.startswith(f"PR-{month_id}"):
            doc.reference.delete()
            count += 1
            
    flash(f'Reset successful! {count} records cleared for this month.', 'warning')
    return redirect(url_for('payroll.index'))
