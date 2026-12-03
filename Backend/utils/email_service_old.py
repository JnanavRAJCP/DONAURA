"""
Email service for sending OTP and notifications
Uses Nodemailer via subprocess for email sending
"""

import os
import json
import subprocess
import random
import string
from django.conf import settings

class EmailService:
    def __init__(self):
        self.smtp_config = {
            'host': 'smtp.gmail.com',
            'port': 587,
            'secure': False,
            'auth': {
                'user': os.getenv('EMAIL_USER', 'luffyraj29@gmail.com'),
                'pass': os.getenv('EMAIL_PASS', 'your-app-password')
            }
        }
    
    def generate_otp(self, length=6):
        """Generate a random OTP"""
        return ''.join(random.choices(string.digits, k=length))
    
    def send_otp_email(self, to_email, otp, user_name="User"):
        """Send OTP email using Nodemailer"""
        try:
            # Create email content
            email_data = {
                'to': to_email,
                'subject': 'DONAURA - Email Verification OTP',
                'html': f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; text-align: center;">
                        <h1 style="color: white; margin: 0;">DONAURA</h1>
                        <p style="color: white; margin: 5px 0;">Donation Platform</p>
                    </div>
                    
                    <div style="padding: 30px; background: #f9f9f9;">
                        <h2 style="color: #333;">Welcome to DONAURA!</h2>
                        <p>Hello {user_name},</p>
                        <p>Thank you for registering with DONAURA. To complete your account verification, please use the OTP below:</p>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <div style="background: #667eea; color: white; padding: 15px 30px; border-radius: 8px; font-size: 24px; font-weight: bold; letter-spacing: 3px; display: inline-block;">
                                {otp}
                            </div>
                        </div>
                        
                        <p><strong>This OTP is valid for 10 minutes.</strong></p>
                        <p>If you didn't create an account with DONAURA, please ignore this email.</p>
                        
                        <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                        <p style="color: #666; font-size: 12px;">
                            This is an automated email. Please do not reply to this email.
                        </p>
                    </div>
                </div>
                """
            }
            
            # Write email data to temporary file
            import tempfile
            temp_file = os.path.join(tempfile.gettempdir(), 'email_data.json')
            with open(temp_file, 'w') as f:
                json.dump(email_data, f)
            
            # Call Node.js script to send email
            node_script = os.path.join(os.path.dirname(__file__), 'send_email.js')
            result = subprocess.run(
                ['node', node_script, temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Clean up temp file
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            if result.returncode == 0:
                return {'success': True, 'message': 'OTP sent successfully'}
            else:
                return {'success': False, 'message': f'Failed to send email: {result.stderr}'}
                
        except Exception as e:
            return {'success': False, 'message': f'Email service error: {str(e)}'}
    
    def send_welcome_email(self, to_email, user_name, role):
        """Send welcome email after successful registration"""
        try:
            role_text = "Individual Donor" if role == "User" else "NGO Organization"
            
            email_data = {
                'to': to_email,
                'subject': 'Welcome to DONAURA - Registration Successful!',
                'html': f"""
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; text-align: center;">
                        <h1 style="color: white; margin: 0;">DONAURA</h1>
                        <p style="color: white; margin: 5px 0;">Donation Platform</p>
                    </div>
                    
                    <div style="padding: 30px; background: #f9f9f9;">
                        <h2 style="color: #333;">Welcome to DONAURA, {user_name}! 🎉</h2>
                        <p>Your account has been successfully created as a <strong>{role_text}</strong>.</p>
                        
                        <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0;">
                            <h3 style="color: #667eea;">What you can do now:</h3>
                            <ul style="color: #333;">
                                {"<li>Browse and support meaningful campaigns</li><li>Make secure donations</li><li>Track your donation history</li>" if role == "User" else "<li>Create and manage donation campaigns</li><li>Track campaign progress</li><li>Manage your organization profile</li>"}
                            </ul>
                        </div>
                        
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="http://localhost:5174/login" style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold;">
                                Login to Your Account
                            </a>
                        </div>
                        
                        <p>Thank you for joining our mission to make donations transparent and impactful!</p>
                        
                        <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                        <p style="color: #666; font-size: 12px;">
                            This is an automated email. Please do not reply to this email.
                        </p>
                    </div>
                </div>
                """
            }
            
            # Write email data to temporary file
            import tempfile
            temp_file = os.path.join(tempfile.gettempdir(), 'welcome_email_data.json')
            with open(temp_file, 'w') as f:
                json.dump(email_data, f)
            
            # Call Node.js script to send email
            node_script = os.path.join(os.path.dirname(__file__), 'send_email.js')
            result = subprocess.run(
                ['node', node_script, temp_file],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Clean up temp file
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            if result.returncode == 0:
                return {'success': True, 'message': 'Welcome email sent successfully'}
            else:
                return {'success': False, 'message': f'Failed to send welcome email: {result.stderr}'}
                
        except Exception as e:
            return {'success': False, 'message': f'Welcome email service error: {str(e)}'}

# Global instance
email_service = EmailService()