#!/usr/bin/env python3
"""
DONAURA Presentation Reset Script
Clears all data and creates fresh demo data for presentations
"""

import os
import django
import sys
from decimal import Decimal
from datetime import datetime, timedelta
import random

# Add the Backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from api.models import (
    UserProfile, Campaign, Donation, Receipt, 
    SocialPost, PostLike, Comment, CommentLike, FAQ
)

def clear_all_data():
    """Clear all existing data"""
    print("🗑️  Clearing all existing data...")
    
    # Clear in reverse dependency order
    CommentLike.objects.all().delete()
    Comment.objects.all().delete()
    PostLike.objects.all().delete()
    SocialPost.objects.all().delete()
    Receipt.objects.all().delete()
    Donation.objects.all().delete()
    Campaign.objects.all().delete()
    UserProfile.objects.all().delete()
    User.objects.filter(is_superuser=False).delete()  # Keep superuser
    FAQ.objects.all().delete()
    
    print("✅ All data cleared!")

def create_demo_users():
    """Create demo users for presentation"""
    print("👥 Creating demo users...")
    
    users_data = [
        # Admin user (if doesn't exist)
        {
            'username': 'admin',
            'email': 'admin@donaura.com',
            'first_name': 'Admin',
            'last_name': 'User',
            'password': 'admin123',
            'role': 'Admin',
            'is_superuser': True,
            'is_staff': True
        },
        # Regular donors
        {
            'username': 'john_doe',
            'email': 'john.doe@gmail.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'password': 'password123',
            'role': 'User'
        },
        {
            'username': 'sarah_smith',
            'email': 'sarah.smith@gmail.com',
            'first_name': 'Sarah',
            'last_name': 'Smith',
            'password': 'password123',
            'role': 'User'
        },
        {
            'username': 'mike_johnson',
            'email': 'mike.johnson@gmail.com',
            'first_name': 'Mike',
            'last_name': 'Johnson',
            'password': 'password123',
            'role': 'User'
        },
        # NGO users
        {
            'username': 'help_foundation',
            'email': 'contact@helpfoundation.org',
            'first_name': 'Help',
            'last_name': 'Foundation',
            'password': 'password123',
            'role': 'Benificiary',
            'organization_name': 'Help Foundation',
            'registration_number': 'NGO001'
        },
        {
            'username': 'care_trust',
            'email': 'info@caretrust.org',
            'first_name': 'Care',
            'last_name': 'Trust',
            'password': 'password123',
            'role': 'Benificiary',
            'organization_name': 'Care Trust',
            'registration_number': 'NGO002'
        },
        {
            'username': 'green_earth',
            'email': 'contact@greenearth.org',
            'first_name': 'Green',
            'last_name': 'Earth',
            'password': 'password123',
            'role': 'Benificiary',
            'organization_name': 'Green Earth Foundation',
            'registration_number': 'NGO003'
        },
        {
            'username': 'education_first',
            'email': 'hello@educationfirst.org',
            'first_name': 'Education',
            'last_name': 'First',
            'password': 'password123',
            'role': 'Benificiary',
            'organization_name': 'Education First NGO',
            'registration_number': 'NGO004'
        }
    ]
    
    created_users = {}
    
    for user_data in users_data:
        # Check if user already exists
        if User.objects.filter(username=user_data['username']).exists():
            user = User.objects.get(username=user_data['username'])
            print(f"  ℹ️  User {user_data['username']} already exists")
        else:
            # Create user
            user = User.objects.create_user(
                username=user_data['username'],
                email=user_data['email'],
                first_name=user_data['first_name'],
                last_name=user_data['last_name'],
                password=user_data['password']
            )
            
            if user_data.get('is_superuser'):
                user.is_superuser = True
                user.is_staff = True
                user.save()
        
        # Create or update profile
        profile_data = {
            'role': user_data['role'],
            'status': 'active',
            'phone_number': f"+91{random.randint(7000000000, 9999999999)}"
        }
        
        if user_data['role'] == 'Benificiary':
            profile_data.update({
                'organization_name': user_data.get('organization_name'),
                'registration_number': user_data.get('registration_number'),
                'verified_at': timezone.now()
            })
        
        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults=profile_data
        )
        
        if not created:
            for key, value in profile_data.items():
                setattr(profile, key, value)
            profile.save()
        
        created_users[user_data['username']] = user
        print(f"  ✅ Created/Updated user: {user_data['username']} ({user_data['role']})")
    
    return created_users

