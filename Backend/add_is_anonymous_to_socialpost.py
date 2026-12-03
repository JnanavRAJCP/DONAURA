"""
Script to add is_anonymous field to SocialPost model
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.core.management import call_command

print("Creating migration for is_anonymous field...")
call_command('makemigrations', 'api')
print("\nApplying migration...")
call_command('migrate', 'api')
print("\n✅ Migration complete!")
