"""
Django-based email service for sending OTP and notifications
"""

import random
import string
from datetime import datetime, timedelta
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from api.models import EmailOTP

def generate_otp(length=6):
    """Generate a random OTP"""
    return ''.join(random.choices(string.digits, k=length))

def send_otp_email(email, purpose='registration'):
    """
    Send OTP email using Django's email backend
    """
    try:
        # Generate OTP
        otp = generate_otp()
        
        # Calculate expiry time (10 minutes from now)
        expires_at = timezone.now() + timedelta(minutes=10)
        
        # Save OTP to database
        EmailOTP.objects.filter(email=email, purpose=purpose, is_used=False).delete()  # Clear old OTPs
        otp_record = EmailOTP.objects.create(
            email=email,
            otp=otp,
            purpose=purpose,
            expires_at=expires_at
        )
        
        # Email content
        subject = 'DONAURA - Email Verification OTP'
        
        # HTML email content
        html_message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #f5f5f5; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
                <h1 style="color: white; margin: 0; font-size: 28px;">DONAURA</h1>
                <p style="color: white; margin: 10px 0; font-size: 16px;">Donation Management Platform</p>
            </div>
            
            <div style="background: white; padding: 40px; border-radius: 0 0 10px 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <h2 style="color: #333; margin-bottom: 20px;">Email Verification Required</h2>
                <p style="color: #666; font-size: 16px; line-height: 1.6;">
                    Thank you for registering with DONAURA! To complete your account setup, please verify your email address using the OTP below:
                </p>
                
                <div style="text-align: center; margin: 30px 0;">
                    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px 40px; border-radius: 10px; font-size: 32px; font-weight: bold; letter-spacing: 5px; display: inline-block; box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);">
                        {otp}
                    </div>
                </div>
                
                <div style="background: #f8f9ff; padding: 20px; border-radius: 8px; border-left: 4px solid #667eea; margin: 20px 0;">
                    <p style="margin: 0; color: #333;"><strong>⏰ This OTP is valid for 10 minutes only.</strong></p>
                    <p style="margin: 10px 0 0 0; color: #666; font-size: 14px;">Please enter this code in the verification form to activate your account.</p>
                </div>
                
                <p style="color: #666; font-size: 14px; line-height: 1.6;">
                    If you didn't create an account with DONAURA, please ignore this email. Your email address will not be used for any further communications.
                </p>
                
                <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                
                <div style="text-align: center;">
                    <p style="color: #999; font-size: 12px; margin: 0;">
                        This is an automated message from DONAURA Platform.<br>
                        Please do not reply to this email.
                    </p>
                </div>
            </div>
        </div>
        """
        
        # Plain text fallback
        plain_message = f"""
        DONAURA - Email Verification
        
        Thank you for registering with DONAURA!
        
        Your verification OTP is: {otp}
        
        This OTP is valid for 10 minutes.
        
        If you didn't create an account, please ignore this email.
        
        ---
        DONAURA Platform
        """
        
        # Send email
        result = send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
            html_message=html_message
        )
        
        if result == 1:
            return {
                'success': True,
                'message': 'OTP sent successfully',
                'otp': otp,  # For testing purposes - remove in production
                'expires_at': expires_at.isoformat()
            }
        else:
            return {
                'success': False,
                'message': 'Failed to send email'
            }
            
    except Exception as e:
        return {
            'success': False,
            'message': f'Email service error: {str(e)}'
        }

def verify_otp(email, otp, purpose='registration'):
    """
    Verify OTP for given email and purpose
    """
    try:
        # Find valid OTP
        otp_record = EmailOTP.objects.filter(
            email=email,
            otp=otp,
            purpose=purpose,
            is_used=False
        ).first()
        
        if not otp_record:
            return {
                'success': False,
                'message': 'Invalid OTP'
            }
        
        if not otp_record.is_valid():
            return {
                'success': False,
                'message': 'OTP has expired'
            }
        
        # Mark OTP as used
        otp_record.is_used = True
        otp_record.save()
        
        return {
            'success': True,
            'message': 'OTP verified successfully'
        }
        
    except Exception as e:
        return {
            'success': False,
            'message': f'Verification error: {str(e)}'
        }

def send_welcome_email(email, user_name, role='User'):
    """
    Send welcome email after successful registration
    """
    try:
        role_text = "Individual Donor" if role == "User" else "NGO/Beneficiary Organization"
        
        subject = 'Welcome to DONAURA - Registration Successful! 🎉'
        
        html_message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #f5f5f5; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
                <h1 style="color: white; margin: 0; font-size: 28px;">DONAURA</h1>
                <p style="color: white; margin: 10px 0; font-size: 16px;">Welcome to Our Community!</p>
            </div>
            
            <div style="background: white; padding: 40px; border-radius: 0 0 10px 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <h2 style="color: #333; margin-bottom: 20px;">Welcome, {user_name}! 🎉</h2>
                <p style="color: #666; font-size: 16px; line-height: 1.6;">
                    Your DONAURA account has been successfully created as a <strong>{role_text}</strong>.
                </p>
                
                <div style="background: #f8f9ff; padding: 25px; border-radius: 10px; margin: 25px 0; border: 1px solid #e0e7ff;">
                    <h3 style="color: #667eea; margin-top: 0;">🚀 What you can do now:</h3>
                    <ul style="color: #333; line-height: 1.8; padding-left: 20px;">
                        {"<li>Browse and support meaningful campaigns</li><li>Make secure donations with instant receipts</li><li>Track your donation history and impact</li><li>Join our community of changemakers</li>" if role == "User" else "<li>Create and manage donation campaigns</li><li>Upload verification documents</li><li>Track campaign progress and donations</li><li>Connect with donors and share updates</li>"}
                    </ul>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="http://localhost:5173/login" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px 30px; text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 16px; display: inline-block; box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);">
                        🚀 Login to Your Account
                    </a>
                </div>
                
                <p style="color: #666; font-size: 16px; line-height: 1.6;">
                    Thank you for joining our mission to make donations transparent, impactful, and accessible to everyone!
                </p>
                
                <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                
                <div style="text-align: center;">
                    <p style="color: #999; font-size: 12px; margin: 0;">
                        This is an automated message from DONAURA Platform.<br>
                        Please do not reply to this email.
                    </p>
                </div>
            </div>
        </div>
        """
        
        plain_message = f"""
        Welcome to DONAURA, {user_name}!
        
        Your account has been successfully created as a {role_text}.
        
        You can now:
        {"- Browse and support campaigns\n- Make secure donations\n- Track your donation history" if role == "User" else "- Create donation campaigns\n- Upload verification documents\n- Track campaign progress"}
        
        Login at: http://localhost:5173/login
        
        Thank you for joining DONAURA!
        
        ---
        DONAURA Platform
        """
        
        result = send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=False,
            html_message=html_message
        )
        
        if result == 1:
            return {
                'success': True,
                'message': 'Welcome email sent successfully'
            }
        else:
            return {
                'success': False,
                'message': 'Failed to send welcome email'
            }
            
    except Exception as e:
        return {
            'success': False,
            'message': f'Welcome email error: {str(e)}'
        }


