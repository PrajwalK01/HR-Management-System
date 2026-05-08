from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db

leaves_bp = Blueprint('leaves', __name__, url_prefix='/leaves')

@leaves_bp.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    db = get_db()
    user_id = session.get('user_id')
    role = session.get('role')
    
    if role == 'HR':
        # HR sees all leaves
        leaves_ref = db.collection('Leaves').stream()
    else:
        # Employees only see their own leaves
        leaves_ref = db.collection('Leaves').where('user_id', '==', user_id).stream()
        
    leaves = []
    for leaf in leaves_ref:
        data = leaf.to_dict()
        data['id'] = leaf.id
        leaves.append(data)
        
    return render_template('leaves.html', leaves=leaves)

@leaves_bp.route('/apply', methods=['POST'])
def apply():
    db = get_db()
    db.collection('Leaves').add({
        'user_id': session.get('user_id'),
        'username': session.get('username'),
        'type': request.form.get('type'),
        'start_date': request.form.get('start_date'),
        'end_date': request.form.get('end_date'),
        'status': 'Pending'
    })
    flash('Leave application submitted!', 'success')
    return redirect(url_for('leaves.index'))

@leaves_bp.route('/approve/<leave_id>')
def approve(leave_id):
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    db.collection('Leaves').document(leave_id).update({'status': 'Approved'})
    flash('Leave request approved!', 'success')
    return redirect(url_for('leaves.index'))

@leaves_bp.route('/reject/<leave_id>')
def reject(leave_id):
    if 'user_id' not in session or session.get('role') != 'HR':
        return redirect(url_for('dashboard'))
        
    db = get_db()
    db.collection('Leaves').document(leave_id).update({'status': 'Rejected'})
    flash('Leave request rejected!', 'warning')
    return redirect(url_for('leaves.index'))
