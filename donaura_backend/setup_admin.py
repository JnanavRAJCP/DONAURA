"""
Script to set up admin user with proper profile
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'donaura_backend.settings')
django.setup()

from django.contrib.auth.models import User
from authentication.models import UserProfile

def setup_admin():
    """Set up admin user with Admin role"""
    
    # Get or create admin user
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@donaura.com',
            'first_name': 'Admin',
            'is_staff': True,
            'is_superuser': True
        }
    )
    
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print("✅ Created new admin user")
    else:
        print("ℹ️  Admin user already exists")
    
    # Get or create admin profile
    profile, created = UserProfile.objects.get_or_create(
        user=admin_user,
        defaults={
            'role': 'Admin',
            'status': 'active'
        }
    )
    
    if not created and profile.role != 'Admin':
        profile.role = 'Admin'
        profile.status = 'active'
        profile.save()
        print("✅ Updated admin profile to Admin role")
    elif created:
        print("✅ Created admin profile with Admin role")
    else:
        print("ℹ️  Admin profile already set up correctly")
    
    print("\n" + "="*50)
    print("ADMIN CREDENTIALS:")
    print("="*50)
    print(f"Username: admin")
    print(f"Password: admin123")
    print(f"Email: {admin_user.email}")
    print(f"Role: {profile.role}")
    print(f"Status: {profile.status}")
    print("="*50)

if __name__ == '__main__':
    setup_admin()
