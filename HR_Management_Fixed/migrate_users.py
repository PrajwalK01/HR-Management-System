from db import get_db

def migrate_users():
    db = get_db()
    users_ref = db.collection('users').stream()
    
    for user in users_ref:
        data = user.to_dict()
        role = data.get('role')
        
        if role == 'HR':
            new_coll = 'users-hr'
        else:
            new_coll = 'users-emp'
            
        print(f"Migrating {user.id} ({role}) to {new_coll}...")
        db.collection(new_coll).document(user.id).set(data)
        # Optionally delete from old collection after verifying
        # db.collection('users').document(user.id).delete()

if __name__ == '__main__':
    migrate_users()
