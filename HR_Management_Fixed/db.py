import firebase_admin
from firebase_admin import credentials, firestore
import os

# Initialize Firebase only once
if not firebase_admin._apps:
    cred = credentials.Certificate(os.path.join(os.path.dirname(__file__), 'firebase_key.json'))
    firebase_admin.initialize_app(cred)

def get_db():
    return firestore.client()