def create_demo_campaigns(users):
    """Create demo campaigns"""
    print("🎯 Creating demo campaigns...")
    
    campaigns_data = [
        {
            'title': 'Education for Underprivileged Children',
            'description': 'Help us provide quality education, books, and school supplies to children from low-income families. Every donation helps a child stay in school and build a better future.',
            'category': 'education',
            'goal_amount': Decimal('50000.00'),
            'raised_amount': Decimal('32500.00'),
            'creator': 'education_first',
            'location': 'Mumbai, Maharashtra'
        },
        {
            'title': 'Emergency Medical Fund',
            'description': 'Support families facing medical emergencies who cannot afford treatment. Your contribution can save lives and provide hope to those in critical need.',
            'category': 'healthcare',
            'goal_amount': Decimal('75000.00'),
            'raised_amount': Decimal('48750.00'),
            'creator': 'care_trust',
            'location': 'Delhi, India'
        },
        {
            'title': 'Feed the Hungry - Community Kitchen',
            'description': 'Help us run community kitchens that provide nutritious meals to homeless individuals and families in need. No one should go to bed hungry.',
            'category': 'food',
            'goal_amount': Decimal('30000.00'),
            'raised_amount': Decimal('22100.00'),
            'creator': 'help_foundation',
            'location': 'Bangalore, Karnataka'
        },
        {
            'title': 'Plant Trees, Save Environment',
            'description': 'Join our mission to plant 10,000 trees and create green spaces in urban areas. Help us fight climate change and create a sustainable future.',
            'category': 'environment',
            'goal_amount': Decimal('40000.00'),
            'raised_amount': Decimal('15600.00'),
            'creator': 'green_earth',
            'location': 'Pune, Maharashtra'
        }
    ]
    
    created_campaigns = []
    
    for campaign_data in campaigns_data:
        creator_user = users[campaign_data.pop('creator')]
        
        campaign = Campaign.objects.create(
            creator=creator_user,
            **campaign_data
        )
        
        created_campaigns.append(campaign)
        print(f"  ✅ Created campaign: {campaign.title}")
    
    return created_campaigns

def create_demo_donations(users, campaigns):
    """Create demo donations"""
    print("💰 Creating demo donations...")
    
    donor_users = [users['john_doe'], users['sarah_smith'], users['mike_johnson']]
    
    donations_data = [
        # Education campaign donations
        {'campaign': campaigns[0], 'donor': users['john_doe'], 'amount': Decimal('5000.00'), 'message': 'Happy to support education!'},
        {'campaign': campaigns[0], 'donor': users['sarah_smith'], 'amount': Decimal('10000.00'), 'message': 'Every child deserves education.'},
        {'campaign': campaigns[0], 'donor': users['mike_johnson'], 'amount': Decimal('7500.00'), 'message': 'Great cause!'},
        {'campaign': campaigns[0], 'donor': users['john_doe'], 'amount': Decimal('10000.00'), 'message': 'Additional support for books.'},
        
        # Healthcare campaign donations
        {'campaign': campaigns[1], 'donor': users['sarah_smith'], 'amount': Decimal('15000.00'), 'message': 'Hope this helps save lives.'},
        {'campaign': campaigns[1], 'donor': users['mike_johnson'], 'amount': Decimal('12500.00'), 'message': 'Medical care is essential.'},
        {'campaign': campaigns[1], 'donor': users['john_doe'], 'amount': Decimal('21250.00'), 'message': 'Supporting healthcare for all.'},
        
        # Food campaign donations
        {'campaign': campaigns[2], 'donor': users['john_doe'], 'amount': Decimal('3000.00'), 'message': 'No one should go hungry.'},
        {'campaign': campaigns[2], 'donor': users['sarah_smith'], 'amount': Decimal('8100.00'), 'message': 'Food is a basic right.'},
        {'campaign': campaigns[2], 'donor': users['mike_johnson'], 'amount': Decimal('11000.00'), 'message': 'Keep up the good work!'},
        
        # Environment campaign donations
        {'campaign': campaigns[3], 'donor': users['sarah_smith'], 'amount': Decimal('5600.00'), 'message': 'For a greener future!'},
        {'campaign': campaigns[3], 'donor': users['john_doe'], 'amount': Decimal('10000.00'), 'message': 'Trees are life.'},
    ]
    
    created_donations = []
    
    for i, donation_data in enumerate(donations_data):
        donation = Donation.objects.create(
            donor=donation_data['donor'],
            campaign=donation_data['campaign'],
            amount=donation_data['amount'],
            donor_name=f"{donation_data['donor'].first_name} {donation_data['donor'].last_name}",
            donor_email=donation_data['donor'].email,
            donor_phone=f"+91{random.randint(7000000000, 9999999999)}",
            message=donation_data['message'],
            payment_status='completed',
            transaction_id=f"TXN{1000 + i}",
            created_at=timezone.now() - timedelta(days=random.randint(1, 30))
        )
        
        # Create receipt
        Receipt.objects.create(
            donation=donation,
            receipt_number=f"RCP2024{1000 + i:06d}",
            financial_year="2024-25"
        )
        
        created_donations.append(donation)
    
    print(f"  ✅ Created {len(created_donations)} donations with receipts")
    return created_donations

