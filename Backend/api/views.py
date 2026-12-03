from django.http import JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Sum, Count, Q
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from decimal import Decimal
import json
import hashlib

from .models import (
    UserProfile, Campaign, Donation, Receipt, 
    SocialPost, PostLike, Comment, CommentLike, FAQ
)
from .serializers import (
    UserSerializer, UserRegistrationSerializer, UserLoginSerializer,
    CampaignSerializer, DonationSerializer, ReceiptSerializer,
    SocialPostSerializer, CommentSerializer, FAQSerializer
)

@api_view(['GET'])
def test_api(request):
    return JsonResponse({'message': 'API is working!'})

@api_view(['GET'])
def auth_status(request):
    """Check if user is authenticated"""
    if request.user.is_authenticated:
        user = request.user
        try:
            profile = user.profile
            role = profile.role
            status = profile.status
        except UserProfile.DoesNotExist:
            role = 'User'
            status = 'active'
        
        return JsonResponse({
            'authenticated': True,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'role': role,
                'profile': {
                    'role': role,
                    'status': status
                }
            }
        })
    
    # Check for auth token in cookies
    auth_token = request.COOKIES.get('auth_token')
    if auth_token:
        # Simple token verification
        for user in User.objects.all():
            expected_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
            if expected_token == auth_token:
                try:
                    profile = user.profile
                    role = profile.role
                    status = profile.status
                except UserProfile.DoesNotExist:
                    role = 'User'
                    status = 'active'
                
                return JsonResponse({
                    'authenticated': True,
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'first_name': user.first_name,
                        'role': role,
                        'profile': {
                            'role': role,
                            'status': status
                        }
                    }
                })
    
    return JsonResponse({'authenticated': False})

@api_view(['POST'])
@csrf_exempt
def upload_ngo_documents(request):
    """Upload NGO verification documents"""
    try:
        if request.method != 'POST':
            return JsonResponse({'success': False, 'message': 'Method not allowed'}, status=405)
        
        email = request.POST.get('email')
        if not email:
            return JsonResponse({'success': False, 'message': 'Email is required'}, status=400)
        
        # Get uploaded files
        uploaded_files = []
        for key, file in request.FILES.items():
            if file:
                # Validate file type (PDF, JPG, PNG, TXT for testing)
                allowed_types = ['application/pdf', 'image/jpeg', 'image/png', 'image/jpg', 'text/plain']
                if file.content_type not in allowed_types:
                    return JsonResponse({
                        'success': False, 
                        'message': f'Invalid file type for {file.name}. Only PDF, JPG, PNG, and TXT files are allowed.'
                    }, status=400)
                
                # Validate file size (max 5MB)
                if file.size > 5 * 1024 * 1024:
                    return JsonResponse({
                        'success': False, 
                        'message': f'File {file.name} is too large. Maximum size is 5MB.'
                    }, status=400)
                
                uploaded_files.append({
                    'key': key,
                    'file': file,
                    'name': file.name,
                    'size': file.size
                })
        
        if not uploaded_files:
            return JsonResponse({'success': False, 'message': 'No files uploaded'}, status=400)
        
        # Store files temporarily (we'll associate them with user after registration)
        import os
        from django.conf import settings
        
        temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp_documents', email.replace('@', '_at_'))
        os.makedirs(temp_dir, exist_ok=True)
        
        saved_files = []
        for file_info in uploaded_files:
            file_path = os.path.join(temp_dir, file_info['name'])
            with open(file_path, 'wb+') as destination:
                for chunk in file_info['file'].chunks():
                    destination.write(chunk)
            
            saved_files.append({
                'name': file_info['name'],
                'path': file_path,
                'size': file_info['size'],
                'type': file_info['key']
            })
        
        return JsonResponse({
            'success': True,
            'message': f'Successfully uploaded {len(saved_files)} documents',
            'files': saved_files
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Upload failed: {str(e)}'
        }, status=500)

