from db import get_db
import bcrypt

def seed_database():
    db = get_db()
    
    # Force overwrite admin to ensure clean password hash and ID
    password = "admin".encode('utf-8')
    hashed = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')
    
    users_ref = db.collection('users-hr')
    users_ref.document('HR-0001').set({
        'username': 'admin',
        'password': hashed,
        'role': 'HR'
    })
    print("Default HR Admin created/updated: admin / admin (Role: HR, ID: HR-0001)")

if __name__ == '__main__':
    seed_database()
