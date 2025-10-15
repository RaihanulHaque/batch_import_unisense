import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from faker import Faker
import csv
import uuid
from app.database import SessionLocal, init_db
from app.models import User
from datetime import datetime

fake = Faker()

def create_test_users():
    '''Create 3 test users in the database'''
    db = SessionLocal()
    
    try:
        # Initialize database
        init_db()
        
        users_data = [
            {
                'id': str(uuid.uuid4()),
                'email': 'admin@example.com',
                'username': 'admin_user',
                'first_name': 'John',
                'last_name': 'Admin',
                'organization_name': 'Tech Corp',
                'role': 'admin',
                'is_active': True,
                'email_verified': True,
                'is_admin': True,
            },
            {
                'id': str(uuid.uuid4()),
                'email': 'sarah@startup.com',
                'username': 'sarah_manager',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'organization_name': 'Startup Inc',
                'role': 'admin',
                'is_active': True,
                'email_verified': True,
                'is_admin': False,
            },
            {
                'id': str(uuid.uuid4()),
                'email': 'mike@business.com',
                'username': 'mike_owner',
                'first_name': 'Mike',
                'last_name': 'Thompson',
                'organization_name': 'Business Solutions LLC',
                'phone_number': '+1-555-0199',
                'role': 'admin',
                'is_active': True,
                'email_verified': True,
                'is_admin': False,
            }
        ]
        
        created_users = []
        for user_data in users_data:
            # Check if user already exists
            existing = db.query(User).filter(User.email == user_data['email']).first()
            if existing:
                print(f"User {user_data['email']} already exists (ID: {existing.id})")
                created_users.append(existing)
                continue
            
            user = User(**user_data)
            db.add(user)
            db.commit()
            db.refresh(user)
            created_users.append(user)
            print(f"Created user: {user.email} (ID: {user.id})")
        
        # Extract user data before closing session to avoid DetachedInstanceError
        user_info = []
        for user in created_users:
            user_info.append({
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'organization_name': user.organization_name
            })
        
        return user_info
        
    finally:
        db.close()


def main():
    print("=" * 60)
    print("Test Data Generator for Customer Upload System")
    print("=" * 60)
    
    # Create test users
    print("\\n1. Creating test users...")
    users = create_test_users()
    
    
    print("\\n" + "=" * 60)
    print("✓ Test data generation complete!")
    print("=" * 60)
    
    print("\\n📋 Test Users Created:")
    for user in users:
        print(f"  • {user['email']}")
        print(f"    ID: {user['id']}")
        print(f"    Name: {user['first_name']} {user['last_name']}")
        print(f"    Organization: {user['organization_name'] or 'N/A'}")
        print()
    
    
    print("\\n🚀 How to test:")
    print("1. Start the system: docker-compose up --build")
    print("2. Go to: http://localhost:8000/docs")
    print("3. Use the /upload endpoint with:")
    print(f"   - user_id parameter: {users[0]['id']}")
    print("   - File: test_customers_150.csv or test_customers_200.csv")
    print("4. Get the batch_id from response")
    print("5. Check status: GET /batch/{batch_id}")
    print("\\n" + "=" * 60)

if __name__ == "__main__":
    main()