@api_view(['POST'])
@csrf_exempt
def register_user(request):
    """Register a new user with OTP verification"""
    try:
        data = json.loads(request.body)
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        first_name = data.get('first_name', '')
        role = data.get('role', 'User')
        otp = data.get('otp')  # OTP for verification
        
        # Validate required fields
        if not username or not email or not password:
            return JsonResponse({
                'success': False, 
                'message': 'Username, email, and password are required'
            }, status=400)
        
        # Validate name (no numbers)
        if first_name and any(char.isdigit() for char in first_name):
            return JsonResponse({
                'success': False,
                'message': 'Name cannot contain numbers'
            }, status=400)
        
        # Validate password strength
        import re
        if len(password) < 8:
            return JsonResponse({
                'success': False,
                'message': 'Password must be at least 8 characters long'
            }, status=400)
        
        if not re.search(r'[A-Z]', password):
            return JsonResponse({
                'success': False,
                'message': 'Password must contain at least one uppercase letter'
            }, status=400)
        
        if not re.search(r'[a-z]', password):
            return JsonResponse({
                'success': False,
                'message': 'Password must contain at least one lowercase letter'
            }, status=400)
        
        if not re.search(r'[0-9]', password):
            return JsonResponse({
                'success': False,
                'message': 'Password must contain at least one number'
            }, status=400)
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return JsonResponse({
                'success': False,
                'message': 'Password must contain at least one special character (!@#$%^&*)'
            }, status=400)
        
        # Validate email format
        email_regex = r'^[^\s@]+@[^\s@]+\.[^\s@]+$'
        if not re.match(email_regex, email):
            return JsonResponse({
                'success': False,
                'message': 'Please enter a valid email address'
            }, status=400)
        
        # Check if user already exists
        if User.objects.filter(username=username).exists():
            return JsonResponse({
                'success': False, 
                'message': 'Username already exists'
            }, status=400)
            
        if User.objects.filter(email=email).exists():
            return JsonResponse({
                'success': False, 
                'message': 'Email already exists'
            }, status=400)
        
        # If OTP is provided, verify it
        if otp:
            from .models import EmailOTP
            try:
                otp_record = EmailOTP.objects.filter(
                    email=email,
                    otp=otp,
                    purpose='registration',
                    is_used=False
                ).latest('created_at')
                
                if not otp_record.is_valid():
                    return JsonResponse({
                        'success': False,
                        'message': 'OTP has expired. Please request a new one.'
                    }, status=400)
                
                # Mark OTP as used
                otp_record.is_used = True
                otp_record.save()
                
            except EmailOTP.DoesNotExist:
                return JsonResponse({
                    'success': False,
                    'message': 'Invalid OTP. Please check and try again.'
                }, status=400)
        else:
            # No OTP provided - send OTP to email (REQUIRED)
            try:
                from utils.django_email_service import send_otp_email
                
                # Send OTP email - this will create OTP record and send email
                result = send_otp_email(email, purpose='registration')
                
                if result and result.get('success'):
                    return JsonResponse({
                        'success': True,
                        'otp_sent': True,
                        'message': f'✉️ Verification code has been sent to {email}. Please check your email (including spam folder) and enter the 6-digit code to complete registration.'
                    })
                else:
                    return JsonResponse({
                        'success': False,
                        'message': 'Failed to send verification email. Please check your email address and try again.'
                    }, status=500)
                    
            except Exception as e:
                print(f"Email sending error: {e}")
                return JsonResponse({
                    'success': False,
                    'message': f'Email service error: Unable to send verification code. Please contact support or try again later.'
                }, status=500)
        
        # Create user (only if OTP is verified)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name
        )
        
        # Create user profile
        profile_status = 'active'
        if role == 'NGO':
            profile_status = 'pending'  # NGOs need verification
        
        profile = UserProfile.objects.create(
            user=user,
            role=role,
            status=profile_status
        )
        
        # Handle NGO-specific fields and documents
        if role == 'NGO':
            # Get NGO-specific data
            organization_name = data.get('organization_name', '')
            registration_number = data.get('registration_number', '')
            website_url = data.get('website_url', '')
            phone_number = data.get('phone_number', '')
            
            # Update profile with NGO details
            if organization_name:
                profile.organization_name = organization_name
            if registration_number:
                profile.registration_number = registration_number
            if website_url:
                profile.website_url = website_url
            if phone_number:
                profile.phone_number = phone_number
            
            profile.save()
            
            # Move uploaded documents from temp to permanent location
            import os
            from django.conf import settings
            from .models import VerificationDocument
            
            temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp_documents', email.replace('@', '_at_'))
            if os.path.exists(temp_dir):
                document_count = 0
                for filename in os.listdir(temp_dir):
                    temp_path = os.path.join(temp_dir, filename)
                    if os.path.isfile(temp_path):
                        # Create permanent document record
                        doc = VerificationDocument.objects.create(
                            profile=profile,
                            document_name=filename,
                            file_size=os.path.getsize(temp_path)
                        )
                        
                        # Move file to permanent location
                        permanent_dir = os.path.join(settings.MEDIA_ROOT, 'verification_documents')
                        os.makedirs(permanent_dir, exist_ok=True)
                        permanent_path = os.path.join(permanent_dir, f"{doc.id}_{filename}")
                        
                        import shutil
                        shutil.move(temp_path, permanent_path)
                        
                        # Update document with permanent path
                        doc.document_file.name = f"verification_documents/{doc.id}_{filename}"
                        doc.save()
                        
                        document_count += 1
                
                # Update profile document count
                profile.document_count = document_count
                profile.save()
                
                # Clean up temp directory
                import shutil
                shutil.rmtree(temp_dir, ignore_errors=True)
        
        # Send welcome email
        from utils.django_email_service import send_welcome_email
        send_welcome_email(email, first_name or username, role)
        
        # Auto-login the user
        login(request, user)
        
        # Generate auth token
        auth_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
        
        response = JsonResponse({
            'success': True,
            'message': 'Registration successful! Welcome to DONAURA.',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'role': role
            }
        })
        
        # Set auth token cookie
        response.set_cookie('auth_token', auth_token, max_age=86400*7)  # 7 days
        
        return response
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False, 
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False, 
            'message': f'Registration failed: {str(e)}'
        }, status=500)

