"""
Script to find Darshan BS NGO user
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import UserProfile

def find_darshan():
    """Find Darshan BS user"""
    
    print("="*60)
    print("SEARCHING FOR DARSHAN BS")
    print("="*60)
    
    # Search by name
    users = User.objects.filter(
        models.Q(username__icontains='darshan') |
        models.Q(first_name__icontains='darshan') |
        models.Q(last_name__icontains='darshan') |
        models.Q(email__icontains='darshan')
    )
    
    if not users.exists():
        print("\n❌ No user found with 'Darshan' in name")
        print("\nShowing all recent users:")
        recent_users = User.objects.all().order_by('-date_joined')[:10]
        for user in recent_users:
            try:
                profile = user.profile
                print(f"\n👤 {user.username} ({user.first_name} {user.last_name})")
                print(f"   Email: {user.email}")
                print(f"   Role: {profile.role}, Status: {profile.status}")
                print(f"   Joined: {user.date_joined}")
            except UserProfile.DoesNotExist:
                print(f"\n👤 {user.username} - No profile")
    else:
        print(f"\n✅ Found {users.count()} user(s):\n")
        
        for user in users:
            print(f"👤 Username: {user.username}")
            print(f"   Name: {user.first_name} {user.last_name}")
            print(f"   Email: {user.email}")
            print(f"   Joined: {user.date_joined}")
            
            try:
                profile = user.profile
                print(f"   Role: {profile.role}")
                print(f"   Status: {profile.status}")
                print(f"   Organization: {profile.organization_name or 'Not set'}")
                
                if profile.role == 'NGO':
                    if profile.status == 'pending':
                        print(f"   ✅ This NGO should appear in Verify NGOs page")
                    elif profile.status == 'active':
                        print(f"   ℹ️  This NGO is already verified")
                    else:
                        print(f"   ⚠️  Status: {profile.status}")
                else:
                    print(f"   ⚠️  Role is '{profile.role}', not 'NGO'")
                    print(f"   💡 Fixing role to 'NGO'...")
                    profile.role = 'NGO'
                    profile.status = 'pending'
                    profile.save()
                    print(f"   ✅ Fixed! Now role='NGO', status='pending'")
                    
            except UserProfile.DoesNotExist:
                print(f"   ❌ No profile found")
                print(f"   💡 Creating NGO profile...")
                profile = UserProfile.objects.create(
                    user=user,
                    role='NGO',
                    status='pending'
                )
                print(f"   ✅ Profile created with role='NGO', status='pending'")
            
            print("-" * 60)
    
    # Show all pending NGOs
    print("\n" + "="*60)
    print("ALL PENDING NGOs:")
    print("="*60)
    
    pending_ngos = UserProfile.objects.filter(role='NGO', status='pending')
    print(f"\nTotal: {pending_ngos.count()}\n")
    
    for profile in pending_ngos:
        print(f"• {profile.user.username} ({profile.user.first_name} {profile.user.last_name})")
        print(f"  Email: {profile.user.email}")
        print(f"  Organization: {profile.organization_name or 'Not set'}")

if __name__ == '__main__':
    from django.db import models
    find_darshan()
