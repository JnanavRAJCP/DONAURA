#!/usr/bin/env python3

import os
import django
import sys
from decimal import Decimal

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import Campaign, UserProfile, Donation
from django.utils import timezone

def create_enhanced_campaigns():
    """Create 4 specific campaigns with detailed information"""
    
    print("🏗️ Creating Enhanced Campaigns")
    print("=" * 50)
    
    # Find or create NGO users for campaigns
    try:
        # Try to find existing NGO
        ngo_user = User.objects.filter(profile__role='Benificiary').first()
        if not ngo_user:
            # Create NGO user
            ngo_user = User.objects.create_user(
                username='campaign_ngo',
                email='campaigns@ngo.org',
                password='ngo123',
                first_name='Campaign NGO'
            )
            UserProfile.objects.create(
                user=ngo_user,
                role='Benificiary',
                status='active',
                organization_name='Social Welfare Foundation'
            )
            print("✅ Created NGO user for campaigns")
    except Exception as e:
        print(f"❌ Error creating NGO user: {e}")
        return
    
    # Clear existing campaigns
    Campaign.objects.all().delete()
    print("🗑️ Cleared existing campaigns")
    
    # Campaign data
    campaigns_data = [
        {
            'title': 'Food for All - Hunger Relief Program',
            'description': '''Help us provide nutritious meals to underprivileged families and children. Our comprehensive food program includes:

🍽️ **Daily Meal Distribution**
- Hot cooked meals for 500+ families daily
- Nutritious breakfast for school children
- Special dietary support for pregnant women and elderly

📦 **Food Package Distribution**
- Monthly grocery kits for 200 families
- Essential items: rice, dal, oil, vegetables
- Emergency food supplies during disasters

👨‍🍳 **Community Kitchen Setup**
- Establishing permanent community kitchens
- Training local women for sustainable employment
- Hygiene and nutrition education programs

💰 **Fund Allocation:**
- 60% - Direct food procurement and distribution
- 25% - Kitchen setup and maintenance
- 10% - Staff salaries and training
- 5% - Administrative costs

Every ₹100 donated provides meals for one family for 3 days. Join us in fighting hunger and malnutrition in our communities.''',
            'goal_amount': Decimal('2000000'),  # 20 lakh
            'category': 'Food & Nutrition',
            'location': 'Mumbai, Maharashtra',
            'urgency': 'high'
        },
        {
            'title': 'Clean Water Access - Water Scarcity Solution',
            'description': '''Bring clean, safe drinking water to rural communities facing severe water scarcity. Our water project includes:

💧 **Borewell & Hand Pump Installation**
- Installing 50 new borewells in drought-affected areas
- Solar-powered water pumps for sustainable operation
- Water quality testing and purification systems

🚰 **Water Storage Solutions**
- Community water tanks (10,000L capacity each)
- Rainwater harvesting systems
- Household water storage units

🔧 **Maintenance & Training**
- Local technician training programs
- Regular maintenance and repair services
- Water conservation awareness campaigns

🏫 **School Water Programs**
- Clean drinking water facilities in 25 schools
- Separate sanitation facilities for girls
- Hygiene education for students

💰 **Fund Allocation:**
- 50% - Borewell drilling and pump installation
- 20% - Water storage infrastructure
- 15% - Purification systems and testing
- 10% - Training and maintenance
- 5% - Administrative costs

₹500 provides clean water access to one family for an entire year. Help us end water scarcity forever.''',
            'goal_amount': Decimal('1500000'),  # 15 lakh
            'category': 'Water & Sanitation',
            'location': 'Rajasthan & Gujarat',
            'urgency': 'high'
        },
        {
            'title': 'Education for All - Quality Learning Initiative',
            'description': '''Ensure every child gets access to quality education regardless of their economic background. Our education program covers:

📚 **School Infrastructure Development**
- Building 10 new classrooms in rural areas
- Library setup with 1000+ books per school
- Computer labs with internet connectivity
- Science laboratories and equipment

👩‍🏫 **Teacher Training & Support**
- Professional development for 100+ teachers
- Modern teaching methodology workshops
- Digital literacy programs for educators
- Performance incentives and recognition

🎒 **Student Support Programs**
- Free school supplies for 500 students
- Scholarship programs for meritorious students
- Nutritious mid-day meals
- Transportation support for remote areas

💻 **Digital Learning Initiative**
- Tablets/laptops for underprivileged students
- Online learning platform development
- Digital content in local languages
- Internet connectivity in rural schools

💰 **Fund Allocation:**
- 40% - Infrastructure and equipment
- 30% - Teacher salaries and training
- 20% - Student support and scholarships
- 7% - Digital learning resources
- 3% - Administrative costs

₹1000 sponsors one child's complete education for 6 months. Invest in their future today.''',
            'goal_amount': Decimal('2500000'),  # 25 lakh
            'category': 'Education',
            'location': 'Pan India',
            'urgency': 'medium'
        },
        {
            'title': 'Housing Scheme - Homes for the Homeless',
            'description': '''Provide safe, affordable housing for families living in slums and on the streets. Our housing initiative includes:

🏠 **Affordable Housing Construction**
- Building 100 low-cost houses (400 sq ft each)
- Basic amenities: electricity, water, sanitation
- Earthquake-resistant construction techniques
- Community spaces and playgrounds

🔨 **Slum Rehabilitation Program**
- Upgrading existing slum settlements
- Providing legal land titles to residents
- Infrastructure development: roads, drainage
- Waste management systems

🏗️ **Skill Development for Construction**
- Training local youth in construction skills
- Creating employment opportunities
- Women's participation in construction work
- Sustainable building material production

🏘️ **Community Development**
- Healthcare centers in housing colonies
- Schools and anganwadi centers
- Self-help group formation
- Microfinance and livelihood support

💰 **Fund Allocation:**
- 65% - Construction materials and labor
- 15% - Land acquisition and legal processes
- 10% - Infrastructure development
- 7% - Skill training programs
- 3% - Administrative costs

₹20,000 helps build one complete house for a homeless family. Give them the dignity of a home.''',
            'goal_amount': Decimal('3000000'),  # 30 lakh
            'category': 'Housing & Shelter',
            'location': 'Delhi, Bangalore, Pune',
            'urgency': 'medium'
        }
    ]
    
    created_campaigns = []
    
    for i, campaign_data in enumerate(campaigns_data, 1):
        try:
            campaign = Campaign.objects.create(
                title=campaign_data['title'],
                description=campaign_data['description'],
                goal_amount=campaign_data['goal_amount'],
                raised_amount=Decimal('0'),
                category=campaign_data['category'],
                location=campaign_data['location'],
                creator=ngo_user,
                status='active'
            )
            created_campaigns.append(campaign)
            print(f"✅ Created Campaign {i}: {campaign.title}")
            print(f"   Goal: ₹{campaign.goal_amount:,}")
            print(f"   Category: {campaign.category}")
            print(f"   Location: {campaign.location}")
            print()
            
        except Exception as e:
            print(f"❌ Error creating campaign {i}: {e}")
    
    # Add some sample donations to make it realistic
    print("💰 Adding sample donations...")
    
    # Find some donor users
    donor_users = User.objects.filter(profile__role='User')[:5]
    if not donor_users:
        # Create sample donors
        for i in range(3):
            donor = User.objects.create_user(
                username=f'donor_{i+1}',
                email=f'donor{i+1}@example.com',
                password='donor123',
                first_name=f'Donor {i+1}'
            )
            UserProfile.objects.create(
                user=donor,
                role='User',
                status='active'
            )
        donor_users = User.objects.filter(profile__role='User')[:3]
    
    # Add donations to campaigns
    donation_amounts = [5000, 10000, 15000, 25000, 50000, 75000, 100000]
    
    for campaign in created_campaigns:
        # Add 3-5 donations per campaign
        num_donations = min(len(donor_users), 4)
        total_donated = Decimal('0')
        
        for j in range(num_donations):
            donor = donor_users[j % len(donor_users)]
            amount = Decimal(str(donation_amounts[j % len(donation_amounts)]))
            
            # Don't exceed 80% of goal
            if total_donated + amount > campaign.goal_amount * Decimal('0.8'):
                amount = campaign.goal_amount * Decimal('0.8') - total_donated
                if amount <= 0:
                    break
            
            try:
                donation = Donation.objects.create(
                    campaign=campaign,
                    donor=donor,
                    amount=amount,
                    payment_method='razorpay',
                    payment_status='completed',
                    donor_name=donor.first_name or donor.username,
                    donor_email=donor.email
                )
                total_donated += amount
                print(f"   💸 {donor.first_name}: ₹{amount:,}")
                
            except Exception as e:
                print(f"   ❌ Error creating donation: {e}")
        
        # Update campaign raised amount
        campaign.raised_amount = total_donated
        campaign.save()
        
        print(f"   📊 Total raised: ₹{total_donated:,} / ₹{campaign.goal_amount:,}")
        print()
    
    print("=" * 50)
    print("🎉 CAMPAIGN CREATION COMPLETE!")
    print()
    print("📋 SUMMARY:")
    for i, campaign in enumerate(created_campaigns, 1):
        percentage = (campaign.raised_amount / campaign.goal_amount) * 100
        print(f"{i}. {campaign.title}")
        print(f"   Progress: {percentage:.1f}% (₹{campaign.raised_amount:,} / ₹{campaign.goal_amount:,})")
        print(f"   Remaining: ₹{campaign.goal_amount - campaign.raised_amount:,}")
        print()
    
    print("🔗 Access campaigns at: http://localhost:5173/campaigns")
    print("💡 Test donation overflow protection in campaign details!")

if __name__ == "__main__":
    create_enhanced_campaigns()