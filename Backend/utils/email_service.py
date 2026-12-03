"""
Email service for sending OTP and notifications
Uses Nodemailer via subprocess for email sending
"""

import os
import json
import subprocess
import random
import string
import tempfile
from django.conf import settings
from dotenv import load_dotenv

# Load environment variables from .env file
import pathlib
env_path = pathlib.Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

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
    
    def _send_email_via_node(self, email_data, email_type="email"):
        """Helper method to send email via Node.js"""
        try:
            # Write email data to temporary file
            temp_file = os.path.join(tempfile.gettempdir(), f'{email_type}_data.json')
            with open(temp_file, 'w') as f:
                json.dump(email_data, f)
            
            # Call Node.js script to send email
            node_script = os.path.join(os.path.dirname(__file__), 'send_email.js')
            
            # Pass environment variables to Node.js
            env = os.environ.copy()
            env['EMAIL_USER'] = os.getenv('EMAIL_USER', 'luffyraj29@gmail.com')
            env['EMAIL_PASS'] = os.getenv('EMAIL_PASS', 'your-app-password')
            
            result = subprocess.run(
                ['node', node_script, temp_file],
                capture_output=True,
                text=True,
                timeout=30,
                env=env
            )
            
            # Clean up temp file
            if os.path.exists(temp_file):
                os.remove(temp_file)
            
            if result.returncode == 0:
                return {'success': True, 'message': f'{email_type.title()} sent successfully'}
            else:
                return {'success': False, 'message': f'Failed to send {email_type}: {result.stderr}'}
                
        except Exception as e:
            return {'success': False, 'message': f'{email_type.title()} service error: {str(e)}'}
    
    def send_otp_email(self, to_email, otp, user_name="User"):
        """Send OTP email using Nodemailer"""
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
        
        return self._send_email_via_node(email_data, "otp")
    
    def send_welcome_email(self, to_email, user_name, role):
        """Send welcome email after successful registration"""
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
        
        return self._send_email_via_node(email_data, "welcome")

# Global instance
email_service = EmailService()
   
 
    def send_donation_receipt(self, receipt_data):
        """Send donation receipt email to donor"""
        email_data = {
            'to': receipt_data['donor_email'],
            'subject': f'Donation Receipt - {receipt_data["receipt_id"]} - DONAURA',
            'html': f"""
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; text-align: center;">
                    <h1 style="color: white; margin: 0;">DONAURA</h1>
                    <p style="color: white; margin: 5px 0;">Donation Receipt</p>
                </div>
                
                <div style="padding: 30px; background: #f9f9f9;">
                    <h2 style="color: #333;">Thank You for Your Donation! 🙏</h2>
                    <p>Dear {receipt_data['donor_name']},</p>
                    <p>Thank you for your generous donation to <strong>{receipt_data['campaign_title']}</strong>.</p>
                    
                    <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #667eea;">
                        <h3 style="color: #667eea; margin-top: 0;">Donation Details</h3>
                        <table style="width: 100%; border-collapse: collapse;">
                            <tr>
                                <td style="padding: 8px 0; color: #666;">Receipt Number:</td>
                                <td style="padding: 8px 0; font-weight: bold; text-align: right;">{receipt_data['receipt_id']}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px 0; color: #666;">Donation Amount:</td>
                                <td style="padding: 8px 0; font-weight: bold; text-align: right; color: #28a745; font-size: 18px;">₹{receipt_data['amount']:,.2f}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px 0; color: #666;">Campaign:</td>
                                <td style="padding: 8px 0; font-weight: bold; text-align: right;">{receipt_data['campaign_title']}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px 0; color: #666;">Category:</td>
                                <td style="padding: 8px 0; text-align: right;">{receipt_data['category']}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px 0; color: #666;">Organization:</td>
                                <td style="padding: 8px 0; text-align: right;">{receipt_data['organization']}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px 0; color: #666;">Date:</td>
                                <td style="padding: 8px 0; text-align: right;">{receipt_data['date'].strftime('%B %d, %Y at %I:%M %p')}</td>
                            </tr>
                            <tr>
                                <td style="padding: 8px 0; color: #666;">Status:</td>
                                <td style="padding: 8px 0; text-align: right;"><span style="background: #28a745; color: white; padding: 4px 12px; border-radius: 12px; font-size: 12px;">✓ Completed</span></td>
                            </tr>
                        </table>
                    </div>
                    
                    {f'<div style="background: #e8f5e8; padding: 15px; border-radius: 8px; margin: 20px 0;"><p style="margin: 0; color: #2d5a2d;"><strong>Your Message:</strong></p><p style="margin: 10px 0 0 0; color: #2d5a2d; font-style: italic;">"{receipt_data["message"]}"</p></div>' if receipt_data.get('message') else ''}
                    
                    <div style="background: #fff3cd; padding: 15px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #ffc107;">
                        <p style="margin: 0; color: #856404;"><strong>💡 Tax Benefit Information</strong></p>
                        <p style="margin: 10px 0 0 0; color: #856404; font-size: 14px;">
                            This receipt can be used for tax deduction purposes under Section 80G of the Income Tax Act. 
                            Please consult with your tax advisor for specific guidance.
                        </p>
                    </div>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <p style="color: #666; font-size: 14px;">Your contribution is making a real difference!</p>
                        <a href="http://localhost:5173/dashboard" style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; font-weight: bold; display: inline-block; margin-top: 10px;">
                            View Your Donations
                        </a>
                    </div>
                    
                    <hr style="margin: 30px 0; border: none; border-top: 1px solid #ddd;">
                    
                    <p style="color: #666; font-size: 12px; text-align: center;">
                        This is an automated receipt from DONAURA Platform.<br>
                        For any queries, please contact us through the platform.<br>
                        Receipt ID: {receipt_data['receipt_id']}
                    </p>
                </div>
            </div>
            """
        }
        
        return self._send_email_via_node(email_data, "receipt")
