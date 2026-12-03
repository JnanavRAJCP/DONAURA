"""
Script to sync campaign raised_amount with actual donations
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import Campaign, Donation
from django.db.models import Sum
from decimal import Decimal

def sync_campaign_amounts():
    """Sync all campaign raised_amount fields with actual donations"""
    
    print("="*60)
    print("SYNCING CAMPAIGN RAISED AMOUNTS")
    print("="*60)
    
    campaigns = Campaign.objects.all()
    
    if not campaigns.exists():
        print("\n❌ No campaigns found")
        return
    
    print(f"\nFound {campaigns.count()} campaign(s)\n")
    
    total_fixed = 0
    
    for campaign in campaigns:
        # Calculate actual raised from donations
        actual_raised = Donation.objects.filter(
            campaign=campaign,
            payment_status='completed'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        stored_raised = campaign.raised_amount
        
        print(f"📋 {campaign.title}")
        print(f"   Current raised_amount: ₹{stored_raised}")
        print(f"   Actual from donations: ₹{actual_raised}")
        
        if stored_raised != actual_raised:
            print(f"   ⚠️  MISMATCH! Fixing...")
            campaign.raised_amount = actual_raised
            campaign.save()
            print(f"   ✅ Updated to ₹{actual_raised}")
            total_fixed += 1
        else:
            print(f"   ✅ Already correct")
        
        print("-" * 60)
    
    print("\n" + "="*60)
    print("SUMMARY:")
    print("="*60)
    print(f"Total campaigns: {campaigns.count()}")
    print(f"Fixed: {total_fixed}")
    print(f"Already correct: {campaigns.count() - total_fixed}")
    
    # Show totals
    total_from_campaigns = Campaign.objects.aggregate(
        total=Sum('raised_amount')
    )['total'] or Decimal('0')
    
    total_from_donations = Donation.objects.filter(
        payment_status='completed'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
    
    print(f"\nTotal from campaigns: ₹{total_from_campaigns}")
    print(f"Total from donations: ₹{total_from_donations}")
    
    if total_from_campaigns == total_from_donations:
        print("\n✅ All campaigns are now in sync!")
    else:
        print(f"\n⚠️  Still a difference of ₹{total_from_campaigns - total_from_donations}")

if __name__ == '__main__':
    sync_campaign_amounts()
