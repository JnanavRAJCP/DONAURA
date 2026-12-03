#!/usr/bin/env python3
"""
Create the 4 specific campaigns requested:
1. Food 2. Water scarcity 3. Education for all 4. Housing scheme
"""
import os
import sys
import django
from decimal import Decimal
from django.utils import timezone

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import Campaign, Donation, Receipt

def create_specific_campaigns():
    """Create the 4 specific campaigns with realistic data"""
    
    print("🚀 CREATING 4 SPECIFIC CAMPAIGNS")
    print("=" * 50)
    
    try:
        # Clear existing campaigns first
        Campaign.objects.all().delete()
        Donation.objects.all().delete()
        Receipt.objects.all().delete()
        print("🧹 Cleared existing campaigns and donations")
        
        # Get users
        admin_user = User.objects.get(username='admin')
        raj_user = User.objects.get(username='raj')
        
        # Campaign 1: Food
        food_campaign = Campaign.objects.create(
            title="Food for Needy Families",
            description="Providing nutritious meals and food supplies to underprivileged families who struggle to afford basic nutrition. Our program includes daily meal distribution, food packets for families, and nutrition education to ensure sustainable food security.",
            category="food",
            goal_amount=Decimal('2000000.00'),  # ₹20 lakh
            raised_amount=Decimal('1920000.00'),  # ₹19.2 lakh (96% complete)
            status="active",
            creator=raj_user,
            location="Mumbai, Maharashtra",
            end_date=timezone.now() + timezone.timedelta(days=45)
        )
        
        # Campaign 2: Water Scarcity
        water_campaign = Campaign.objects.create(
            title="Clean Water for Rural Communities",
            description="Addressing water scarcity by building wells, installing water purification systems, and creating sustainable water management solutions for rural communities. This initiative will provide clean drinking water to over 5000 families.",
            category="environment",
            goal_amount=Decimal('1500000.00'),  # ₹15 lakh
            raised_amount=Decimal('750000.00'),   # ₹7.5 lakh (50% complete)
            status="active",
            creator=admin_user,
            location="Rajasthan",
            end_date=timezone.now() + timezone.timedelta(days=75)
        )
        
        # Campaign 3: Education for All
        education_campaign = Campaign.objects.create(
            title="Education for All Children",
            description="Ensuring every child has access to quality education by providing school supplies, uniforms, books, and scholarships. We also support building classrooms and training teachers in underserved areas to create lasting educational impact.",
            category="education",
            goal_amount=Decimal('1000000.00'),  # ₹10 lakh
            raised_amount=Decimal('300000.00'),   # ₹3 lakh (30% complete)
            status="active",
            creator=raj_user,
            location="Bihar & Uttar Pradesh",
            end_date=timezone.now() + timezone.timedelta(days=90)
        )
        
        # Campaign 4: Housing Scheme
        housing_campaign = Campaign.objects.create(
            title="Affordable Housing for Homeless",
            description="Building safe, affordable housing units for homeless families and individuals. Our housing scheme includes basic amenities, community spaces, and support services to help families establish stable homes and rebuild their lives.",
            category="other",
            goal_amount=Decimal('2500000.00'),  # ₹25 lakh
            raised_amount=Decimal('500000.00'),   # ₹5 lakh (20% complete)
            status="active",
            creator=admin_user,
            location="Delhi NCR",
            end_date=timezone.now() + timezone.timedelta(days=120)
        )
        
        campaigns = [food_campaign, water_campaign, education_campaign, housing_campaign]
        
        print(f"✅ Created 4 campaigns:")
        for campaign in campaigns:
            progress = (campaign.raised_amount / campaign.goal_amount) * 100
            remaining = campaign.goal_amount - campaign.raised_amount
            print(f"   - {campaign.title}")
            print(f"     Goal: ₹{campaign.goal_amount:,.0f} | Raised: ₹{campaign.raised_amount:,.0f} ({progress:.1f}%)")
            print(f"     Remaining: ₹{remaining:,.0f}")
            print()
        
        # Create realistic donations for each campaign
        print("💰 Creating sample donations...")
        
        # Food campaign donations (almost complete)
        food_donations = [
            {'donor': admin_user, 'amount': Decimal('500000.00')},
            {'donor': raj_user, 'amount': Decimal('300000.00')},
            {'donor': admin_user, 'amount': Decimal('420000.00')},
            {'donor': raj_user, 'amount': Decimal('700000.00')},
        ]
        
        # Water campaign donations (50% complete)
        water_donations = [
            {'donor': raj_user, 'amount': Decimal('250000.00')},
            {'donor': admin_user, 'amount': Decimal('500000.00')},
        ]
        
        # Education campaign donations (30% complete)
        education_donations = [
            {'donor': admin_user, 'amount': Decimal('150000.00')},
            {'donor': raj_user, 'amount': Decimal('150000.00')},
        ]
        
        # Housing campaign donations (20% complete)
        housing_donations = [
            {'donor': raj_user, 'amount': Decimal('300000.00')},
            {'donor': admin_user, 'amount': Decimal('200000.00')},
        ]
        
        all_donations = [
            (food_campaign, food_donations),
            (water_campaign, water_donations),
            (education_campaign, education_donations),
            (housing_campaign, housing_donations)
        ]
        
        total_donations_created = 0
        for campaign, donations in all_donations:
            for donation_data in donations:
                donation = Donation.objects.create(
                    donor=donation_data['donor'],
                    campaign=campaign,
                    amount=donation_data['amount'],
                    payment_status='completed',
                    payment_method='card',
                    donor_name=donation_data['donor'].get_full_name() or donation_data['donor'].username,
                    donor_email=donation_data['donor'].email,
                    is_anonymous=False
                )
                
                # Create receipt
                Receipt.objects.create(
                    donation=donation,
                    receipt_number=f"RCP-{donation.id.hex[:8].upper()}"
                )
                
                total_donations_created += 1
        
        print(f"✅ Created {total_donations_created} donations with receipts")
        
        # Final statistics
        print(f"\n📊 Final Campaign Statistics:")
        total_goal = sum(c.goal_amount for c in campaigns)
        total_raised = sum(c.raised_amount for c in campaigns)
        overall_progress = (total_raised / total_goal) * 100
        
        print(f"   Total Goal Amount: ₹{total_goal:,.0f}")
        print(f"   Total Raised: ₹{total_raised:,.0f}")
        print(f"   Overall Progress: {overall_progress:.1f}%")
        print(f"   Total Donations: {Donation.objects.count()}")
        print(f"   Total Receipts: {Receipt.objects.count()}")
        
        print(f"\n🎉 All 4 campaigns created successfully!")
        print(f"💡 Food campaign is almost complete (₹80,000 remaining)")
        print(f"💡 Other campaigns have room for more donations")
        
    except User.DoesNotExist as e:
        print(f"❌ User not found: {e}")
        print("💡 Make sure admin and raj users exist")
    except Exception as e:
        print(f"❌ Error creating campaigns: {e}")

if __name__ == "__main__":
    create_specific_campaigns()