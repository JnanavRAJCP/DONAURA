#!/usr/bin/env python3
"""
Create migration for PasswordResetToken model
"""

import os
import django
import sys

# Add the Backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.core.management import execute_from_command_line

def create_migration():
    """Create migration for PasswordResetToken model"""
    try:
        print("🔄 Creating migration for PasswordResetToken model...")
        
        # Create migration
        execute_from_command_line(['manage.py', 'makemigrations', 'api'])
        
        print("✅ Migration created successfully!")
        print("\n📝 Next steps:")
        print("1. Run: python manage.py migrate")
        print("2. Restart the Django server")
        print("3. Test password reset functionality")
        
    except Exception as e:
        print(f"❌ Error creating migration: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    create_migration()