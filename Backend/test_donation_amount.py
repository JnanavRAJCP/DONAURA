"""
Test script to check donation amounts
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from api.models import Donation, Campaign
from payment_gateway.models import PaymentOrder
from decimal import Decimal

def test_amounts():
    """Check recent donations and their amounts"""
    
    print("="*60)
    print("CHECKING RECENT DONATIONS")
    print("="*60)
    
    # Get last 10 donations
    donations = Donation.objects.all().order_by('-created_at')[:10]
    
    if not donations:
        print("No donations found")
        return
    
    print(f"\nFound {donations.count()} recent donation(s)\n")
    
    for donation in donations:
        print(f"Donation ID: {donation.id}")
        print(f"  Amount: ₹{donation.amount}")
        print(f"  Donor: {donation.donor_name}")
        print(f"  Campaign: {donation.campaign.title}")
        print(f"  Status: {donation.payment_status}")
        print(f"  Date: {donation.created_at}")
        
        # Check if there's a payment order
        try:
            order = PaymentOrder.objects.filter(
                campaign_id=donation.campaign.id,
                donor_email=donation.donor_email
            ).order_by('-created_at').first()
            
            if order:
                print(f"  Order Amount: ₹{order.amount}")
                print(f"  Order Net Amount: ₹{order.net_amount}")
                print(f"  Transaction Fee: ₹{order.transaction_fee}")
                
                if order.amount != donation.amount:
                    print(f"  ⚠️  MISMATCH! Order: {order.amount}, Donation: {donation.amount}")
        except Exception as e:
            print(f"  No order found: {e}")
        
        print("-" * 60)
    
    # Check if there are any orders with fees
    print("\n" + "="*60)
    print("CHECKING FOR ORDERS WITH FEES")
    print("="*60)
    
    orders_with_fees = PaymentOrder.objects.filter(
        transaction_fee__gt=Decimal('0.00')
    ).order_by('-created_at')[:5]
    
    if orders_with_fees:
        print(f"\n⚠️  Found {orders_with_fees.count()} order(s) with fees:\n")
        for order in orders_with_fees:
            print(f"Order ID: {order.order_id}")
            print(f"  Amount: ₹{order.amount}")
            print(f"  Fee: ₹{order.transaction_fee}")
            print(f"  Net: ₹{order.net_amount}")
            print(f"  Difference: ₹{order.amount - order.net_amount}")
            print("-" * 60)
    else:
        print("\n✅ No orders with fees found")

if __name__ == '__main__':
    test_amounts()
