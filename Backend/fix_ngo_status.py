"""
Script to fix NGO status to 'pending' for verification
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import UserProfile

def fix_ngo_status():
    """Update all NGO profiles to pending status if they're not verified"""
    
    # Get all NGO profiles
    ngo_profiles = UserProfile.objects.filter(role='NGO')
    
    print(f"Found {ngo_profiles.count()} NGO profile(s)")
    
    updated_count = 0
    for profile in ngo_profiles:
        if profile.status == 'active':
            profile.status = 'pending'
            profile.save()
            updated_count += 1
            print(f"✅ Updated {profile.user.username} ({profile.user.email}) to pending status")
        else:
            print(f"ℹ️  {profile.user.username} already has status: {profile.status}")
    
    print(f"\n✅ Updated {updated_count} NGO profile(s) to pending status")
    print(f"📋 Total NGOs: {ngo_profiles.count()}")
    print(f"⏳ Pending verification: {UserProfile.objects.filter(role='NGO', status='pending').count()}")
    print(f"✓ Verified: {UserProfile.objects.filter(role='NGO', status='active').count()}")

if __name__ == '__main__':
    fix_ngo_status()
