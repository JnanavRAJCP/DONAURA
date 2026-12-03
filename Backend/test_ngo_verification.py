"""
Test script to check NGO verification system
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import UserProfile

def test_ngo_verification():
    """Test NGO verification system"""
    
    print("=" * 60)
    print("NGO VERIFICATION SYSTEM TEST")
    print("=" * 60)
    
    # Get all NGO profiles
    all_ngos = UserProfile.objects.filter(role='NGO')
    print(f"\n📊 Total NGOs in system: {all_ngos.count()}")
    
    # Get pending NGOs
    pending_ngos = UserProfile.objects.filter(role='NGO', status='pending')
    print(f"⏳ Pending NGOs: {pending_ngos.count()}")
    
    # Get active NGOs
    active_ngos = UserProfile.objects.filter(role='NGO', status='active')
    print(f"✅ Active/Verified NGOs: {active_ngos.count()}")
    
    # Get rejected NGOs
    rejected_ngos = UserProfile.objects.filter(role='NGO', status='rejected')
    print(f"❌ Rejected NGOs: {rejected_ngos.count()}")
    
    print("\n" + "=" * 60)
    print("PENDING NGO DETAILS")
    print("=" * 60)
    
    if pending_ngos.exists():
        for profile in pending_ngos:
            print(f"\n🏢 Organization: {profile.organization_name or 'Not provided'}")
            print(f"   User: {profile.user.username} ({profile.user.email})")
            print(f"   Registration: {profile.registration_number or 'Not provided'}")
            print(f"   Phone: {profile.phone_number or 'Not provided'}")
            print(f"   Website: {profile.website_url or 'Not provided'}")
            print(f"   Status: {profile.status}")
            print(f"   Created: {profile.created_at}")
            
            # Check documents
            docs = profile.verification_documents
            if docs:
                if isinstance(docs, str):
                    import json
                    try:
                        docs = json.loads(docs)
                    except:
                        docs = []
                print(f"   Documents: {len(docs) if isinstance(docs, list) else 0} uploaded")
            else:
                print(f"   Documents: 0 uploaded")
    else:
        print("\n✅ No pending NGOs found!")
    
    print("\n" + "=" * 60)
    print("ACTIVE NGO DETAILS")
    print("=" * 60)
    
    if active_ngos.exists():
        for profile in active_ngos:
            print(f"\n🏢 Organization: {profile.organization_name or 'Not provided'}")
            print(f"   User: {profile.user.username} ({profile.user.email})")
            print(f"   Status: {profile.status}")
    else:
        print("\n⚠️ No active NGOs found!")
    
    print("\n" + "=" * 60)
    
    # Check if there are any NGO users at all
    ngo_users = User.objects.filter(profile__role='NGO')
    if ngo_users.count() == 0:
        print("\n⚠️  WARNING: No NGO users found in the system!")
        print("   You may need to register an NGO account first.")
    
    print("\n✅ Test complete!")

if __name__ == '__main__':
    test_ngo_verification()
