"""
Payment Gateway Views for DONAURA Sandbox Payment System
"""

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db import transaction
from decimal import Decimal
import json
import random
import hashlib
import hmac
import time
from datetime import datetime, timedelta

from .models import PaymentOrder, PaymentTransaction, WebhookLog, PaymentGatewayConfig
from .serializers import (
    PaymentOrderSerializer, CreatePaymentOrderSerializer, PaymentTransactionSerializer,
    InitiatePaymentSerializer, PaymentStatusSerializer, CampaignListSerializer
)
from api.models import Campaign, Donation, Receipt

# Import Razorpay service
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.razorpay_service import razorpay_service

# ============ CAMPAIGN ENDPOINTS ============

@api_view(['GET'])
@permission_classes([AllowAny])
def list_campaigns_for_payment(request):
    """List all active campaigns available for donation"""
    try:
        campaigns = Campaign.objects.filter(status='active').order_by('-created_at')
        serializer = CampaignListSerializer(campaigns, many=True)
        
        return Response({
            'success': True,
            'campaigns': serializer.data,
            'total_campaigns': campaigns.count(),
            'payment_methods': [
                {'code': 'card', 'name': 'Credit/Debit Card', 'icon': '💳'},
                {'code': 'netbanking', 'name': 'Net Banking', 'icon': '🏦'},
                {'code': 'upi', 'name': 'UPI', 'icon': '📱'},
                {'code': 'wallet', 'name': 'Digital Wallet', 'icon': '💰'}
            ]
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Failed to fetch campaigns: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def get_campaign_details(request, campaign_id):
    """Get detailed information about a specific campaign"""
    try:
        campaign = Campaign.objects.get(id=campaign_id, status='active')
        serializer = CampaignListSerializer(campaign)
        
        # Get recent donations for this campaign
        recent_donations = Donation.objects.filter(
            campaign=campaign, 
            payment_status='completed'
        ).order_by('-created_at')[:5]
        
        recent_donations_data = []
        for donation in recent_donations:
            recent_donations_data.append({
                'amount': float(donation.amount),
                'donor_name': donation.donor_name if not donation.is_anonymous else 'Anonymous',
                'message': donation.message,
                'created_at': donation.created_at.isoformat()
            })
        
        return Response({
            'success': True,
            'campaign': serializer.data,
            'recent_donations': recent_donations_data,
            'donation_stats': {
                'total_donors': recent_donations.count(),
                'average_donation': float(campaign.raised_amount / max(1, recent_donations.count())),
                'last_donation_at': recent_donations.first().created_at.isoformat() if recent_donations.exists() else None
            }
        })
        
    except Campaign.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Campaign not found or inactive'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Failed to fetch campaign details: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ============ PAYMENT ORDER ENDPOINTS ============

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_payment_order(request):
    """Create a new payment order for donation"""
    try:
        serializer = CreatePaymentOrderSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get campaign details
        campaign = Campaign.objects.get(id=serializer.validated_data['campaign_id'])
        
        # Create payment order
        with transaction.atomic():
            order = PaymentOrder.objects.create(
                user=request.user,
                campaign_id=campaign.id,
                campaign_title=campaign.title,
                amount=serializer.validated_data['amount'],
                donor_name=serializer.validated_data['donor_name'],
                donor_email=serializer.validated_data['donor_email'],
                donor_phone=serializer.validated_data.get('donor_phone', ''),
                notes=serializer.validated_data.get('notes', {})
            )
        
        # Return order details
        order_serializer = PaymentOrderSerializer(order)
        
        return Response({
            'success': True,
            'order': order_serializer.data,
            'payment_url': f'/api/payment/gateway/{order.order_id}/',
            'expires_in': order.time_remaining if hasattr(order, 'time_remaining') else 900  # 15 minutes
        }, status=status.HTTP_201_CREATED)
        
    except Campaign.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Campaign not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Failed to create payment order: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_payment_order(request, order_id):
    """Get payment order details"""
    try:
        order = PaymentOrder.objects.get(order_id=order_id, user=request.user)
        serializer = PaymentOrderSerializer(order)
        
        return Response({
            'success': True,
            'order': serializer.data
        })
        
    except PaymentOrder.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Payment order not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Failed to fetch payment order: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ============ RAZORPAY INTEGRATION ENDPOINTS ============

@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def create_razorpay_order(request):
    """Create Razorpay order for donation"""
    try:
        # Get authenticated user (if available)
        authenticated_user = None
        
        # First check session authentication
        if request.user.is_authenticated:
            authenticated_user = request.user
        else:
            # Check token authentication
            auth_token = request.COOKIES.get('auth_token') or request.META.get('HTTP_X_AUTH_TOKEN')
            if auth_token:
                import hashlib
                from django.contrib.auth.models import User
                for user in User.objects.all():
                    expected_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
                    if expected_token == auth_token:
                        authenticated_user = user
                        break
        
        if not authenticated_user:
            # For testing purposes, create a temporary user or use admin
            from django.contrib.auth.models import User
            try:
                authenticated_user = User.objects.get(username='admin')
                print(f"Using admin user for donation: {authenticated_user.username}")
            except User.DoesNotExist:
                return Response({
                    'success': False,
                    'error': 'Authentication required. Please login to make a donation.'
                }, status=status.HTTP_401_UNAUTHORIZED)
        # Validate request data
        required_fields = ['campaign_id', 'amount', 'donor_name', 'donor_email']
        for field in required_fields:
            if not request.data.get(field):
                return Response({
                    'success': False,
                    'error': f'{field} is required'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get campaign
        try:
            campaign = Campaign.objects.get(id=request.data['campaign_id'], status='active')
        except Campaign.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Campaign not found or inactive'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Validate amount
        amount = float(request.data['amount'])
        if amount < 1:
            return Response({
                'success': False,
                'error': 'Minimum donation amount is ₹1'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create Razorpay order
        razorpay_result = razorpay_service.create_test_order(
            amount=amount,
            campaign_title=campaign.title,
            donor_name=request.data['donor_name']
        )
        
        if not razorpay_result['success']:
            return Response({
                'success': False,
                'error': 'Failed to create payment order'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Create local payment order
        with transaction.atomic():
            order = PaymentOrder.objects.create(
                user=authenticated_user,
                campaign_id=campaign.id,
                campaign_title=campaign.title,
                amount=Decimal(str(amount)),
                donor_name=request.data['donor_name'],
                donor_email=request.data['donor_email'],
                donor_phone=request.data.get('donor_phone', ''),
                notes=request.data.get('notes', {}),
                gateway_order_id=razorpay_result['order_id']
            )
        
        return Response({
            'success': True,
            'order': {
                'id': razorpay_result['order_id'],
                'amount': razorpay_result['amount'],  # Amount in paise
                'currency': razorpay_result['currency'],
                'key': razorpay_result['key_id'],
                'name': 'DONAURA',
                'description': f'Donation to {campaign.title}',
                'image': '/logo.png',
                'prefill': {
                    'name': request.data['donor_name'],
                    'email': request.data['donor_email'],
                    'contact': request.data.get('donor_phone', '')
                },
                'theme': {
                    'color': '#667eea'
                },
                'modal': {
                    'ondismiss': 'function(){console.log("Payment cancelled")}'
                }
            },
            'local_order_id': order.order_id,
            'campaign': {
                'id': campaign.id,
                'title': campaign.title,
                'description': campaign.description,
                'goal_amount': float(campaign.goal_amount),
                'raised_amount': float(campaign.raised_amount)
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Failed to create Razorpay order: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def verify_razorpay_payment(request):
    """Verify Razorpay payment and complete donation"""
    try:
        # Get authenticated user (same logic as create order)
        authenticated_user = None
        
        if request.user.is_authenticated:
            authenticated_user = request.user
        else:
            auth_token = request.COOKIES.get('auth_token') or request.META.get('HTTP_X_AUTH_TOKEN')
            if auth_token:
                import hashlib
                from django.contrib.auth.models import User
                for user in User.objects.all():
                    expected_token = hashlib.md5(f"{user.id}_{user.username}".encode()).hexdigest()
                    if expected_token == auth_token:
                        authenticated_user = user
                        break
        
        if not authenticated_user:
            # For testing purposes, use admin user
            from django.contrib.auth.models import User
            try:
                authenticated_user = User.objects.get(username='admin')
                print(f"Using admin user for payment verification: {authenticated_user.username}")
            except User.DoesNotExist:
                return Response({
                    'success': False,
                    'error': 'Authentication required'
                }, status=status.HTTP_401_UNAUTHORIZED)
        # Get payment details from request
        razorpay_order_id = request.data.get('razorpay_order_id')
        razorpay_payment_id = request.data.get('razorpay_payment_id')
        razorpay_signature = request.data.get('razorpay_signature')
        
        if not all([razorpay_order_id, razorpay_payment_id, razorpay_signature]):
            return Response({
                'success': False,
                'error': 'Missing payment verification data'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Verify payment signature
        is_valid = razorpay_service.verify_payment(
            razorpay_order_id, 
            razorpay_payment_id, 
            razorpay_signature
        )
        
        if not is_valid:
            return Response({
                'success': False,
                'error': 'Payment verification failed'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get local order
        try:
            order = PaymentOrder.objects.get(gateway_order_id=razorpay_order_id)
        except PaymentOrder.DoesNotExist:
            return Response({
                'success': False,
                'error': 'Order not found'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get payment details from Razorpay
        payment_details = razorpay_service.get_payment_details(razorpay_payment_id)
        
        if not payment_details['success']:
            return Response({
                'success': False,
                'error': 'Failed to fetch payment details'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Complete the donation
        with transaction.atomic():
            # Update order status
            order.status = 'completed'
            order.gateway_payment_id = razorpay_payment_id
            order.payment_completed_at = timezone.now()
            order.save()
            
            # Create donation record
            campaign = Campaign.objects.get(id=order.campaign_id)
            
            donation = Donation.objects.create(
                donor=order.user,
                campaign=campaign,
                amount=order.amount,
                payment_status='completed',
                transaction_id=razorpay_payment_id,
                donor_name=order.donor_name,
                donor_email=order.donor_email,
                donor_phone=order.donor_phone,
                message=order.notes.get('message', '') if isinstance(order.notes, dict) else '',
                is_anonymous=order.notes.get('is_anonymous', False) if isinstance(order.notes, dict) else False
            )
            
            # Update campaign raised amount
            campaign.raised_amount += order.amount
            campaign.save()
            
            # Generate receipt
            receipt = Receipt.objects.create(
                donation=donation,
                financial_year=get_financial_year()
            )
            
            # Create social post if share_on_social is enabled
            share_on_social = order.notes.get('share_on_social', False) if isinstance(order.notes, dict) else False
            if share_on_social:
                from api.models import SocialPost
                
                # Create social post content
                donor_display_name = 'Anonymous Donor' if donation.is_anonymous else donation.donor_name
                post_content = f"🎉 {donor_display_name} just donated ₹{float(donation.amount):,.0f} to '{campaign.title}'!"
                
                if donation.message and not donation.is_anonymous:
                    post_content += f"\n\n💬 \"{donation.message}\""
                
                post_content += f"\n\n🙏 Thank you for making a difference! Every contribution brings us closer to our goal."
                
                try:
                    SocialPost.objects.create(
                        author=order.user,
                        content=post_content,
                        post_type='donation',
                        campaign=campaign,
                        donation=donation,
                        is_anonymous=donation.is_anonymous
                    )
                    print(f"Created social post for donation {donation.id} (anonymous: {donation.is_anonymous})")
                except Exception as e:
                    print(f"Failed to create social post: {e}")
                    # Don't fail the donation if social post creation fails
        
        # Send confirmation email
        try:
            from utils.django_email_service import send_donation_receipt_email
            
            # Send donation receipt email
            receipt_data = {
                'receipt_id': receipt.receipt_number,
                'donor_name': donation.donor_name,
                'donor_email': donation.donor_email,
                'amount': float(donation.amount),
                'campaign_title': campaign.title,
                'organization': campaign.creator.first_name or campaign.creator.username,
                'category': campaign.category,
                'status': 'completed',
                'date': donation.created_at,
                'message': donation.message
            }
            
            email_result = send_donation_receipt_email(receipt_data)
            print(f"Receipt email result: {email_result}")
            
        except Exception as e:
            print(f"Failed to send receipt email: {e}")
            import traceback
            traceback.print_exc()
            # Don't fail the donation if email fails
        
        return Response({
            'success': True,
            'message': 'Payment verified and donation completed successfully',
            'donation': {
                'id': str(donation.id),
                'amount': float(donation.amount),
                'campaign': campaign.title,
                'receipt_id': receipt.receipt_number,
                'transaction_id': razorpay_payment_id
            },
            'receipt': {
                'id': receipt.receipt_number,
                'download_url': f'/api/receipts/{receipt.receipt_number}/'
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Payment verification failed: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ============ PAYMENT PROCESSING ENDPOINTS ============

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def initiate_payment(request):
    """Initiate payment process"""
    try:
        serializer = InitiatePaymentSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'success': False,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Get payment order
        order = PaymentOrder.objects.get(order_id=serializer.validated_data['order_id'])
        
        # Check if order can be paid
        if not order.can_be_paid():
            return Response({
                'success': False,
                'error': 'Order cannot be paid (expired or already processed)'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create payment transaction
        with transaction.atomic():
            payment_transaction = PaymentTransaction.objects.create(
                order=order,
                amount=order.amount,
                payment_method=serializer.validated_data['payment_method'],
                card_last4=serializer.validated_data.get('card_number', '')[-4:] if serializer.validated_data.get('card_number') else None,
                bank_name=get_bank_name(serializer.validated_data.get('bank_code')),
                upi_id=serializer.validated_data.get('upi_id')
            )
            
            # Update order status
            order.status = 'processing'
            order.payment_method = serializer.validated_data['payment_method']
            order.save()
        
        # Simulate payment processing
        payment_result = simulate_payment_processing(payment_transaction, serializer.validated_data)
        
        return Response({
            'success': True,
            'transaction': PaymentTransactionSerializer(payment_transaction).data,
            'payment_result': payment_result,
            'redirect_url': payment_result.get('redirect_url') if payment_result.get('requires_redirect') else None
        })
        
    except PaymentOrder.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Payment order not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Failed to initiate payment: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def simulate_payment_processing(payment_transaction, payment_data):
    """Simulate payment processing with random outcomes"""
    
    # Get gateway config for success rates
    try:
        config = PaymentGatewayConfig.objects.first()
        if not config:
            config = PaymentGatewayConfig.objects.create()
    except:
        config = PaymentGatewayConfig()
    
    # Generate random outcome based on configured rates
    outcome = random.choices(
        ['success', 'failed', 'pending'],
        weights=[config.success_rate, config.failure_rate, config.pending_rate]
    )[0]
    
    # Simulate processing delay
    processing_delay = random.uniform(1, 3)  # 1-3 seconds
    
    # Generate gateway response
    gateway_response = {
        'gateway_order_id': f"gw_order_{payment_transaction.id}",
        'gateway_payment_id': f"gw_pay_{payment_transaction.id}",
        'amount': float(payment_transaction.amount),
        'currency': 'INR',
        'status': outcome,
        'processing_time': processing_delay,
        'timestamp': timezone.now().isoformat()
    }
    
    # Add payment method specific details
    if payment_transaction.payment_method == 'card':
        gateway_response.update({
            'card_network': random.choice(['VISA', 'MASTERCARD', 'RUPAY']),
            'card_type': random.choice(['CREDIT', 'DEBIT']),
            'bank': random.choice(['HDFC', 'ICICI', 'SBI', 'AXIS'])
        })
    elif payment_transaction.payment_method == 'upi':
        gateway_response.update({
            'upi_transaction_id': f"upi_{int(time.time())}",
            'vpa': payment_data.get('upi_id')
        })
    
    # Update transaction with gateway response
    payment_transaction.gateway_response = gateway_response
    payment_transaction.gateway_transaction_id = gateway_response['gateway_payment_id']
    
    if outcome == 'success':
        payment_transaction.status = 'success'
        payment_transaction.completed_at = timezone.now()
        
        # Schedule webhook call (simulate async processing)
        schedule_webhook_call(payment_transaction.order, 'payment.success', gateway_response)
        
    elif outcome == 'failed':
        payment_transaction.status = 'failed'
        payment_transaction.error_code = random.choice(['CARD_DECLINED', 'INSUFFICIENT_FUNDS', 'BANK_ERROR', 'NETWORK_ERROR'])
        payment_transaction.error_message = get_error_message(payment_transaction.error_code)
        payment_transaction.completed_at = timezone.now()
        
        # Schedule webhook call
        schedule_webhook_call(payment_transaction.order, 'payment.failed', gateway_response)
        
    else:  # pending
        payment_transaction.status = 'processing'
        # Will be updated later via webhook
        schedule_webhook_call(payment_transaction.order, 'payment.pending', gateway_response, delay=random.randint(5, 30))
    
    payment_transaction.save()
    
    return {
        'status': outcome,
        'gateway_response': gateway_response,
        'requires_redirect': outcome == 'pending',
        'redirect_url': f'/api/payment/status/{payment_transaction.order.order_id}/' if outcome == 'pending' else None,
        'estimated_completion': (timezone.now() + timedelta(seconds=processing_delay)).isoformat()
    }

def schedule_webhook_call(order, event_type, gateway_response, delay=2):
    """Schedule a webhook call (simulate async processing)"""
    from threading import Timer
    
    def make_webhook_call():
        webhook_payload = {
            'event': event_type,
            'order_id': order.order_id,
            'payment_id': gateway_response.get('gateway_payment_id'),
            'amount': gateway_response.get('amount'),
            'currency': gateway_response.get('currency', 'INR'),
            'status': gateway_response.get('status'),
            'created_at': timezone.now().isoformat(),
            'gateway_response': gateway_response
        }
        
        # Create webhook signature
        webhook_secret = 'webhook_secret_abcdef'  # From config
        signature = create_webhook_signature(webhook_payload, webhook_secret)
        
        # Process webhook (simulate external call)
        process_webhook_payload(webhook_payload, signature)
    
    # Schedule the webhook call
    timer = Timer(delay, make_webhook_call)
    timer.start()

def create_webhook_signature(payload, secret):
    """Create webhook signature for verification"""
    payload_string = json.dumps(payload, sort_keys=True)
    signature = hmac.new(
        secret.encode('utf-8'),
        payload_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    return signature

# ============ WEBHOOK ENDPOINTS ============

@csrf_exempt
@require_http_methods(["POST"])
def payment_webhook(request):
    """Handle payment webhook from gateway"""
    try:
        # Parse webhook payload
        payload = json.loads(request.body.decode('utf-8'))
        signature = request.headers.get('X-Webhook-Signature', '')
        
        # Log webhook
        webhook_log = WebhookLog.objects.create(
            event_type=payload.get('event', 'unknown'),
            payload=payload,
            signature=signature
        )
        
        # Process webhook
        result = process_webhook_payload(payload, signature)
        
        # Update webhook log
        webhook_log.processed = result['success']
        webhook_log.processing_error = result.get('error')
        webhook_log.processed_at = timezone.now()
        webhook_log.save()
        
        return JsonResponse(result)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON payload'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Webhook processing failed: {str(e)}'
        }, status=500)

def process_webhook_payload(payload, signature):
    """Process webhook payload and update payment status"""
    try:
        # Verify signature (in production)
        # if not verify_webhook_signature(payload, signature):
        #     return {'success': False, 'error': 'Invalid signature'}
        
        event_type = payload.get('event')
        order_id = payload.get('order_id')
        
        if not order_id:
            return {'success': False, 'error': 'Missing order_id'}
        
        # Get payment order
        try:
            order = PaymentOrder.objects.get(order_id=order_id)
        except PaymentOrder.DoesNotExist:
            return {'success': False, 'error': 'Order not found'}
        
        # Process based on event type
        with transaction.atomic():
            if event_type == 'payment.success':
                return handle_payment_success(order, payload)
            elif event_type == 'payment.failed':
                return handle_payment_failure(order, payload)
            elif event_type == 'payment.pending':
                return handle_payment_pending(order, payload)
            else:
                return {'success': False, 'error': f'Unknown event type: {event_type}'}
        
    except Exception as e:
        return {'success': False, 'error': f'Processing error: {str(e)}'}

def handle_payment_success(order, payload):
    """Handle successful payment"""
    try:
        # Update order status
        order.status = 'completed'
        order.gateway_payment_id = payload.get('payment_id')
        order.payment_completed_at = timezone.now()
        order.save()
        
        # Create donation record
        campaign = Campaign.objects.get(id=order.campaign_id)
        
        donation = Donation.objects.create(
            donor=order.user,
            campaign=campaign,
            amount=order.net_amount,  # Amount after gateway fees
            payment_status='completed',
            transaction_id=payload.get('payment_id'),
            donor_name=order.donor_name,
            donor_email=order.donor_email,
            donor_phone=order.donor_phone,
            notes=order.notes
        )
        
        # Update campaign raised amount
        campaign.raised_amount += order.net_amount
        campaign.save()
        
        # Generate receipt
        Receipt.objects.create(
            donation=donation,
            financial_year=get_financial_year()
        )
        
        # Send confirmation email (if email service is configured)
        try:
            send_donation_confirmation_email(donation)
        except Exception as e:
            print(f"Failed to send confirmation email: {e}")
        
        return {
            'success': True,
            'message': 'Payment processed successfully',
            'donation_id': str(donation.id)
        }
        
    except Exception as e:
        return {'success': False, 'error': f'Failed to process successful payment: {str(e)}'}

def handle_payment_failure(order, payload):
    """Handle failed payment"""
    try:
        order.status = 'failed'
        order.failure_reason = payload.get('gateway_response', {}).get('error_message', 'Payment failed')
        order.save()
        
        return {
            'success': True,
            'message': 'Payment failure processed'
        }
        
    except Exception as e:
        return {'success': False, 'error': f'Failed to process payment failure: {str(e)}'}

def handle_payment_pending(order, payload):
    """Handle pending payment"""
    try:
        order.status = 'pending'
        order.gateway_payment_id = payload.get('payment_id')
        order.save()
        
        # Schedule another webhook call for final status
        schedule_webhook_call(
            order, 
            random.choice(['payment.success', 'payment.failed']),
            payload.get('gateway_response', {}),
            delay=random.randint(10, 60)  # 10-60 seconds
        )
        
        return {
            'success': True,
            'message': 'Payment pending status updated'
        }
        
    except Exception as e:
        return {'success': False, 'error': f'Failed to process pending payment: {str(e)}'}

# ============ STATUS AND UTILITY ENDPOINTS ============

@api_view(['GET'])
@permission_classes([AllowAny])
def get_payment_status(request, order_id):
    """Get current payment status"""
    try:
        order = PaymentOrder.objects.get(order_id=order_id)
        serializer = PaymentOrderSerializer(order)
        
        # Get latest transaction
        latest_transaction = order.transactions.order_by('-created_at').first()
        transaction_data = PaymentTransactionSerializer(latest_transaction).data if latest_transaction else None
        
        return Response({
            'success': True,
            'order': serializer.data,
            'latest_transaction': transaction_data,
            'is_completed': order.status == 'completed',
            'can_retry': order.status in ['failed', 'cancelled'] and not order.is_expired()
        })
        
    except PaymentOrder.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Payment order not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Failed to fetch payment status: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_user_payment_history(request):
    """Get user's payment history"""
    try:
        orders = PaymentOrder.objects.filter(user=request.user).order_by('-created_at')
        
        # Pagination
        page_size = int(request.GET.get('page_size', 10))
        page = int(request.GET.get('page', 1))
        start = (page - 1) * page_size
        end = start + page_size
        
        paginated_orders = orders[start:end]
        serializer = PaymentOrderSerializer(paginated_orders, many=True)
        
        return Response({
            'success': True,
            'orders': serializer.data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': orders.count(),
                'has_next': end < orders.count()
            }
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Failed to fetch payment history: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# ============ UTILITY FUNCTIONS ============

def get_bank_name(bank_code):
    """Get bank name from bank code"""
    bank_mapping = {
        'HDFC': 'HDFC Bank',
        'ICICI': 'ICICI Bank',
        'SBI': 'State Bank of India',
        'AXIS': 'Axis Bank',
        'KOTAK': 'Kotak Mahindra Bank',
        'YES': 'Yes Bank',
        'PNB': 'Punjab National Bank',
        'BOB': 'Bank of Baroda'
    }
    return bank_mapping.get(bank_code, 'Unknown Bank')

def get_error_message(error_code):
    """Get user-friendly error message"""
    error_messages = {
        'CARD_DECLINED': 'Your card was declined. Please try with a different card.',
        'INSUFFICIENT_FUNDS': 'Insufficient funds in your account.',
        'BANK_ERROR': 'Bank server is temporarily unavailable. Please try again.',
        'NETWORK_ERROR': 'Network connectivity issue. Please check your connection.',
        'EXPIRED_CARD': 'Your card has expired. Please use a valid card.',
        'INVALID_CVV': 'Invalid CVV. Please check and try again.',
        'LIMIT_EXCEEDED': 'Transaction limit exceeded. Please contact your bank.'
    }
    return error_messages.get(error_code, 'Payment failed due to technical error.')

def get_financial_year():
    """Get current financial year"""
    now = datetime.now()
    if now.month >= 4:  # April onwards
        return f"{now.year}-{str(now.year + 1)[2:]}"
    else:  # January to March
        return f"{now.year - 1}-{str(now.year)[2:]}"

def send_donation_confirmation_email(donation):
    """Send donation confirmation email"""
    try:
        from utils.email_service import email_service
        
        subject = f"Thank you for your donation to {donation.campaign.title}"
        message = f"""
Dear {donation.donor_name},

Thank you for your generous donation of ₹{donation.amount} to {donation.campaign.title}.

Your donation will make a real difference and help us achieve our goal.

Transaction ID: {donation.transaction_id}
Date: {donation.created_at.strftime('%B %d, %Y at %I:%M %p')}

Best regards,
DONAURA Team
        """
        
        email_service.send_email(
            to_email=donation.donor_email,
            subject=subject,
            message=message
        )
        
    except Exception as e:
        print(f"Email sending failed: {e}")
        # Don't raise exception as email is not critical