def create_demo_social_posts(users, campaigns, donations):
    """Create demo social posts"""
    print("📱 Creating demo social posts...")
    
    posts_data = [
        {
            'author': users['john_doe'],
            'post_type': 'donation',
            'content': '🎉 Just donated ₹5,000 to help underprivileged children get education! Every child deserves a chance to learn and grow. #EducationForAll #DONAURA',
            'campaign': campaigns[0]
        },
        {
            'author': users['sarah_smith'],
            'post_type': 'milestone',
            'content': '🏥 Amazing news! The Emergency Medical Fund has reached 65% of its goal! Together we can save more lives. Thank you to all donors! #Healthcare #CommunitySupport',
            'campaign': campaigns[1]
        },
        {
            'author': users['help_foundation'],
            'post_type': 'campaign',
            'content': '🍽️ Our community kitchen served 500 meals this week! Thanks to your donations, no one in our neighborhood goes to bed hungry. #FeedTheHungry #CommunityKitchen',
            'campaign': campaigns[2]
        },
        {
            'author': users['mike_johnson'],
            'post_type': 'story',
            'content': '🌱 Visited the tree plantation site today. Seeing 100+ saplings growing strong thanks to our donations fills my heart with joy! #Environment #GreenFuture',
            'campaign': campaigns[3]
        },
        {
            'author': users['green_earth'],
            'post_type': 'campaign',
            'content': '🌍 Climate change is real, but so is our power to fight it! Join our tree plantation drive. Every tree counts, every donation matters! #ClimateAction #PlantTrees'
        },
        {
            'author': users['care_trust'],
            'post_type': 'story',
            'content': '❤️ Met little Priya today whose surgery was successful thanks to your donations. Her smile is worth everything! Medical care should be accessible to all. #HealthcareForAll'
        }
    ]
    
    created_posts = []
    
    for i, post_data in enumerate(posts_data):
        post = SocialPost.objects.create(
            author=post_data['author'],
            post_type=post_data['post_type'],
            content=post_data['content'],
            campaign=post_data.get('campaign'),
            created_at=timezone.now() - timedelta(hours=random.randint(1, 72))
        )
        
        # Add some likes
        likers = random.sample(list(users.values()), random.randint(2, 4))
        for liker in likers:
            if liker != post.author:
                PostLike.objects.create(user=liker, post=post)
        
        created_posts.append(post)
        print(f"  ✅ Created post by {post.author.username}")
    
    return created_posts

