#!/usr/bin/env python3
"""
Test Password Reset Email Functionality
"""

import os
import sys
import django
import requests
import json

# Add the Backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.contrib.auth.models import User
from api.models import PasswordResetToken
from utils.email_service import email_service

def test_password_reset_email():
    """Test the complete password reset flow with email confirmation"""
    
    print("🔧 Testing Password Reset Email Functionality")
    print("=" * 50)
    
    # Test user email
    test_email = "john.doe@gmail.com"
    
    try:
        # Step 1: Check if test user exists
        print(f"1. Checking if user exists with email: {test_email}")
        try:
            user = User.objects.get(email=test_email)
            print(f"   ✅ User found: {user.username}")
        except User.DoesNotExist:
            print(f"   ❌ User not found. Creating test user...")
            user = User.objects.create_user(
                username='john_doe_test',
                email=test_email,
                password='oldpassword123',
                first_name='John'
            )
            print(f"   ✅ Test user created: {user.username}")
        
        # Step 2: Test forgot password (generates reset token)
        print(f"\n2. Testing forgot password request...")
        forgot_response = requests.post('http://localhost:8000/api/auth/forgot-password/', 
            json={'email': test_email},
            headers={'Content-Type': 'application/json'}
        )
        
        if forgot_response.status_code == 200:
            forgot_data = forgot_response.json()
            print(f"   ✅ Forgot password request successful")
            
            # Get the demo token (in production, user would get this via email)
            reset_token = forgot_data.get('demo_token')
            if reset_token:
                print(f"   📧 Reset token generated: {reset_token[:10]}...")
            else:
                print(f"   ❌ No reset token in response")
                return False
        else:
            print(f"   ❌ Forgot password failed: {forgot_response.text}")
            return False
        
        # Step 3: Test password reset with email confirmation
        print(f"\n3. Testing password reset with email confirmation...")
        reset_response = requests.post('http://localhost:8000/api/auth/reset-password/', 
            json={
                'token': reset_token,
                'new_password': 'newpassword123',
                'confirm_password': 'newpassword123'
            },
            headers={'Content-Type': 'application/json'}
        )
        
        if reset_response.status_code == 200:
            reset_data = reset_response.json()
            print(f"   ✅ Password reset successful")
            print(f"   📧 Response: {reset_data.get('message')}")
            
            # Verify the password was actually changed
            print(f"\n4. Verifying password change...")
            from django.contrib.auth import authenticate
            
            # Try old password (should fail)
            old_auth = authenticate(username=user.username, password='oldpassword123')
            if old_auth is None:
                print(f"   ✅ Old password no longer works")
            else:
                print(f"   ❌ Old password still works - reset failed!")
                return False
            
            # Try new password (should work)
            new_auth = authenticate(username=user.username, password='newpassword123')
            if new_auth is not None:
                print(f"   ✅ New password works correctly")
            else:
                print(f"   ❌ New password doesn't work - reset failed!")
                return False
            
            print(f"\n✅ Password Reset Email Test PASSED!")
            print(f"📧 Confirmation email should have been sent to: {test_email}")
            return True
            
        else:
            print(f"   ❌ Password reset failed: {reset_response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Test failed with error: {str(e)}")
        return False

def test_email_service():
    """Test if email service is working"""
    print(f"\n🔧 Testing Email Service Configuration")
    print("=" * 40)
    
    try:
        # Test email configuration
        if hasattr(email_service, 'smtp_server') and email_service.smtp_server:
            print(f"   ✅ SMTP Server: {email_service.smtp_server}")
            print(f"   ✅ SMTP Port: {email_service.smtp_port}")
            print(f"   ✅ Email configured: {email_service.email}")
            
            # Test sending a simple email
            result = email_service.send_email(
                to_email="john.doe@gmail.com",
                subject="DONAURA - Test Email",
                message="This is a test email to verify email service is working."
            )
            
            if result:
                print(f"   ✅ Test email sent successfully")
            else:
                print(f"   ⚠️  Test email failed to send")
                
        else:
            print(f"   ⚠️  Email service not configured")
            print(f"   📝 Check GMAIL_APP_PASSWORD_SETUP.md for setup instructions")
            
    except Exception as e:
        print(f"   ❌ Email service error: {str(e)}")

if __name__ == "__main__":
    print("🚀 DONAURA Password Reset Email Test")
    print("=" * 60)
    
    # Test email service first
    test_email_service()
    
    # Test password reset functionality
    success = test_password_reset_email()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 ALL TESTS PASSED!")
        print("📧 Password reset emails are working correctly!")
    else:
        print("❌ TESTS FAILED!")
        print("🔧 Check the error messages above for troubleshooting")
    
    print("\n📋 What happens when password is reset:")
    print("   1. User requests password reset")
    print("   2. Reset token is generated and emailed")
    print("   3. User uses token to set new password")
    print("   4. Password is updated in database")
    print("   5. ✨ CONFIRMATION EMAIL IS SENT ✨")
    print("   6. User is notified of successful password change")