#!/usr/bin/env python
"""
Script to create a new admin user
Run this from the Backend directory: python create_admin.py
"""

import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import UserProfile

def create_admin():
    """Create a new admin user"""
    
    print("🔧 Creating new admin user...")
    
    # Get admin details
    username = input("Enter admin username (default: myadmin): ").strip() or "myadmin"
    email = input("Enter admin email (default: myadmin@donaura.com): ").strip() or "myadmin@donaura.com"
    password = input("Enter admin password (default: admin123): ").strip() or "admin123"
    
    try:
        # Check if user already exists
        if User.objects.filter(username=username).exists():
            print(f"❌ User '{username}' already exists!")
            return False
        
        # Create admin user
        admin_user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name='Admin',
            last_name='User',
            is_staff=True,
            is_superuser=True
        )
        
        # Create admin profile
        UserProfile.objects.create(
            user=admin_user,
            role='Admin',
            status='active',
            phone_number='1234567890'
        )
        
        print(f"✅ Admin user created successfully!")
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Email: {email}")
        print(f"🌐 You can now login at: http://localhost:5173")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating admin: {e}")
        return False

if __name__ == '__main__':
    create_admin()