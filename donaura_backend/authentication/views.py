from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from .serializers import UserRegistrationSerializer, UserLoginSerializer, UserSerializer
from .email_utils import send_welcome_email
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def register_user(request):
    """
    Register a new user and send welcome email
    """
    serializer = UserRegistrationSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        
        # Send welcome email
        email_sent = send_welcome_email(user.email, user.first_name or user.username)
        
        # Log the user in after registration
        login(request, user)
        
        # Return user data
        user_serializer = UserSerializer(user)
        
        return Response({
            'success': True,
            'message': 'User registered successfully!',
            'user': user_serializer.data,
            'email_sent': email_sent
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'message': 'Registration failed',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def login_user(request):
    """
    Login user with username/email and password
    """
    serializer = UserLoginSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        
        # Return user data
        user_serializer = UserSerializer(user)
        
        return Response({
            'success': True,
            'message': 'Login successful!',
            'user': user_serializer.data
        }, status=status.HTTP_200_OK)
    
    return Response({
        'success': False,
        'message': 'Login failed',
        'errors': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_user(request):
    """
    Logout current user
    """
    logout(request)
    return Response({
        'success': True,
        'message': 'Logout successful!'
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_profile(request):
    """
    Get current user profile
    """
    serializer = UserSerializer(request.user)
    return Response({
        'success': True,
        'user': serializer.data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([AllowAny])
def check_auth_status(request):
    """
    Check if user is authenticated
    """
    if request.user.is_authenticated:
        serializer = UserSerializer(request.user)
        return Response({
            'authenticated': True,
            'user': serializer.data
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            'authenticated': False,
            'user': None
        }, status=status.HTTP_200_OK)


# NGO Verification Endpoints

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_pending_ngos(request):
    """
    Get all NGOs pending verification (Admin only)
    """
    # Check if user is admin
    if not request.user.is_staff and not request.user.is_superuser:
        try:
            profile = request.user.profile
            if profile.role != 'Admin':
                return Response({
                    'success': False,
                    'error': 'Admin access required'
                }, status=status.HTTP_403_FORBIDDEN)
        except:
            return Response({
                'success': False,
                'error': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
    
    from .models import UserProfile
    
    # Get all pending NGOs
    pending_ngos = UserProfile.objects.filter(
        role='NGO',
        status='pending'
    ).select_related('user').order_by('-created_at')
    
    ngos_data = []
    for profile in pending_ngos:
        ngos_data.append({
            'id': profile.user.id,
            'username': profile.user.username,
            'email': profile.user.email,
            'first_name': profile.user.first_name,
            'last_name': profile.user.last_name,
            'organization_name': profile.organization_name or 'Not provided',
            'registration_number': profile.registration_number or 'Not provided',
            'phone_number': profile.phone_number or '',
            'website_url': profile.website_url or '',
            'verification_documents': profile.verification_documents or [],
            'status': profile.status,
            'created_at': profile.created_at.isoformat() if profile.created_at else None
        })
    
    return Response({
        'success': True,
        'pending_ngos': ngos_data,
        'count': len(ngos_data)
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_verification_stats(request):
    """
    Get NGO verification statistics (Admin only)
    """
    # Check if user is admin
    if not request.user.is_staff and not request.user.is_superuser:
        try:
            profile = request.user.profile
            if profile.role != 'Admin':
                return Response({
                    'success': False,
                    'error': 'Admin access required'
                }, status=status.HTTP_403_FORBIDDEN)
        except:
            return Response({
                'success': False,
                'error': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
    
    from .models import UserProfile
    from django.utils import timezone
    from datetime import timedelta
    
    # Get counts
    total_ngos = UserProfile.objects.filter(role='NGO').count()
    pending_count = UserProfile.objects.filter(role='NGO', status='pending').count()
    verified_count = UserProfile.objects.filter(role='NGO', status='active').count()
    rejected_count = UserProfile.objects.filter(role='NGO', status='rejected').count()
    
    # Get approved today count
    today = timezone.now().date()
    approved_today = UserProfile.objects.filter(
        role='NGO',
        status='active',
        updated_at__date=today
    ).count()
    
    # Calculate average processing time
    completed_ngos = UserProfile.objects.filter(
        role='NGO',
        status__in=['active', 'rejected']
    ).exclude(created_at__isnull=True).exclude(updated_at__isnull=True)
    
    if completed_ngos.exists():
        total_time = sum([
            (ngo.updated_at - ngo.created_at).total_seconds() / 86400  # Convert to days
            for ngo in completed_ngos
        ])
        avg_processing_time = total_time / completed_ngos.count()
    else:
        avg_processing_time = 0
    
    # Calculate success rate
    total_processed = verified_count + rejected_count
    success_rate = (verified_count / total_processed * 100) if total_processed > 0 else 0
    
    return Response({
        'success': True,
        'stats': {
            'total_ngos': total_ngos,
            'pending_verifications': pending_count,
            'verified_ngos': verified_count,
            'rejected_ngos': rejected_count,
            'approved_today': approved_today,
            'avg_processing_time_days': round(avg_processing_time, 1),
            'success_rate': round(success_rate, 1)
        }
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@csrf_exempt
def approve_ngo(request, user_id):
    """
    Approve an NGO verification (Admin only)
    """
    # Check if user is admin
    if not request.user.is_staff and not request.user.is_superuser:
        try:
            profile = request.user.profile
            if profile.role != 'Admin':
                return Response({
                    'success': False,
                    'error': 'Admin access required'
                }, status=status.HTTP_403_FORBIDDEN)
        except:
            return Response({
                'success': False,
                'error': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
    
    from .models import UserProfile
    
    try:
        user = User.objects.get(id=user_id)
        profile = user.profile
        
        if profile.role != 'NGO':
            return Response({
                'success': False,
                'error': 'User is not an NGO'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        profile.status = 'active'
        profile.save()
        
        return Response({
            'success': True,
            'message': f'NGO {user.username} approved successfully'
        }, status=status.HTTP_200_OK)
        
    except User.DoesNotExist:
        return Response({
            'success': False,
            'error': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@csrf_exempt
def reject_ngo(request, user_id):
    """
    Reject an NGO verification (Admin only)
    """
    # Check if user is admin
    if not request.user.is_staff and not request.user.is_superuser:
        try:
            profile = request.user.profile
            if profile.role != 'Admin':
                return Response({
                    'success': False,
                    'error': 'Admin access required'
                }, status=status.HTTP_403_FORBIDDEN)
        except:
            return Response({
                'success': False,
                'error': 'Admin access required'
            }, status=status.HTTP_403_FORBIDDEN)
    
    from .models import UserProfile
    import json
    
    try:
        user = User.objects.get(id=user_id)
        profile = user.profile
        
        if profile.role != 'NGO':
            return Response({
                'success': False,
                'error': 'User is not an NGO'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get rejection reason from request
        data = json.loads(request.body) if request.body else {}
        reason = data.get('reason', 'No reason provided')
        
        profile.status = 'rejected'
        profile.save()
        
        return Response({
            'success': True,
            'message': f'NGO {user.username} rejected'
        }, status=status.HTTP_200_OK)
        
    except User.DoesNotExist:
        return Response({
            'success': False,
            'error': 'User not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
