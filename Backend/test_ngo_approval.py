"""
Test script to manually approve/reject an NGO
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import UserProfile
from django.contrib.auth.models import User

def test_approval():
    """Test NGO approval process"""
    
    print("="*60)
    print("TESTING NGO APPROVAL")
    print("="*60)
    
    # Get a pending NGO
    pending_ngos = UserProfile.objects.filter(role='NGO', status='pending')
    
    if not pending_ngos.exists():
        print("\n❌ No pending NGOs found")
        return
    
    ngo = pending_ngos.first()
    print(f"\nTesting with NGO: {ngo.user.username}")
    print(f"Current status: {ngo.status}")
    print(f"Organization: {ngo.organization_name}")
    
    # Test approval
    print("\n" + "-"*60)
    print("TEST 1: Approving NGO")
    print("-"*60)
    
    ngo.status = 'active'
    ngo.verification_notes = 'Test approval'
    ngo.save()
    
    # Verify
    ngo.refresh_from_db()
    print(f"New status: {ngo.status}")
    print(f"Notes: {ngo.verification_notes}")
    
    if ngo.status == 'active':
        print("✅ Approval works!")
    else:
        print("❌ Approval failed!")
    
    # Test rejection
    print("\n" + "-"*60)
    print("TEST 2: Rejecting NGO")
    print("-"*60)
    
    ngo.status = 'rejected'
    ngo.verification_notes = 'Test rejection'
    ngo.save()
    
    # Verify
    ngo.refresh_from_db()
    print(f"New status: {ngo.status}")
    print(f"Notes: {ngo.verification_notes}")
    
    if ngo.status == 'rejected':
        print("✅ Rejection works!")
    else:
        print("❌ Rejection failed!")
    
    # Reset to pending
    print("\n" + "-"*60)
    print("Resetting to pending...")
    print("-"*60)
    ngo.status = 'pending'
    ngo.verification_notes = ''
    ngo.save()
    print("✅ Reset complete")
    
    print("\n" + "="*60)
    print("CURRENT NGO STATISTICS:")
    print("="*60)
    print(f"Pending: {UserProfile.objects.filter(role='NGO', status='pending').count()}")
    print(f"Active: {UserProfile.objects.filter(role='NGO', status='active').count()}")
    print(f"Rejected: {UserProfile.objects.filter(role='NGO', status='rejected').count()}")

if __name__ == '__main__':
    test_approval()