def create_demo_comments(users, posts):
    """Create demo comments on posts"""
    print("💬 Creating demo comments...")
    
    comments_data = [
        {
            'post': posts[0],
            'author': users['sarah_smith'],
            'content': 'This is so inspiring! I donated too. Education changes everything! 📚'
        },
        {
            'post': posts[0],
            'author': users['mike_johnson'],
            'content': 'Amazing work John! Keep spreading the word about education. 👏'
        },
        {
            'post': posts[1],
            'author': users['john_doe'],
            'content': 'Healthcare is a basic right. Happy to see this progress! 🏥❤️'
        },
        {
            'post': posts[2],
            'author': users['sarah_smith'],
            'content': '500 meals! That\'s incredible impact. Thank you for your service! 🙏'
        },
        {
            'post': posts[3],
            'author': users['john_doe'],
            'content': 'Trees are the lungs of our planet. Great initiative! 🌳'
        }
    ]
    
    created_comments = []
    
    for comment_data in comments_data:
        comment = Comment.objects.create(
            post=comment_data['post'],
            author=comment_data['author'],
            content=comment_data['content'],
            created_at=timezone.now() - timedelta(minutes=random.randint(30, 1440))
        )
        
        # Add some likes to comments
        if random.choice([True, False]):
            CommentLike.objects.create(
                user=random.choice(list(users.values())),
                comment=comment
            )
        
        created_comments.append(comment)
    
    print(f"  ✅ Created {len(created_comments)} comments")
    return created_comments

def create_demo_faqs():
    """Create demo FAQs"""
    print("❓ Creating demo FAQs...")
    
    faqs_data = [
        {
            'question': 'How do I donate to a campaign?',
            'answer': 'Simply browse our campaigns, click "Donate Now" on any campaign, enter your amount (minimum ₹10, no maximum limit), and complete the secure payment process. You\'ll receive an instant email receipt.',
            'category': 'donations',
            'order': 1
        },
        {
            'question': 'Is there a limit on donation amounts?',
            'answer': 'No! DONAURA features unlimited donations. You can donate any amount above ₹10. Campaigns can exceed their targets to help more people. The more you give, the more impact we create together!',
            'category': 'donations',
            'order': 2
        },
        {
            'question': 'How do I create a campaign?',
            'answer': 'Only verified NGOs can create campaigns. Register as an NGO, submit verification documents, wait for admin approval, then access the campaign creation feature in your dashboard.',
            'category': 'campaigns',
            'order': 3
        },
        {
            'question': 'How are funds allocated?',
            'answer': '70% goes directly to beneficiaries, 20% for program operations, and 10% for administrative costs. We maintain complete transparency with real-time tracking of fund usage.',
            'category': 'transparency',
            'order': 4
        },
        {
            'question': 'Do I get a receipt for tax purposes?',
            'answer': 'Yes! You receive an instant email receipt with tax exemption details under Section 80G for all donations. Receipts include donation amount, date, and NGO details.',
            'category': 'receipts',
            'order': 5
        },
        {
            'question': 'How secure is the platform?',
            'answer': 'DONAURA uses bank-level security with SSL encryption, secure payment gateways, email OTP verification, and regular security audits. Your data and donations are completely safe.',
            'category': 'security',
            'order': 6
        },
        {
            'question': 'Can I track my donation impact?',
            'answer': 'Absolutely! Our AI-powered system calculates real-time impact metrics. You can see exactly how many people your donations have helped across different categories like education, healthcare, and food.',
            'category': 'impact',
            'order': 7
        },
        {
            'question': 'What is the AI chatbot for?',
            'answer': 'Our AI assistant helps you with platform information, campaign details, donation processes, and impact calculations. It has complete knowledge about DONAURA and can answer any questions 24/7.',
            'category': 'features',
            'order': 8
        }
    ]
    
    for faq_data in faqs_data:
        FAQ.objects.create(**faq_data)
    
    print(f"  ✅ Created {len(faqs_data)} FAQs")

def update_campaign_stats():
    """Update campaign raised amounts based on donations"""
    print("📊 Updating campaign statistics...")
    
    for campaign in Campaign.objects.all():
        total_raised = campaign.donations.filter(payment_status='completed').aggregate(
            total=django.db.models.Sum('amount')
        )['total'] or Decimal('0.00')
        
        campaign.raised_amount = total_raised
        campaign.save()
        
        print(f"  ✅ Updated {campaign.title}: ₹{total_raised}")

