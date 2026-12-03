"""
Script to verify total raised amount calculations
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import Campaign, Donation
from django.db.models import Sum
from decimal import Decimal

def verify_totals():
    """Verify total raised calculations"""
    
    print("="*60)
    print("VERIFYING TOTAL RAISED AMOUNTS")
    print("="*60)
    
    # Method 1: Sum from campaigns
    total_from_campaigns = Campaign.objects.aggregate(
        total=Sum('raised_amount')
    )['total'] or Decimal('0')
    
    print(f"\n📊 Method 1: Sum of Campaign.raised_amount")
    print(f"   Total: ₹{total_from_campaigns}")
    
    # Method 2: Sum from completed donations
    total_from_donations = Donation.objects.filter(
        payment_status='completed'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
    
    print(f"\n💰 Method 2: Sum of completed Donation.amount")
    print(f"   Total: ₹{total_from_donations}")
    
    # Show difference
    difference = total_from_campaigns - total_from_donations
    print(f"\n📈 Difference: ₹{difference}")
    
    if difference != 0:
        print(f"   ⚠️  Campaigns and donations don't match!")
    else:
        print(f"   ✅ Campaigns and donations match perfectly!")
    
    # Show breakdown by campaign
    print("\n" + "="*60)
    print("CAMPAIGN BREAKDOWN:")
    print("="*60)
    
    campaigns = Campaign.objects.all()
    
    for campaign in campaigns:
        campaign_donations = Donation.objects.filter(
            campaign=campaign,
            payment_status='completed'
        )
        
        actual_raised = campaign_donations.aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0')
        
        stored_raised = campaign.raised_amount
        
        print(f"\n📋 {campaign.title}")
        print(f"   Stored raised_amount: ₹{stored_raised}")
        print(f"   Actual from donations: ₹{actual_raised}")
        print(f"   Donations count: {campaign_donations.count()}")
        
        if stored_raised != actual_raised:
            print(f"   ⚠️  MISMATCH! Difference: ₹{stored_raised - actual_raised}")
        else:
            print(f"   ✅ Match!")
    
    # Show all donations
    print("\n" + "="*60)
    print("ALL COMPLETED DONATIONS:")
    print("="*60)
    
    donations = Donation.objects.filter(payment_status='completed').order_by('-created_at')
    
    if donations.count() == 0:
        print("\n❌ No completed donations found!")
    else:
        print(f"\nTotal: {donations.count()} donation(s)\n")
        
        for donation in donations:
            print(f"• ₹{donation.amount} - {donation.donor_name} → {donation.campaign.title}")
    
    print("\n" + "="*60)
    print("SUMMARY:")
    print("="*60)
    print(f"Total Campaigns: {Campaign.objects.count()}")
    print(f"Total Donations: {Donation.objects.filter(payment_status='completed').count()}")
    print(f"Total Raised (from donations): ₹{total_from_donations}")
    print(f"Total Raised (from campaigns): ₹{total_from_campaigns}")
    print("="*60)

if __name__ == '__main__':
    verify_totals()
