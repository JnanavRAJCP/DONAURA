"""
Script to update existing NGO users to have correct role and pending status
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'donaura_backend.settings')
django.setup()

from django.contrib.auth.models import User
from authentication.models import UserProfile

def fix_ngo_profiles():
    """Update NGO user profiles"""
    
    # Find users that might be NGOs (you can adjust this logic)
    # For now, let's look for users with "ngo" in username or email
    potential_ngos = User.objects.filter(
        models.Q(username__icontains='ngo') | 
        models.Q(email__icontains='ngo') |
        models.Q(first_name__icontains='ngo')
    )
    
    print(f"Found {potential_ngos.count()} potential NGO user(s)")
    
    for user in potential_ngos:
        profile, created = UserProfile.objects.get_or_create(user=user)
        
        if profile.role != 'NGO':
            profile.role = 'NGO'
            profile.status = 'pending'
            profile.save()
            print(f"✅ Updated {user.username} ({user.email}) to NGO role with pending status")
        else:
            print(f"ℹ️  {user.username} already has NGO role")
    
    # Show all users and their profiles
    print("\n" + "="*50)
    print("ALL USERS:")
    print("="*50)
    for user in User.objects.all():
        try:
            profile = user.profile
            print(f"👤 {user.username} ({user.email})")
            print(f"   Role: {profile.role}, Status: {profile.status}")
        except UserProfile.DoesNotExist:
            print(f"👤 {user.username} ({user.email}) - No profile")
    
    print("\n" + "="*50)
    print("NGO STATISTICS:")
    print("="*50)
    print(f"📋 Total NGOs: {UserProfile.objects.filter(role='NGO').count()}")
    print(f"⏳ Pending verification: {UserProfile.objects.filter(role='NGO', status='pending').count()}")
    print(f"✓ Verified: {UserProfile.objects.filter(role='NGO', status='active').count()}")

if __name__ == '__main__':
    from django.db import models
    fix_ngo_profiles()
