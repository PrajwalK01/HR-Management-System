from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from db import get_db
import bcrypt

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        db = get_db()
        import concurrent.futures
        
        def check_collection(coll_name):
            return db.collection(coll_name).where('username', '==', username).limit(1).get()

        # Run queries in parallel to speed up login
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future_hr = executor.submit(check_collection, 'users-hr')
            future_emp = executor.submit(check_collection, 'users-emp')
            
            hr_query = future_hr.result()
            emp_query = future_emp.result()

        user_doc = None
        user_data = None
        
        if hr_query:
            user_doc = hr_query[0]
            user_data = user_doc.to_dict()
        elif emp_query:
            user_doc = emp_query[0]
            user_data = user_doc.to_dict()
        
        if user_doc:
            db_password = str(user_data.get('password', ''))
            
            is_valid = False
            try:
                # First try secure bcrypt check
                if bcrypt.checkpw(password.encode('utf-8'), db_password.encode('utf-8')):
                    is_valid = True
            except (ValueError, AttributeError):
                # Fallback for manually entered plaintext or non-string passwords in Firebase Console
                if password == db_password:
                    is_valid = True
            
            if is_valid:
                session['user_id'] = user_doc.id
                session['username'] = user_data.get('username')
                session['role'] = user_data.get('role')
                
                flash(f"Logged in successfully as {user_data.get('role')}.", 'success')
                return redirect(url_for('dashboard'))
                
        flash('Invalid username or password', 'danger')
        
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


