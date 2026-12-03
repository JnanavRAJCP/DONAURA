"""
Script to check and fix NGO profiles in Backend database
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import UserProfile
from django.contrib.auth.models import User

def check_and_fix_ngos():
    """Check all users and fix NGO profiles"""
    
    print("="*60)
    print("CHECKING ALL USERS IN BACKEND DATABASE")
    print("="*60)
    
    all_users = User.objects.all()
    print(f"\nTotal users: {all_users.count()}")
    
    print("\n" + "-"*60)
    print("USER LIST:")
    print("-"*60)
    
    for user in all_users:
        try:
            profile = user.profile
            print(f"👤 {user.username} ({user.email})")
            print(f"   Role: {profile.role}, Status: {profile.status}")
            
            # If user has NGO in name/email and isn't already NGO role
            if ('ngo' in user.username.lower() or 'ngo' in user.email.lower()) and profile.role != 'NGO':
                print(f"   ⚠️  Detected NGO user, updating...")
                profile.role = 'NGO'
                profile.status = 'pending'
                profile.save()
                print(f"   ✅ Updated to NGO role with pending status")
                
        except UserProfile.DoesNotExist:
            print(f"👤 {user.username} ({user.email}) - No profile")
            # Create profile for users without one
            if 'ngo' in user.username.lower() or 'ngo' in user.email.lower():
                profile = UserProfile.objects.create(
                    user=user,
                    role='NGO',
                    status='pending'
                )
                print(f"   ✅ Created NGO profile with pending status")
    
    print("\n" + "="*60)
    print("NGO STATISTICS:")
    print("="*60)
    
    total_ngos = UserProfile.objects.filter(role='NGO').count()
    pending_ngos = UserProfile.objects.filter(role='NGO', status='pending').count()
    active_ngos = UserProfile.objects.filter(role='NGO', status='active').count()
    
    print(f"📋 Total NGOs: {total_ngos}")
    print(f"⏳ Pending verification: {pending_ngos}")
    print(f"✓ Verified: {active_ngos}")
    
    if pending_ngos > 0:
        print("\n" + "-"*60)
        print("PENDING NGOs:")
        print("-"*60)
        for profile in UserProfile.objects.filter(role='NGO', status='pending'):
            print(f"  • {profile.user.username} ({profile.user.email})")
    
    print("\n" + "="*60)
    if pending_ngos > 0:
        print(f"✅ SUCCESS! {pending_ngos} NGO(s) ready for verification")
    else:
        print("⚠️  No NGOs found. Register an NGO user first.")
    print("="*60)

if __name__ == '__main__':
    check_and_fix_ngos()
