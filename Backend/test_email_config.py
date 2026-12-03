#!/usr/bin/env python3
"""
Test email configuration
"""
import os
import django
import sys

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.core.mail import send_mail
from django.conf import settings

print("=" * 60)
print("EMAIL CONFIGURATION TEST")
print("=" * 60)

print(f"\n📧 Email Settings:")
print(f"   EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
print(f"   EMAIL_HOST: {settings.EMAIL_HOST}")
print(f"   EMAIL_PORT: {settings.EMAIL_PORT}")
print(f"   EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
print(f"   EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
print(f"   EMAIL_HOST_PASSWORD: {'*' * len(settings.EMAIL_HOST_PASSWORD) if settings.EMAIL_HOST_PASSWORD else 'NOT SET'}")
print(f"   DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")

print(f"\n🧪 Testing email sending...")

try:
    result = send_mail(
        subject='DONAURA - Test Email',
        message='This is a test email from DONAURA. If you receive this, email configuration is working!',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=['test@example.com'],  # This will fail but show us the error
        fail_silently=False,
    )
    print(f"✅ Email sent successfully! Result: {result}")
except Exception as e:
    print(f"❌ Email sending failed!")
    print(f"   Error type: {type(e).__name__}")
    print(f"   Error message: {str(e)}")
    
    # Check common issues
    print(f"\n🔍 Troubleshooting:")
    if "authentication" in str(e).lower() or "535" in str(e):
        print("   ⚠️  Authentication failed - Check:")
        print("      1. Gmail address is correct")
        print("      2. App Password is correct (16 characters, no spaces)")
        print("      3. 2-Step Verification is enabled on Gmail")
        print("      4. App Password was generated from: https://myaccount.google.com/apppasswords")
    elif "connection" in str(e).lower():
        print("   ⚠️  Connection failed - Check:")
        print("      1. Internet connection")
        print("      2. Firewall settings")
        print("      3. Port 587 is not blocked")

print("\n" + "=" * 60)
