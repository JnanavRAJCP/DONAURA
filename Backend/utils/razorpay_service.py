import razorpay
from django.conf import settings
import logging
import uuid
import time
import random
import os

logger = logging.getLogger(__name__)

class RazorpayService:
    def __init__(self):
        self.demo_mode = getattr(settings, 'PAYMENT_DEMO_MODE', True)
        
        if self.demo_mode:
            # Demo mode - no real Razorpay client needed
            self.client = None
            logger.info("Razorpay service running in DEMO mode")
        else:
            # Real Razorpay client - use environment variables for security
            key_id = os.getenv('RAZORPAY_KEY_ID') or getattr(settings, 'RAZORPAY_KEY_ID', None)
            key_secret = os.getenv('RAZORPAY_KEY_SECRET') or getattr(settings, 'RAZORPAY_KEY_SECRET', None)
            
            if not key_id or not key_secret:
                raise ValueError("Razorpay credentials not found. Set RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET environment variables.")
            
            self.client = razorpay.Client(auth=(key_id, key_secret))
        
    def create_order(self, amount, currency='INR', receipt=None, notes=None):
        """
        Create a Razorpay order for payment
        
        Args:
            amount (int): Amount in smallest currency unit (paise for INR)
            currency (str): Currency code (default: INR)
            receipt (str): Receipt ID for tracking
            notes (dict): Additional notes/metadata
            
        Returns:
            dict: Order details or error
        """
        try:
            # Convert amount to paise (Razorpay expects amount in smallest unit)
            amount_in_paise = int(amount * 100)
            
            if self.demo_mode:
                # Demo mode - simulate Razorpay order
                order_id = f"order_demo_{uuid.uuid4().hex[:12]}"
                order = {
                    'id': order_id,
                    'amount': amount_in_paise,
                    'currency': currency,
                    'receipt': receipt or f'receipt_{amount_in_paise}',
                    'status': 'created',
                    'created_at': int(time.time()),
                    'notes': notes or {}
                }
                logger.info(f"Demo Razorpay order created: {order['id']}")
            else:
                # Real Razorpay API call
                order_data = {
                    'amount': amount_in_paise,
                    'currency': currency,
                    'receipt': receipt or f'receipt_{amount_in_paise}',
                    'notes': notes or {}
                }
                
                order = self.client.order.create(data=order_data)
                logger.info(f"Razorpay order created: {order['id']}")
            
            return {
                'success': True,
                'order': order,
                'key_id': os.getenv('RAZORPAY_KEY_ID') or getattr(settings, 'RAZORPAY_KEY_ID', 'rzp_test_demo_key')
            }
            
        except Exception as e:
            logger.error(f"Failed to create Razorpay order: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def verify_payment(self, razorpay_order_id, razorpay_payment_id, razorpay_signature):
        """
        Verify payment signature from Razorpay
        
        Args:
            razorpay_order_id (str): Order ID from Razorpay
            razorpay_payment_id (str): Payment ID from Razorpay
            razorpay_signature (str): Signature from Razorpay
            
        Returns:
            bool: True if verification successful, False otherwise
        """
        try:
            if self.demo_mode:
                # Demo mode - simulate successful verification
                # In demo mode, we accept any signature that looks valid
                if razorpay_order_id and razorpay_payment_id and razorpay_signature:
                    logger.info(f"Demo payment verification successful for order: {razorpay_order_id}")
                    return True
                else:
                    logger.warning(f"Demo payment verification failed - missing data")
                    return False
            else:
                # Real Razorpay verification
                params_dict = {
                    'razorpay_order_id': razorpay_order_id,
                    'razorpay_payment_id': razorpay_payment_id,
                    'razorpay_signature': razorpay_signature
                }
                
                # Verify signature
                self.client.utility.verify_payment_signature(params_dict)
                logger.info(f"Payment verification successful for order: {razorpay_order_id}")
                return True
            
        except Exception as e:
            logger.error(f"Payment verification failed: {str(e)}")
            return False
    
    def get_payment_details(self, payment_id):
        """
        Get payment details from Razorpay
        
        Args:
            payment_id (str): Payment ID from Razorpay
            
        Returns:
            dict: Payment details or error
        """
        try:
            if self.demo_mode:
                # Demo mode - simulate payment details
                payment = {
                    'id': payment_id,
                    'amount': 50000,  # Will be overridden with actual amount
                    'currency': 'INR',
                    'status': 'captured',
                    'method': 'card',
                    'created_at': int(time.time()),
                    'card': {
                        'network': 'Visa',
                        'last4': '1111',
                        'type': 'credit'
                    }
                }
                return {
                    'success': True,
                    'payment': payment
                }
            else:
                # Real Razorpay API call
                payment = self.client.payment.fetch(payment_id)
                return {
                    'success': True,
                    'payment': payment
                }
        except Exception as e:
            logger.error(f"Failed to fetch payment details: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def create_test_order(self, amount, campaign_title, donor_name):
        """
        Create a test order with proper metadata for donations
        
        Args:
            amount (float): Donation amount in rupees
            campaign_title (str): Title of the campaign
            donor_name (str): Name of the donor
            
        Returns:
            dict: Order details for frontend
        """
        receipt = f"donation_{int(amount)}_{hash(campaign_title) % 10000}"
        notes = {
            'campaign': campaign_title,
            'donor': donor_name,
            'type': 'donation',
            'test_mode': True
        }
        
        result = self.create_order(amount, receipt=receipt, notes=notes)
        
        if result['success']:
            return {
                'success': True,
                'order_id': result['order']['id'],
                'amount': result['order']['amount'],
                'currency': result['order']['currency'],
                'key_id': result['key_id'],
                'receipt': result['order']['receipt'],
                'notes': result['order']['notes']
            }
        else:
            return result

# Create global instance
razorpay_service = RazorpayService()