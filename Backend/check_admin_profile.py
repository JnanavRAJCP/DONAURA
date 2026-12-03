"""
Check admin user profile
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import UserProfile

def check_admin():
    """Check admin user and profile"""
    
    print("="*60)
    print("CHECKING ADMIN USER")
    print("="*60)
    
    try:
        admin = User.objects.get(username='admin')
        print(f"\n✅ Admin user found")
        print(f"Username: {admin.username}")
        print(f"Email: {admin.email}")
        print(f"Is staff: {admin.is_staff}")
        print(f"Is superuser: {admin.is_superuser}")
        
        try:
            profile = admin.profile
            print(f"\n✅ Admin profile found")
            print(f"Role: {profile.role}")
            print(f"Status: {profile.status}")
            
            if profile.role != 'Admin':
                print(f"\n⚠️  WARNING: Admin role is '{profile.role}', should be 'Admin'")
                print("Fixing...")
                profile.role = 'Admin'
                profile.status = 'active'
                profile.save()
                print("✅ Fixed!")
            else:
                print("\n✅ Admin profile is correct")
                
        except UserProfile.DoesNotExist:
            print(f"\n❌ Admin profile not found!")
            print("Creating admin profile...")
            profile = UserProfile.objects.create(
                user=admin,
                role='Admin',
                status='active'
            )
            print("✅ Admin profile created")
            
    except User.DoesNotExist:
        print("\n❌ Admin user not found!")
        print("Please create admin user first")

if __name__ == '__main__':
    check_admin()
