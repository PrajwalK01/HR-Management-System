from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db
import os

expenses_bp = Blueprint('expenses', __name__, url_prefix='/expenses')

@expenses_bp.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    db = get_db()
    user_id = session.get('user_id')
    role = session.get('role')
    
    if role == 'HR':
        # HR sees all expenses
        expenses_ref = db.collection('Expenses').stream()
    else:
        # Employees only see their own expenses
        expenses_ref = db.collection('Expenses').where('user_id', '==', user_id).stream()
        
    expenses = []
    for exp in expenses_ref:
        data = exp.to_dict()
        data['id'] = exp.id
        expenses.append(data)
        
    return render_template('expenses.html', expenses=expenses)

@expenses_bp.route('/add', methods=['POST'])
def add():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    db = get_db()
    user_id = session.get('user_id')
    username = session.get('username')
    
    if not user_id:
        flash('Session error: User ID missing. Please login again.', 'danger')
        return redirect(url_for('auth.login'))

    db.collection('Expenses').add({
        'user_id': user_id,
        'username': username,
        'category': request.form.get('category'),
        'amount': float(request.form.get('amount', 0)),
        'date': request.form.get('date'),
        'status': 'Pending',
        'created_at': os.getenv('CURRENT_TIME', '2026-05-07T13:38:40+05:30') # added timestamp
    })
    flash('Expense claim submitted successfully!', 'success')
    return redirect(url_for('expenses.index'))

@expenses_bp.route('/approve/<expense_id>')
def approve(expense_id):
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    exp_doc = db.collection('Expenses').document(expense_id).get()
    if exp_doc.exists:
        data = exp_doc.to_dict()
        db.collection('Expenses').document(expense_id).update({'status': 'Approved'})
        
        # Notify employee
        from datetime import datetime
        db.collection('Notifications').add({
            'user_id': data.get('user_id'),
            'title': 'Expense Approved',
            'message': f"Your expense claim for ₹{data.get('amount'):,.2f} ({data.get('category')}) has been approved.",
            'type': 'success',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        flash('Expense claim approved!', 'success')
    return redirect(url_for('expenses.index'))

@expenses_bp.route('/reject/<expense_id>')
def reject(expense_id):
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    exp_doc = db.collection('Expenses').document(expense_id).get()
    if exp_doc.exists:
        data = exp_doc.to_dict()
        db.collection('Expenses').document(expense_id).update({'status': 'Rejected'})
        
        # Notify employee
        from datetime import datetime
        db.collection('Notifications').add({
            'user_id': data.get('user_id'),
            'title': 'Expense Rejected',
            'message': f"Your expense claim for ₹{data.get('amount'):,.2f} ({data.get('category')}) has been rejected.",
            'type': 'danger',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        flash('Expense claim rejected.', 'warning')
    return redirect(url_for('expenses.index'))