@api_view(['POST'])
@csrf_exempt
def login_user(request):
    """Login user"""
    try:
        data = json.loads(request.body)
        username_or_email = data.get('username') or data.get('email')
        password = data.get('password')
        
        if not username_or_email or not password:
            return JsonResponse({
                'success': False,
                'message': 'Username/email and password are required'
            }, status=400)
        
        # Try to find user by username or email
        user = None
        if '@' in username_or_email:
            # It's an email
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass
        else:
            # It's a username
            user = authenticate(request, username=username_or_email, password=password)
        
        if user is not None:
            login(request, user)
            
            # Get user role
            try:
                profile = user.profile
                role = profile.role
                status = profile.status
            except UserProfile.DoesNotExist:
                # Create profile if it doesn't exist
                profile = UserProfile.objects.create(
                    user=user,
                    role='User',
                    status='active'
                )
                role = 'User'
                status = 'active'
            
            # Generate auth token
            auth_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
            
            response = JsonResponse({
                'success': True,
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'role': role,
                    'profile': {
                        'role': role,
                        'status': status
                    }
                }
            })
            
            # Set auth token cookie
            response.set_cookie('auth_token', auth_token, max_age=86400*7)  # 7 days
            
            return response
        else:
            return JsonResponse({
                'success': False,
                'message': 'Invalid credentials'
            }, status=401)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Login failed: {str(e)}'
        }, status=500)

@api_view(['POST'])
@csrf_exempt
def logout_user(request):
    """Logout user"""
    logout(request)
    response = JsonResponse({
        'success': True,
        'message': 'Logout successful'
    })
    response.delete_cookie('auth_token')
    return response

# Campaign Views
@api_view(['GET'])
def get_campaigns(request):
    """Get all campaigns"""
    campaigns = Campaign.objects.all().order_by('-created_at')
    serializer = CampaignSerializer(campaigns, many=True)
    return Response({
        'success': True,
        'campaigns': serializer.data,
        'count': len(serializer.data)
    })

@api_view(['GET'])
def get_campaign(request, campaign_id):
    """Get single campaign"""
    try:
        campaign = Campaign.objects.get(id=campaign_id)
        serializer = CampaignSerializer(campaign)
        return Response({
            'success': True,
            'campaign': serializer.data
        })
    except Campaign.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Campaign not found'
        }, status=404)