def send_email(to_email, subject, body):
    """
    Generic function to send HTML email
    """
    try:
        # Plain text version (strip HTML tags for fallback)
        import re
        plain_text = re.sub('<[^<]+?>', '', body)
        
        result = send_mail(
            subject=subject,
            message=plain_text,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[to_email],
            fail_silently=False,
            html_message=body
        )
        
        if result == 1:
            return {
                'success': True,
                'message': 'Email sent successfully'
            }
        else:
            return {
                'success': False,
                'message': 'Failed to send email'
            }
            
    except Exception as e:
        print(f"Email sending error: {str(e)}")
        return {
            'success': False,
            'message': f'Email service error: {str(e)}'
        }


def send_donation_receipt_email(receipt_data):
    """
    Send donation receipt email using Django's email backend
    """
    try:
        subject = f'Donation Receipt - {receipt_data["receipt_id"]} - DONAURA'
        
        html_message = f"""
        <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #f5f5f5; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0;">
                <h1 style="color: white; margin: 0; font-size: 28px;">DONAURA</h1>
                <p style="color: white; margin: 10px 0; font-size: 16px;">Donation Receipt</p>
            </div>
            
            <div style="background: white; padding: 40px; border-radius: 0 0 10px 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <h2 style="color: #333; margin-bottom: 20px;">Thank You for Your Donation! 🙏</h2>
                <p style="color: #666; font-size: 16px; line-height: 1.6;">
                    Dear <strong>{receipt_data['donor_name']}</strong>,
                </p>
                <p style="color: #666; font-size: 16px; line-height: 1.6;">
                    Thank you for your generous donation to <strong>{receipt_data['campaign_title']}</strong>.
                </p>
                
                <div style="background: #f8f9ff; padding: 25px; border-radius: 10px; margin: 25px 0; border: 1px solid #e0e7ff;">
                    <h3 style="color: #667eea; margin-top: 0;">📋 Donation Details</h3>
                    <table style="width: 100%; border-collapse: collapse;">
                        <tr>
                            <td style="padding: 10px 0; color: #666; border-bottom: 1px solid #eee;">Receipt Number:</td>
                            <td style="padding: 10px 0; font-weight: bold; text-align: right; border-bottom: 1px solid #eee;">{receipt_data['receipt_id']}</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px 0; color: #666; border-bottom: 1px solid #eee;">Donation Amount:</td>
                            <td style="padding: 10px 0; font-weight: bold; text-align: right; color: #28a745; font-size: 20px; border-bottom: 1px solid #eee;">₹{receipt_data['amount']:,.2f}</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px 0; color: #666; border-bottom: 1px solid #eee;">Campaign:</td>
                            <td style="padding: 10px 0; font-weight: bold; text-align: right; border-bottom: 1px solid #eee;">{receipt_data['campaign_title']}</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px 0; color: #666; border-bottom: 1px solid #eee;">Category:</td>
                            <td style="padding: 10px 0; text-align: right; border-bottom: 1px solid #eee;">{receipt_data['category']}</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px 0; color: #666; border-bottom: 1px solid #eee;">Organization:</td>
                            <td style="padding: 10px 0; text-align: right; border-bottom: 1px solid #eee;">{receipt_data['organization']}</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px 0; color: #666; border-bottom: 1px solid #eee;">Date:</td>
                            <td style="padding: 10px 0; text-align: right; border-bottom: 1px solid #eee;">{receipt_data['date'].strftime('%B %d, %Y at %I:%M %p')}</td>
                        </tr>
                        <tr>
                            <td style="padding: 10px 0; color: #666;">Status:</td>
                            <td style="padding: 10px 0; text-align: right;"><span style="background: #28a745; color: white; padding: 6px 16px; border-radius: 16px; font-size: 13px; font-weight: bold;">✓ Completed</span></td>
                        </tr>
                    </table>
                </div>
                
                {f'<div style="background: #e8f5e8; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #28a745;"><p style="margin: 0; color: #2d5a2d; font-weight: bold;">💬 Your Message:</p><p style="margin: 10px 0 0 0; color: #2d5a2d; font-style: italic;">"{receipt_data["message"]}"</p></div>' if receipt_data.get('message') else ''}
                
                <div style="background: #fff3cd; padding: 20px; border-radius: 8px; margin: 25px 0; border-left: 4px solid #ffc107;">
                    <p style="margin: 0; color: #856404; font-weight: bold;">💡 Tax Benefit Information</p>
                    <p style="margin: 10px 0 0 0; color: #856404; font-size: 14px; line-height: 1.6;">
                        This receipt can be used for tax deduction purposes under Section 80G of the Income Tax Act. 
                        Please consult with your tax advisor for specific guidance.
                    </p>
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <p style="color: #666; font-size: 16px; margin-bottom: 15px;">Your contribution is making a real difference!</p>
                    <a href="http://localhost:5173/dashboard" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 15px 30px; text-decoration: none; border-radius: 8px; font-weight: bold; display: inline-block; box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);">
                        View Your Donations
                    </a>
                </div>
                
                <hr style="margin: 30px 0; border: none; border-top: 1px solid #eee;">
                
                <div style="text-align: center;">
                    <p style="color: #999; font-size: 12px; margin: 0;">
                        This is an automated receipt from DONAURA Platform.<br>
                        For any queries, please contact us through the platform.<br>
                        Receipt ID: {receipt_data['receipt_id']}
                    </p>
                </div>
            </div>
        </div>
        """
        
        plain_message = f"""
        DONAURA - Donation Receipt
        
        Thank You for Your Donation!
        
        Dear {receipt_data['donor_name']},
        
        Thank you for your generous donation to {receipt_data['campaign_title']}.
        
        Donation Details:
        - Receipt Number: {receipt_data['receipt_id']}
        - Amount: ₹{receipt_data['amount']:,.2f}
        - Campaign: {receipt_data['campaign_title']}
        - Category: {receipt_data['category']}
        - Organization: {receipt_data['organization']}
        - Date: {receipt_data['date'].strftime('%B %d, %Y at %I:%M %p')}
        - Status: Completed
        
        {f'Your Message: "{receipt_data["message"]}"' if receipt_data.get('message') else ''}
        
        Tax Benefit Information:
        This receipt can be used for tax deduction purposes under Section 80G of the Income Tax Act.
        
        Your contribution is making a real difference!
        
        ---
        DONAURA Platform
        Receipt ID: {receipt_data['receipt_id']}
        """
        
        result = send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[receipt_data['donor_email']],
            fail_silently=False,
            html_message=html_message
        )
        
        if result == 1:
            return {
                'success': True,
                'message': 'Donation receipt sent successfully'
            }
        else:
            return {
                'success': False,
                'message': 'Failed to send donation receipt'
            }
            
    except Exception as e:
        print(f"Donation receipt email error: {str(e)}")
        return {
            'success': False,
            'message': f'Donation receipt email error: {str(e)}'
        }
