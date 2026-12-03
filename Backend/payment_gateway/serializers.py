"""
Payment Gateway Serializers for DONAURA Sandbox Payment System
"""

from rest_framework import serializers
from .models import PaymentOrder, PaymentTransaction, WebhookLog
from api.models import Campaign
from decimal import Decimal

class PaymentOrderSerializer(serializers.ModelSerializer):
    """Serializer for payment orders"""
    
    campaign_details = serializers.SerializerMethodField()
    time_remaining = serializers.SerializerMethodField()
    
    class Meta:
        model = PaymentOrder
        fields = [
            'id', 'order_id', 'amount', 'currency', 'status', 'payment_method',
            'campaign_id', 'campaign_title', 'campaign_details',
            'donor_name', 'donor_email', 'donor_phone',
            'transaction_fee', 'net_amount', 'time_remaining',
            'created_at', 'expires_at', 'payment_completed_at',
            'notes', 'failure_reason'
        ]
        read_only_fields = [
            'id', 'order_id', 'transaction_fee', 'net_amount', 
            'created_at', 'expires_at', 'payment_completed_at'
        ]
    
    def get_campaign_details(self, obj):
        """Get campaign details"""
        try:
            from api.models import Campaign
            campaign = Campaign.objects.get(id=obj.campaign_id)
            return {
                'title': campaign.title,
                'category': campaign.category,
                'goal_amount': float(campaign.goal_amount),
                'raised_amount': float(campaign.raised_amount),
                'progress_percentage': campaign.progress_percentage
            }
        except Campaign.DoesNotExist:
            return None
    
    def get_time_remaining(self, obj):
        """Get time remaining for order expiry"""
        if obj.is_expired():
            return 0
        
        from django.utils import timezone
        remaining = obj.expires_at - timezone.now()
        return max(0, int(remaining.total_seconds()))

class CreatePaymentOrderSerializer(serializers.Serializer):
    """Serializer for creating payment orders"""
    
    campaign_id = serializers.UUIDField()
    amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal('10.00'))
    donor_name = serializers.CharField(max_length=100)
    donor_email = serializers.EmailField()
    donor_phone = serializers.CharField(max_length=15, required=False, allow_blank=True)
    notes = serializers.JSONField(required=False, default=dict)
    
    def validate_campaign_id(self, value):
        """Validate campaign exists and is active"""
        try:
            from api.models import Campaign
            campaign = Campaign.objects.get(id=value, status='active')
            return value
        except Campaign.DoesNotExist:
            raise serializers.ValidationError("Campaign not found or inactive")
    
    def validate_amount(self, value):
        """Validate donation amount"""
        if value < Decimal('10.00'):
            raise serializers.ValidationError("Minimum donation amount is ₹10")
        
        if value > Decimal('1000000.00'):
            raise serializers.ValidationError("Maximum donation amount is ₹10,00,000")
        
        return value

class PaymentTransactionSerializer(serializers.ModelSerializer):
    """Serializer for payment transactions"""
    
    class Meta:
        model = PaymentTransaction
        fields = [
            'id', 'transaction_id', 'gateway_transaction_id', 'amount', 'status',
            'payment_method', 'card_last4', 'bank_name', 'upi_id',
            'error_code', 'error_message', 'created_at', 'completed_at'
        ]
        read_only_fields = ['id', 'transaction_id', 'created_at', 'completed_at']

class InitiatePaymentSerializer(serializers.Serializer):
    """Serializer for initiating payment"""
    
    order_id = serializers.CharField()
    payment_method = serializers.ChoiceField(choices=PaymentOrder.PAYMENT_METHOD_CHOICES)
    
    # Payment method specific fields
    card_number = serializers.CharField(max_length=19, required=False)
    card_expiry = serializers.CharField(max_length=5, required=False)  # MM/YY
    card_cvv = serializers.CharField(max_length=4, required=False)
    card_holder_name = serializers.CharField(max_length=100, required=False)
    
    bank_code = serializers.CharField(max_length=10, required=False)
    upi_id = serializers.CharField(max_length=100, required=False)
    wallet_type = serializers.CharField(max_length=20, required=False)
    
    def validate_order_id(self, value):
        """Validate order exists and can be paid"""
        try:
            order = PaymentOrder.objects.get(order_id=value)
            if not order.can_be_paid():
                raise serializers.ValidationError("Order cannot be paid (expired or already processed)")
            return value
        except PaymentOrder.DoesNotExist:
            raise serializers.ValidationError("Order not found")
    
    def validate(self, data):
        """Validate payment method specific fields"""
        payment_method = data.get('payment_method')
        
        if payment_method == 'card':
            required_fields = ['card_number', 'card_expiry', 'card_cvv', 'card_holder_name']
            for field in required_fields:
                if not data.get(field):
                    raise serializers.ValidationError(f"{field} is required for card payments")
        
        elif payment_method == 'netbanking':
            if not data.get('bank_code'):
                raise serializers.ValidationError("bank_code is required for net banking")
        
        elif payment_method == 'upi':
            if not data.get('upi_id'):
                raise serializers.ValidationError("upi_id is required for UPI payments")
        
        elif payment_method == 'wallet':
            if not data.get('wallet_type'):
                raise serializers.ValidationError("wallet_type is required for wallet payments")
        
        return data

class WebhookLogSerializer(serializers.ModelSerializer):
    """Serializer for webhook logs"""
    
    class Meta:
        model = WebhookLog
        fields = [
            'id', 'event_type', 'payload', 'processed', 'processing_error',
            'received_at', 'processed_at'
        ]
        read_only_fields = ['id', 'received_at', 'processed_at']

class PaymentStatusSerializer(serializers.Serializer):
    """Serializer for payment status updates"""
    
    order_id = serializers.CharField()
    status = serializers.ChoiceField(choices=PaymentOrder.STATUS_CHOICES)
    gateway_payment_id = serializers.CharField(required=False)
    gateway_signature = serializers.CharField(required=False)
    failure_reason = serializers.CharField(required=False)
    
    def validate_order_id(self, value):
        """Validate order exists"""
        try:
            PaymentOrder.objects.get(order_id=value)
            return value
        except PaymentOrder.DoesNotExist:
            raise serializers.ValidationError("Order not found")

class CampaignListSerializer(serializers.Serializer):
    """Serializer for campaign listing in payment context"""
    
    id = serializers.UUIDField()
    title = serializers.CharField()
    description = serializers.CharField()
    category = serializers.CharField()
    goal_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    raised_amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    progress_percentage = serializers.FloatField()
    image_url = serializers.URLField()
    creator_name = serializers.CharField()
    location = serializers.CharField()
    
    def to_representation(self, instance):
        """Custom representation for campaign data"""
        return {
            'id': str(instance.id),
            'title': instance.title,
            'description': instance.description,
            'category': instance.category,
            'goal_amount': float(instance.goal_amount),
            'raised_amount': float(instance.raised_amount),
            'progress_percentage': instance.progress_percentage,
            'image_url': instance.image_url,
            'creator_name': f"{instance.creator.first_name} {instance.creator.last_name}".strip() or instance.creator.username,
            'location': instance.location or 'India',
            'min_donation': 10.00,
            'max_donation': 1000000.00,
            'currency': 'INR'
        }