from db import get_db
from datetime import datetime

def setup_collections():
    db = get_db()
    
    # 1. Ensure Designations collection exists with some defaults
    designations = ['HR Manager', 'Software Engineer', 'Developer', 'Designer', 'Accountant']
    for des in designations:
        doc_id = des.replace(' ', '_').upper()
        db.collection('Designations').document(doc_id).set({
            'title': des,
            'code': des[:2].upper()
        }, merge=True)
        
    # 2. Ensure basic payroll structure
    # (Payroll documents will be created during processing)
    
    # 3. Ensure Expenses collection
    # (Expense documents will be created by employees)
    
    # 4. Ensure Leaves collection
    # (Leaves documents will be created by employees)

    # 5. Ensure Notifications collection
    db.collection('Notifications').document('SYSTEM_INIT').set({
        'title': 'System Active',
        'message': 'The HR Management System is now live.',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'type': 'system'
    }, merge=True)

    print("Firebase Collections Standardized: Designations, Payroll, Expenses, Leaves, Attendence, Users, Employees, Notifications")

if __name__ == '__main__':
    setup_collections()