@api_view(['POST'])
@csrf_exempt
def create_campaign(request):
    """Create a new campaign - Only for verified NGOs and Admins"""
    # Try to get authenticated user (session or token)
    authenticated_user = None
    
    # First check session authentication
    if request.user.is_authenticated:
        authenticated_user = request.user
    else:
        # Try token authentication
        auth_token = request.COOKIES.get('auth_token') or request.META.get('HTTP_X_AUTH_TOKEN')
        if auth_token:
            # Find user by token
            for user in User.objects.all():
                expected_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
                if expected_token == auth_token:
                    authenticated_user = user
                    break
    
    if not authenticated_user:
        return JsonResponse({
            'success': False,
            'error': 'Authentication required'
        }, status=401)
    
    # Check if user has permission to create campaigns
    try:
        profile = authenticated_user.profile
        
        # Only verified NGOs and Admins can create campaigns
        if profile.role == 'NGO':
            if profile.status != 'active':
                return JsonResponse({
                    'success': False,
                    'error': 'Your NGO account must be verified before creating campaigns. Please wait for admin approval.'
                }, status=403)
        elif profile.role != 'Admin':
            return JsonResponse({
                'success': False,
                'error': 'Only verified NGOs and Admins can create campaigns'
            }, status=403)
        
        print(f"✅ {profile.role} {authenticated_user.username} creating campaign")
        
    except UserProfile.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'User profile not found'
        }, status=403)
    
    try:
        data = json.loads(request.body)
        
        campaign = Campaign.objects.create(
            title=data.get('title'),
            description=data.get('description'),
            goal_amount=Decimal(str(data.get('goal_amount', 0))),
            category=data.get('category', 'other'),
            creator=authenticated_user,
            status='active'
        )
        
        print(f"📋 Campaign created: {campaign.title} (Goal: ₹{campaign.goal_amount})")
        
        serializer = CampaignSerializer(campaign)
        return JsonResponse({
            'success': True,
            'campaign': serializer.data,
            'message': 'Campaign created successfully'
        })
        
    except Exception as e:
        print(f"❌ Campaign creation failed: {str(e)}")
        return JsonResponse({
            'success': False,
            'message': f'Failed to create campaign: {str(e)}'
        }, status=500)

# Donation Views
@api_view(['POST'])
@csrf_exempt
def create_donation(request):
    """Create a new donation"""
    try:
        data = json.loads(request.body)
        
        campaign_id = data.get('campaign_id')
        amount = Decimal(str(data.get('amount')))
        donor_name = data.get('donor_name', 'Anonymous')
        donor_email = data.get('donor_email', '')
        
        campaign = Campaign.objects.get(id=campaign_id)
        
        donation = Donation.objects.create(
            campaign=campaign,
            amount=amount,
            donor_name=donor_name,
            donor_email=donor_email,
            payment_status='completed'
        )
        
        # Update campaign raised amount
        campaign.raised_amount = campaign.donations.filter(payment_status='completed').aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0')
        campaign.save()
        
        return JsonResponse({
            'success': True,
            'donation_id': donation.id,
            'message': 'Donation successful'
        })
        
    except Campaign.DoesNotExist:
        return JsonResponse({
            'success': False,
            'message': 'Campaign not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Donation failed: {str(e)}'
        }, status=500)

@api_view(['GET'])
def get_donations(request, campaign_id=None):
    """Get donations for a campaign"""
    if campaign_id:
        # Get donations for specific campaign
        donations = Donation.objects.filter(
            campaign_id=campaign_id,
            payment_status='completed'
        ).order_by('-created_at')
    else:
        # Get all donations or filter by query parameter
        campaign_id_param = request.GET.get('campaign_id')
        if campaign_id_param:
            donations = Donation.objects.filter(
                campaign_id=campaign_id_param,
                payment_status='completed'
            ).order_by('-created_at')
        else:
            donations = Donation.objects.filter(payment_status='completed').order_by('-created_at')
    
    serializer = DonationSerializer(donations, many=True)
    return Response({
        'success': True,
        'donations': serializer.data,
        'count': len(serializer.data)
    })

