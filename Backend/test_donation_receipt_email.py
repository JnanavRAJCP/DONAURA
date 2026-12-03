"""
Test script to verify donation receipt email functionality
"""
import os
import django
from datetime import datetime

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from utils.django_email_service import send_donation_receipt_email

def test_donation_receipt():
    """Test sending donation receipt email"""
    
    # Sample receipt data
    receipt_data = {
        'receipt_id': 'RCP-2024-TEST-001',
        'donor_name': 'Test Donor',
        'donor_email': 'luffyraj29@gmail.com',  # Your email
        'amount': 5000.00,
        'campaign_title': 'Food Relief Campaign',
        'organization': 'Test NGO',
        'category': 'Food & Nutrition',
        'status': 'completed',
        'date': datetime.now(),
        'message': 'Happy to support this cause!'
    }
    
    print("Sending test donation receipt email...")
    print(f"To: {receipt_data['donor_email']}")
    print(f"Receipt ID: {receipt_data['receipt_id']}")
    print(f"Amount: ₹{receipt_data['amount']:,.2f}")
    print("-" * 50)
    
    result = send_donation_receipt_email(receipt_data)
    
    print(f"Result: {result}")
    
    if result.get('success'):
        print("✅ Donation receipt email sent successfully!")
        print("Check your inbox (and spam folder) for the receipt.")
    else:
        print(f"❌ Failed to send email: {result.get('message')}")

if __name__ == '__main__':
    test_donation_receipt()
