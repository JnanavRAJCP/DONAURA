#!/usr/bin/env python3
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import Campaign
from decimal import Decimal

try:
    ngo_user = User.objects.get(username='help_foundation')
    
    campaigns_data = [
        {
            'title': 'Education for Underprivileged Children',
            'description': 'Help us provide quality education, books, and school supplies to children from low-income families.',
            'category': 'education',
            'goal_amount': Decimal('50000.00'),
            'location': 'Mumbai, Maharashtra'
        },
        {
            'title': 'Emergency Medical Fund',
            'description': 'Support families facing medical emergencies who cannot afford treatment.',
            'category': 'healthcare',
            'goal_amount': Decimal('75000.00'),
            'location': 'Delhi, India'
        },
        {
            'title': 'Feed the Hungry - Community Kitchen',
            'description': 'Help us run community kitchens that provide nutritious meals to homeless individuals.',
            'category': 'food',
            'goal_amount': Decimal('30000.00'),
            'location': 'Bangalore, Karnataka'
        },
        {
            'title': 'Plant Trees, Save Environment',
            'description': 'Join our mission to plant 10,000 trees and create green spaces in urban areas.',
            'category': 'environment',
            'goal_amount': Decimal('40000.00'),
            'location': 'Pune, Maharashtra'
        }
    ]
    
    for campaign_data in campaigns_data:
        if not Campaign.objects.filter(title=campaign_data['title']).exists():
            Campaign.objects.create(creator=ngo_user, **campaign_data)
            print(f"Created: {campaign_data['title']}")
    
    print(f"Total campaigns: {Campaign.objects.count()}")
    
except Exception as e:
    print(f"Error: {e}")