# Dashboard Views
@api_view(['GET'])
def dashboard_stats(request):
    """Get dashboard statistics"""
    # Try to get authenticated user (session or token)
    authenticated_user = None
    
    # First check session authentication
    if request.user.is_authenticated:
        authenticated_user = request.user
    else:
        # Try token authentication
        auth_token = request.COOKIES.get('auth_token') or request.META.get('HTTP_X_AUTH_TOKEN')
        if auth_token:
            # Find user by token
            for user in User.objects.all():
                expected_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
                if expected_token == auth_token:
                    authenticated_user = user
                    break
    
    if not authenticated_user:
        return JsonResponse({'success': False, 'error': 'Authentication required'}, status=401)
    
    try:
        profile = authenticated_user.profile
        role = profile.role
    except UserProfile.DoesNotExist:
        role = 'User'
    
    if role == 'Admin':
        # Admin dashboard stats - platform-wide statistics
        total_campaigns = Campaign.objects.count()
        active_campaigns = Campaign.objects.filter(status='active').count()
        
        # Calculate total raised from actual completed donations (more accurate)
        total_raised_from_donations = Donation.objects.filter(
            payment_status='completed'
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        
        # Also get from campaigns for comparison
        total_raised_from_campaigns = Campaign.objects.aggregate(
            total=Sum('raised_amount')
        )['total'] or Decimal('0')
        
        # Use donations as the source of truth
        total_raised = total_raised_from_donations
        
        total_donations = Donation.objects.filter(payment_status='completed').count()
        total_receipts = Receipt.objects.count()
        
        # Count unique donors (more useful than total users)
        total_donors = Donation.objects.filter(
            payment_status='completed'
        ).values('donor_email').distinct().count()
        
        # Pending NGOs
        pending_ngos = UserProfile.objects.filter(role='NGO', status='pending').count()
        
        print(f"📊 Admin Dashboard Stats:")
        print(f"   Total from donations: ₹{total_raised_from_donations}")
        print(f"   Total from campaigns: ₹{total_raised_from_campaigns}")
        print(f"   Using: ₹{total_raised}")
        
        return JsonResponse({
            'success': True,
            'role': role,
            'stats': {
                'total_raised': float(total_raised),
                'active_campaigns': active_campaigns,
                'total_campaigns': total_campaigns,
                'total_donors': total_donors,
                'total_donations': total_donations,
                'total_receipts': total_receipts,
                'receipts_generated': total_receipts,
                'pending_ngos': pending_ngos
            }
        })
    elif role == 'NGO':
        # NGO dashboard stats
        user_campaigns = Campaign.objects.filter(creator=authenticated_user)
        total_campaigns = user_campaigns.count()
        total_raised = user_campaigns.aggregate(
            total=Sum('raised_amount')
        )['total'] or Decimal('0')
        
        recent_donations = Donation.objects.filter(
            campaign__creator=authenticated_user,
            payment_status='completed'
        ).order_by('-created_at')[:5]
        
        return JsonResponse({
            'success': True,
            'role': role,
            'stats': {
                'total_campaigns': total_campaigns,
                'total_raised': float(total_raised),
                'recent_donations': [
                    {
                        'id': d.id,
                        'amount': float(d.amount),
                        'donor_name': d.donor_name,
                        'campaign_title': d.campaign.title,
                        'created_at': d.created_at.isoformat()
                    } for d in recent_donations
                ]
            }
        })
    else:
        # Regular user dashboard
        user_donations = Donation.objects.filter(
            donor=authenticated_user,
            payment_status='completed'
        )
        total_donated = user_donations.aggregate(
            total=Sum('amount')
        )['total'] or Decimal('0')
        
        return JsonResponse({
            'success': True,
            'role': role,
            'stats': {
                'total_donated': float(total_donated),
                'donations_count': user_donations.count(),
                'message': 'Welcome to DONAURA!'
            }
        })

# Social Feed Views
@api_view(['GET'])
def get_social_posts(request):
    """Get social feed posts"""
    posts = SocialPost.objects.all().order_by('-created_at')[:20]
    serializer = SocialPostSerializer(posts, many=True)
    return Response(serializer.data)

@api_view(['POST'])
@csrf_exempt
def create_social_post(request):
    """Create a new social post"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Authentication required'}, status=401)
    
    try:
        data = json.loads(request.body)
        
        post = SocialPost.objects.create(
            user=request.user,
            content=data.get('content', ''),
            post_type=data.get('post_type', 'text')
        )
        
        serializer = SocialPostSerializer(post)
        return JsonResponse({
            'success': True,
            'post': serializer.data
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': f'Failed to create post: {str(e)}'
        }, status=500)

# FAQ Views
@api_view(['GET'])
def get_faqs(request):
    """Get all FAQs"""
    faqs = FAQ.objects.filter(is_active=True).order_by('order', 'id')
    serializer = FAQSerializer(faqs, many=True)
    return Response(serializer.data)

# Home page stats
@api_view(['GET'])
def home_stats(request):
    """Get statistics for home page"""
    total_campaigns = Campaign.objects.count()
    total_raised = Donation.objects.filter(payment_status='completed').aggregate(
        total=Sum('amount')
    )['total'] or Decimal('0')
    total_donors = Donation.objects.filter(payment_status='completed').values('donor_email').distinct().count()
    
    recent_campaigns = Campaign.objects.filter(status='active').order_by('-created_at')[:6]
    
    return JsonResponse({
        'success': True,
        'stats': {
            'total_campaigns': total_campaigns,
            'active_campaigns': total_campaigns,  # For now, assume all are active
            'total_users': total_donors,
            'total_raised': float(total_raised),
            'total_donors': total_donors
        },
        'recent_campaigns': [
            {
                'id': str(c.id),
                'title': c.title,
                'description': c.description[:100] + '...' if len(c.description) > 100 else c.description,
                'goal_amount': float(c.goal_amount),
                'raised_amount': float(c.raised_amount),
                'category': c.category,
                'created_at': c.created_at.isoformat()
            } for c in recent_campaigns
        ]
    })
# Admin endpoints (simplified placeholders)
@api_view(['GET'])
def get_pending_ngos(request):
    """Get pending NGO verifications"""
    try:
        # Get all user profiles with NGO role and pending status
        pending_profiles = UserProfile.objects.filter(
            role='NGO',
            status='pending'
        ).select_related('user').order_by('-created_at')
        
        pending_ngos_data = []
        for profile in pending_profiles:
            # Get actual document count from related documents
            from .models import VerificationDocument
            documents = VerificationDocument.objects.filter(profile=profile)
            document_list = [
                {
                    'id': doc.id,
                    'name': doc.document_name,
                    'size': doc.file_size,
                    'uploaded_at': doc.uploaded_at.isoformat()
                } for doc in documents
            ]
            
            pending_ngos_data.append({
                'id': profile.user.id,
                'user': {
                    'id': profile.user.id,
                    'username': profile.user.username,
                    'email': profile.user.email,
                    'first_name': profile.user.first_name,
                    'last_name': profile.user.last_name
                },
                'organization_name': profile.organization_name or 'Not provided',
                'registration_number': profile.registration_number or 'Not provided',
                'phone_number': profile.phone_number or '',
                'website_url': profile.website_url or '',
                'verification_documents': document_list,
                'document_count': len(document_list),
                'status': profile.status,
                'created_at': profile.created_at.isoformat()
            })
        
        return JsonResponse({
            'success': True,
            'pending_ngos': pending_ngos_data,
            'count': len(pending_ngos_data),
            'message': f'Found {len(pending_ngos_data)} pending NGO(s)' if pending_ngos_data else 'No pending NGO verifications'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e),
            'pending_ngos': []
        }, status=500)

@api_view(['GET'])
def get_verification_stats(request):
    """Get verification statistics"""
    try:
        from django.utils import timezone
        from datetime import timedelta
        
        # Get counts
        total_ngos = UserProfile.objects.filter(role='NGO').count()
        pending_count = UserProfile.objects.filter(role='NGO', status='pending').count()
        verified_count = UserProfile.objects.filter(role='NGO', status='active').count()
        rejected_count = UserProfile.objects.filter(role='NGO', status='rejected').count()
        
        # Get approved today count
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        approved_today = UserProfile.objects.filter(
            role='NGO',
            status='active',
            updated_at__gte=today_start
        ).count()
        
        return JsonResponse({
            'success': True,
            'stats': {
                'total_ngos': total_ngos,
                'pending': pending_count,
                'approved_today': approved_today,
                'verified_ngos': verified_count,
                'rejected_ngos': rejected_count,
                'avg_processing_time': '2.3 days',
                'success_rate': f'{int((verified_count / max(1, total_ngos)) * 100)}%'
            }
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e),
            'stats': {
                'total_ngos': 0,
                'pending': 0,
                'approved_today': 0,
                'verified_ngos': 0,
                'rejected_ngos': 0,
                'avg_processing_time': 'N/A',
                'success_rate': '0%'
            }
        }, status=500)

@api_view(['GET'])
def get_donation_stats(request):
    """Get donation statistics (placeholder)"""
    return JsonResponse({
        'success': True,
        'stats': {
            'total_donations': 0,
            'total_amount': 0,
            'recent_donations': []
        }
    })


# Password Reset endpoints
@api_view(['POST'])
@csrf_exempt
def forgot_password(request):
    """Reset password with email and new password"""
    try:
        data = json.loads(request.body)
        email = data.get('email')
        new_password = data.get('new_password')
        confirm_password = data.get('confirm_password')
        
        if not email or not new_password or not confirm_password:
            return JsonResponse({
                'success': False,
                'error': 'Email, new password, and confirm password are required'
            }, status=400)
        
        if new_password != confirm_password:
            return JsonResponse({
                'success': False,
                'error': 'Passwords do not match'
            }, status=400)
        
        if len(new_password) < 8:
            return JsonResponse({
                'success': False,
                'error': 'Password must be at least 8 characters long'
            }, status=400)
        
        # Find user by email
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'No user found with this email address'
            }, status=404)
        
        # Update password
        user.set_password(new_password)
        user.save()
        
        # Send confirmation email
        try:
            from utils.django_email_service import send_email
            
            email_body = f"""
            <html>
            <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
                <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                    <h2 style="color: #4F46E5;">Password Changed Successfully</h2>
                    <p>Hello {user.first_name or user.username},</p>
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
            
            email_result = send_email(
                to_email=email,
                subject='Password Changed Successfully - Donaura',
                body=email_body
            )
            print(f"Email sending result: {email_result}")
        except Exception as e:
            print(f"Failed to send confirmation email: {str(e)}")
            import traceback
            traceback.print_exc()
        
        return JsonResponse({
            'success': True,
            'message': 'Password has been reset successfully. A confirmation email has been sent.'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@api_view(['POST'])
@csrf_exempt
def reset_password(request):
    """Alias for forgot_password for backward compatibility"""
    return forgot_password(request)

# OTP functions (placeholders for future implementation)
@api_view(['POST'])
@csrf_exempt
def send_otp(request):
    return JsonResponse({'success': False, 'error': 'Not implemented'}, status=501)

@api_view(['POST'])
@csrf_exempt
def verify_otp(request):
    return JsonResponse({'success': False, 'error': 'Not implemented'}, status=501)

@api_view(['POST'])
@csrf_exempt
def login_with_otp(request):
    return JsonResponse({'success': False, 'error': 'Not implemented'}, status=501)


@api_view(['POST'])
@csrf_exempt
def verify_ngo_simple(request, user_id):
    """Verify or reject an NGO"""
    try:
        # Try to get authenticated user (session or token)
        authenticated_user = None
        
        # First check session authentication
        if request.user.is_authenticated:
            authenticated_user = request.user
            print(f"✅ Session auth: {authenticated_user.username}")
        else:
            # Try token authentication
            auth_token = request.COOKIES.get('auth_token') or request.META.get('HTTP_X_AUTH_TOKEN')
            if auth_token:
                print(f"🔑 Trying token auth: {auth_token[:10]}...")
                # Find user by token
                for user in User.objects.all():
                    expected_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
                    if expected_token == auth_token:
                        authenticated_user = user
                        print(f"✅ Token auth: {authenticated_user.username}")
                        break
        
        if not authenticated_user:
            print(f"❌ No authentication found")
            return JsonResponse({
                'success': False,
                'error': 'Authentication required'
            }, status=401)
        
        # Check if user has profile
        if not hasattr(authenticated_user, 'profile'):
            print(f"❌ User {authenticated_user.username} has no profile")
            return JsonResponse({
                'success': False,
                'error': 'User profile not found'
            }, status=403)
        
        # Check if user is admin
        if authenticated_user.profile.role != 'Admin':
            print(f"❌ User {authenticated_user.username} is not admin (role: {authenticated_user.profile.role})")
            return JsonResponse({
                'success': False,
                'error': 'Admin access required'
            }, status=403)
        
        print(f"✅ Admin {authenticated_user.username} is verifying NGO {user_id}")
        
        data = json.loads(request.body)
        action = data.get('action')  # 'approve' or 'reject'
        notes = data.get('notes', '')
        
        print(f"📝 Action: {action}, Notes: {notes}")
        
        if action not in ['approve', 'reject']:
            print(f"❌ Invalid action: {action}")
            return JsonResponse({
                'success': False,
                'error': 'Invalid action. Must be "approve" or "reject"'
            }, status=400)
        
        # Get the user and their profile
        try:
            user = User.objects.get(id=user_id)
            profile = user.profile
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'User not found'
            }, status=404)
        except UserProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'User profile not found'
            }, status=404)
        
        # Update status
        if action == 'approve':
            profile.status = 'active'
            message = f'NGO "{profile.organization_name}" has been approved'
            print(f"✅ Approving NGO: {profile.organization_name}")
        else:
            profile.status = 'rejected'
            message = f'NGO "{profile.organization_name}" has been rejected'
            print(f"❌ Rejecting NGO: {profile.organization_name}")
        
        profile.verification_notes = notes
        profile.save()
        
        print(f"💾 Saved: Status={profile.status}, Notes={notes}")
        
        # TODO: Send email notification to NGO about verification status
        
        return JsonResponse({
            'success': True,
            'message': message,
            'ngo': {
                'id': user.id,
                'organization_name': profile.organization_name,
                'status': profile.status
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@api_view(['GET'])
@csrf_exempt
def view_document(request, user_id, document_name):
    """View a specific document for an NGO"""
    try:
        # Try to get authenticated user (session or token)
        authenticated_user = None
        
        # First check session authentication
        if request.user.is_authenticated:
            authenticated_user = request.user
        else:
            # Try token authentication
            auth_token = request.COOKIES.get('auth_token') or request.META.get('HTTP_X_AUTH_TOKEN')
            if auth_token:
                # Find user by token
                for user in User.objects.all():
                    expected_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
                    if expected_token == auth_token:
                        authenticated_user = user
                        break
        
        if not authenticated_user:
            return JsonResponse({
                'success': False,
                'error': 'Authentication required'
            }, status=401)
        
        # Check if user is admin
        if not hasattr(authenticated_user, 'profile') or authenticated_user.profile.role != 'Admin':
            return JsonResponse({
                'success': False,
                'error': 'Admin access required'
            }, status=403)
        
        # Get the NGO user and their profile
        try:
            ngo_user = User.objects.get(id=user_id)
            ngo_profile = ngo_user.profile
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'User not found'
            }, status=404)
        except UserProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'User profile not found'
            }, status=404)
        
        # Find the document
        from .models import VerificationDocument
        try:
            document = VerificationDocument.objects.get(
                profile=ngo_profile,
                document_name=document_name
            )
            
            # For now, return document metadata
            # In production, you would serve the actual file
            import os
            from django.conf import settings
            
            file_path = os.path.join(settings.MEDIA_ROOT, document.document_file.name)
            has_actual_file = os.path.exists(file_path)
            
            return JsonResponse({
                'success': True,
                'document': {
                    'id': document.id,
                    'name': document.document_name,
                    'type': document.document_type,
                    'size': document.file_size,
                    'uploaded_at': document.uploaded_at.isoformat(),
                    'has_actual_file': has_actual_file,
                    'file_url': f'/media/{document.document_file.name}' if has_actual_file else None,
                    'preview_text': f'Document: {document.document_name}\nSize: {document.file_size} bytes\nUploaded: {document.uploaded_at.strftime("%Y-%m-%d %H:%M:%S")}'
                }
            })
            
        except VerificationDocument.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': f'Document "{document_name}" not found'
            }, status=404)
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@api_view(['GET'])
@csrf_exempt
def download_document(request, user_id, document_name):
    """Download a specific document for an NGO"""
    try:
        # Try to get authenticated user (session or token)
        authenticated_user = None
        
        # First check session authentication
        if request.user.is_authenticated:
            authenticated_user = request.user
        else:
            # Try token authentication
            auth_token = request.COOKIES.get('auth_token') or request.META.get('HTTP_X_AUTH_TOKEN')
            if auth_token:
                # Find user by token
                for user in User.objects.all():
                    expected_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
                    if expected_token == auth_token:
                        authenticated_user = user
                        break
        
        if not authenticated_user:
            return JsonResponse({
                'success': False,
                'error': 'Authentication required'
            }, status=401)
        
        # Check if user is admin
        if not hasattr(authenticated_user, 'profile') or authenticated_user.profile.role != 'Admin':
            return JsonResponse({
                'success': False,
                'error': 'Admin access required'
            }, status=403)
        
        # Get the NGO user and their profile
        try:
            ngo_user = User.objects.get(id=user_id)
            ngo_profile = ngo_user.profile
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'User not found'
            }, status=404)
        except UserProfile.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'User profile not found'
            }, status=404)
        
        # Find the document
        from .models import VerificationDocument
        from django.http import FileResponse, HttpResponse
        import os
        from django.conf import settings
        
        try:
            document = VerificationDocument.objects.get(
                profile=ngo_profile,
                document_name=document_name
            )
            
            file_path = os.path.join(settings.MEDIA_ROOT, document.document_file.name)
            
            if os.path.exists(file_path):
                # Serve the actual file
                response = FileResponse(open(file_path, 'rb'))
                response['Content-Type'] = 'application/pdf' if document.document_type == 'pdf' else 'application/octet-stream'
                response['Content-Disposition'] = f'attachment; filename="{document.document_name}"'
                return response
            else:
                # File doesn't exist, return a placeholder
                content = f"""
Document: {document.document_name}
Size: {document.file_size} bytes
Uploaded: {document.uploaded_at.strftime("%Y-%m-%d %H:%M:%S")}
NGO: {ngo_profile.organization_name}

This is a test document for verification purposes.
In production, this would be the actual uploaded file.
"""
                response = HttpResponse(content, content_type='text/plain')
                response['Content-Disposition'] = f'attachment; filename="{document.document_name}.txt"'
                return response
            
        except VerificationDocument.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': f'Document "{document_name}" not found'
            }, status=404)
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
