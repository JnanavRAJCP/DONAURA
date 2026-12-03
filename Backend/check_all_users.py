"""
Check all users in the system
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import UserProfile

def check_all_users():
    """Check all users and their profiles"""
    
    print("=" * 60)
    print("ALL USERS IN SYSTEM")
    print("=" * 60)
    
    all_users = User.objects.all()
    print(f"\nTotal users: {all_users.count()}\n")
    
    for user in all_users:
        print(f"👤 Username: {user.username}")
        print(f"   Email: {user.email}")
        print(f"   Name: {user.first_name} {user.last_name}")
        print(f"   Staff: {user.is_staff}, Superuser: {user.is_superuser}")
        
        # Check if profile exists
        try:
            profile = user.profile
            print(f"   Profile Role: {profile.role}")
            print(f"   Profile Status: {profile.status}")
            if profile.role == 'NGO':
                print(f"   Organization: {profile.organization_name or 'Not set'}")
                print(f"   Registration: {profile.registration_number or 'Not set'}")
        except UserProfile.DoesNotExist:
            print(f"   ⚠️  NO PROFILE FOUND!")
        
        print()
    
    # Check profiles without users (shouldn't happen but let's check)
    orphan_profiles = UserProfile.objects.filter(user__isnull=True)
    if orphan_profiles.exists():
        print(f"\n⚠️  Found {orphan_profiles.count()} orphan profiles (profiles without users)")

if __name__ == '__main__':
    check_all_users()
