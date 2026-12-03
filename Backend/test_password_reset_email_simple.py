"""
Simple test script to verify password reset email functionality
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from utils.django_email_service import send_email

def test_password_reset_email():
    """Test sending password reset confirmation email"""
    
    test_email = "luffyraj29@gmail.com"  # Your email
    
    email_body = """
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
            <h2 style="color: #4F46E5;">Password Changed Successfully</h2>
            <p>Hello,</p>
            <p>Your password has been successfully changed.</p>
            <p>If you did not make this change, please contact us immediately.</p>
            <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #eee;">
                <p style="color: #666; font-size: 14px;">
                    Best regards,<br>
                    Donaura Team
                </p>
            </div>
        </div>
    </body>
    </html>
    """
    
    print(f"Sending test email to {test_email}...")
    result = send_email(
        to_email=test_email,
        subject='Test: Password Changed Successfully - Donaura',
        body=email_body
    )
    
    print(f"Result: {result}")
    
    if result.get('success'):
        print("✅ Email sent successfully!")
        print("Check your inbox (and spam folder) for the email.")
    else:
        print(f"❌ Failed to send email: {result.get('message')}")

if __name__ == '__main__':
    test_password_reset_email()
