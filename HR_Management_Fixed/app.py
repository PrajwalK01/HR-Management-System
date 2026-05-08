from flask import Flask, render_template, redirect, url_for, session
import os
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Import routes
from routes.auth import auth_bp
from routes.employees import employees_bp
from routes.attendance import attendance_bp
from routes.teams import teams_bp
from routes.payroll import payroll_bp
from routes.leaves import leaves_bp
from routes.expenses import expenses_bp

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(employees_bp)
app.register_blueprint(attendance_bp)
app.register_blueprint(teams_bp)
app.register_blueprint(payroll_bp)
app.register_blueprint(leaves_bp)
app.register_blueprint(expenses_bp)

@app.context_processor
def inject_notifications():
    if 'user_id' not in session:
        return {'notifications': []}
    
    from db import get_db
    db = get_db()
    user_id = session.get('user_id')
    # Fetch notifications without server-side ordering to avoid index requirement
    notifs = db.collection('Notifications').where('user_id', '==', user_id).limit(20).stream()
    
    # Sort in memory and take the latest 5
    notification_list = sorted(
        [n.to_dict() for n in notifs], 
        key=lambda x: x.get('timestamp', ''), 
        reverse=True
    )[:5]
    
    return {'notifications': notification_list}

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('auth.login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    from db import get_db
    db = get_db()
    
    if session.get('role') == 'HR':
        # HR Dashboard
        total_employees = len(list(db.collection('employees').stream()))
        total_att = len(list(db.collection('Attendence').stream()))  # consistent collection name
        pending_leaves = len(list(db.collection('Leaves').where('status', '==', 'Pending').stream()))

        stats = {
            'total_employees': total_employees,
            'total_attendance': total_att,
            'pending_leaves': pending_leaves
        }
        return render_template('dashboard.html', stats=stats)

    else:
        # ✅ FIX: employee profile lookup
        emp_id = session.get('user_id')

        # Look up employee using the document ID (same as user_id stored in session)
        emp_doc = db.collection('employees').document(emp_id).get()

        if not emp_doc.exists:
            # ✅ FIX: also try searching by user_id field as fallback
            emp_query = db.collection('employees').where('user_id', '==', emp_id).limit(1).get()
            if emp_query:
                emp_doc = emp_query[0]
                emp_data = emp_doc.to_dict()
            else:
                # Still not found — show helpful error
                return render_template('employee_dashboard.html',
                    emp={'name': session.get('username', 'Unknown'), 'position': 'N/A', 'phone': 'N/A', 'join_date': 'N/A'},
                    attendance=[],
                    salary=0.0,
                    error="Employee profile incomplete. Please contact HR to complete your profile setup."
                )
        else:
            emp_data = emp_doc.to_dict()

        # ✅ FIX: consistent collection name 'Attendence' everywhere
        attendance_stream = db.collection('Attendence').stream()
        att_list = []
        for doc in attendance_stream:
            doc_data = doc.to_dict()
            # Bulk attendance docs store emp_id as key with status as value
            if emp_id in doc_data:
                att_list.append({
                    'date': doc_data.get('date', doc.id),
                    'status': doc_data.get(emp_id, 'Present')
                })

        # Fetch Payroll History
        payroll_stream = db.collection('Payroll').where('emp_id', '==', emp_id).stream()
        payroll_history = []
        for doc in payroll_stream:
            p_data = doc.to_dict()
            p_data['id'] = doc.id
            payroll_history.append(p_data)

        try:
            salary = float(emp_data.get('salary', 0))
        except (ValueError, TypeError):
            salary = 0.0

        return render_template('employee_dashboard.html', 
            emp=emp_data, 
            attendance=att_list, 
            payroll_history=payroll_history,
            salary=salary, 
            error=None)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