def clear_frontend_cache():
    """Create a script to clear frontend localStorage"""
    print("🧹 Creating frontend cache clear script...")
    
    clear_script = """
<!DOCTYPE html>
<html>
<head>
    <title>DONAURA - Clear Cache</title>
    <style>
        body { font-family: Arial, sans-serif; text-align: center; padding: 50px; background: #f0f0f0; }
        .container { background: white; padding: 30px; border-radius: 10px; max-width: 500px; margin: 0 auto; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        button { background: #4f46e5; color: white; padding: 15px 30px; border: none; border-radius: 8px; font-size: 16px; cursor: pointer; margin: 10px; }
        button:hover { background: #4338ca; }
        .success { color: #10b981; font-weight: bold; margin-top: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 DONAURA Presentation Reset</h1>
        <p>Clear all cached data for fresh demo experience</p>
        
        <button onclick="clearAllCache()">Clear All Cache</button>
        <button onclick="window.location.reload()">Refresh Page</button>
        
        <div id="result"></div>
        
        <h3>What gets cleared:</h3>
        <ul style="text-align: left;">
            <li>User authentication data</li>
            <li>Social feed posts</li>
            <li>Saved posts and comments</li>
            <li>Recent searches</li>
            <li>All localStorage data</li>
        </ul>
    </div>

    <script>
        function clearAllCache() {
            try {
                // Clear all localStorage
                localStorage.clear();
                
                // Clear sessionStorage
                sessionStorage.clear();
                
                // Clear specific items that might exist
                const itemsToClear = [
                    'isAuthed', 'token', 'role', 'currentUserEmail', 'userId',
                    'social_posts', 'saved_posts', 'post_comments', 'recent_searches',
                    'user_stories', 'campaign_cache', 'donation_history'
                ];
                
                itemsToClear.forEach(item => {
                    localStorage.removeItem(item);
                    sessionStorage.removeItem(item);
                });
                
                document.getElementById('result').innerHTML = 
                    '<div class="success">✅ All cache cleared successfully!<br>Ready for fresh demo experience!</div>';
                
                // Auto refresh after 2 seconds
                setTimeout(() => {
                    window.location.href = 'http://localhost:5173';
                }, 2000);
                
            } catch (error) {
                document.getElementById('result').innerHTML = 
                    '<div style="color: red;">❌ Error: ' + error.message + '</div>';
            }
        }
        
        // Auto-clear on page load if requested
        if (window.location.search.includes('auto=true')) {
            clearAllCache();
        }
    </script>
</body>
</html>
    """
    
    with open('clear_presentation_cache.html', 'w') as f:
        f.write(clear_script)
    
    print("  ✅ Created clear_presentation_cache.html")

def main():
    """Main reset function"""
    print("🎬 DONAURA PRESENTATION RESET")
    print("=" * 50)
    
    try:
        # Step 1: Clear all existing data
        clear_all_data()
        
        # Step 2: Create demo users
        users = create_demo_users()
        
        # Step 3: Create demo campaigns
        campaigns = create_demo_campaigns(users)
        
        # Step 4: Create demo donations
        donations = create_demo_donations(users, campaigns)
        
        # Step 5: Update campaign statistics
        update_campaign_stats()
        
        # Step 6: Create social posts
        posts = create_demo_social_posts(users, campaigns, donations)
        
        # Step 7: Create comments
        comments = create_demo_comments(users, posts)
        
        # Step 8: Create FAQs
        create_demo_faqs()
        
        # Step 9: Create frontend cache clear script
        clear_frontend_cache()
        
        print("\n" + "=" * 50)
        print("🎉 PRESENTATION RESET COMPLETED!")
        print("\n📊 Demo Data Summary:")
        print(f"  👥 Users: {User.objects.count()}")
        print(f"  🎯 Campaigns: {Campaign.objects.count()}")
        print(f"  💰 Donations: {Donation.objects.count()}")
        print(f"  📱 Social Posts: {SocialPost.objects.count()}")
        print(f"  💬 Comments: {Comment.objects.count()}")
        print(f"  ❓ FAQs: {FAQ.objects.count()}")
        
        print("\n🔑 Demo Login Credentials:")
        print("  Admin: admin / admin123")
        print("  Donor: john.doe@gmail.com / password123")
        print("  NGO: contact@helpfoundation.org / password123")
        
        print("\n🚀 Next Steps:")
        print("1. Open clear_presentation_cache.html to clear frontend cache")
        print("2. Start backend: python manage.py runserver")
        print("3. Start frontend: npm run dev")
        print("4. Demo ready at http://localhost:5173")
        
        print("\n✨ All features are now ready for presentation!")
        
    except Exception as e:
        print(f"\n❌ Error during reset: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()