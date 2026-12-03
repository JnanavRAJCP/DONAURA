from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings


def send_welcome_email(user_email, username):
    """
    Send welcome email to newly registered user
    """
    subject = 'Welcome to Donaura!'
    
    # Create HTML email content
    html_message = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{
                font-family: Arial, sans-serif;
                line-height: 1.6;
                color: #333;
                max-width: 600px;
                margin: 0 auto;
                padding: 20px;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
                border-radius: 10px 10px 0 0;
            }}
            .content {{
                background: #f9f9f9;
                padding: 30px;
                border-radius: 0 0 10px 10px;
            }}
            .welcome-text {{
                font-size: 18px;
                margin-bottom: 20px;
            }}
            .footer {{
                margin-top: 30px;
                padding-top: 20px;
                border-top: 2px solid #667eea;
                text-align: center;
                color: #666;
            }}
            .highlight {{
                color: #667eea;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>🎉 Welcome to Donaura! 🎉</h1>
        </div>
        <div class="content">
            <p class="welcome-text">Hello <span class="highlight">{username}</span>,</p>
            
            <p>Thank you for joining <strong>Donaura</strong> - where generosity meets community!</p>
            
            <p>We're thrilled to have you as part of our mission to make charitable giving easier, more transparent, and more impactful. Your account has been successfully created, and you're now ready to:</p>
            
            <ul>
                <li>🎯 Discover meaningful causes to support</li>
                <li>💝 Make secure donations with just a few clicks</li>
                <li>📊 Track your donation history and impact</li>
                <li>🤝 Connect with like-minded donors in our community</li>
                <li>🌟 Share your favorite causes with friends and family</li>
            </ul>
            
            <p>Every donation, no matter the size, creates ripples of positive change. Together, we can make a difference in the lives of those who need it most.</p>
            
            <p>Ready to start your giving journey? <a href="#" style="color: #667eea; text-decoration: none; font-weight: bold;">Explore Causes Now</a></p>
            
            <p>If you have any questions or need assistance, our support team is here to help. Just reply to this email or contact us anytime.</p>
            
            <p>Welcome aboard, and thank you for choosing to make the world a better place! 🌍✨</p>
            
            <div class="footer">
                <p><strong>The Donaura Team</strong></p>
                <p>Making giving simple, transparent, and meaningful</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Create plain text version
    plain_message = f"""
    Welcome to Donaura, {username}!
    
    Thank you for joining Donaura - where generosity meets community!
    
    We're thrilled to have you as part of our mission to make charitable giving easier, more transparent, and more impactful. Your account has been successfully created, and you're now ready to:
    
    • Discover meaningful causes to support
    • Make secure donations with just a few clicks
    • Track your donation history and impact
    • Connect with like-minded donors in our community
    • Share your favorite causes with friends and family
    
    Every donation, no matter the size, creates ripples of positive change. Together, we can make a difference in the lives of those who need it most.
    
    If you have any questions or need assistance, our support team is here to help. Just reply to this email or contact us anytime.
    
    Welcome aboard, and thank you for choosing to make the world a better place!
    
    The Donaura Team
    Making giving simple, transparent, and meaningful
    """
    
    try:
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user_email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending welcome email: {e}")
        return False