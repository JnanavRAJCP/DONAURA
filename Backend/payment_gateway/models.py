"""
Payment Gateway Models for DONAURA Sandbox Payment System
"""

from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal
import uuid
import secrets
import string
from datetime import datetime, timedelta
from django.utils import timezone

class PaymentOrder(models.Model):
    """Payment orders for donation transactions"""
    
    STATUS_CHOICES = [
        ('created', 'Created'),
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('card', 'Credit/Debit Card'),
        ('netbanking', 'Net Banking'),
        ('upi', 'UPI'),
        ('wallet', 'Digital Wallet'),
    ]
    
    # Order identification
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_id = models.CharField(max_length=50, unique=True)  # Public order ID
    gateway_order_id = models.CharField(max_length=100, blank=True, null=True)  # Gateway's order ID
    
    # Payment details
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='INR')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='created')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True, null=True)
    
    # User and campaign info
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payment_orders')
    campaign_id = models.UUIDField()  # Reference to campaign
    campaign_title = models.CharField(max_length=200)
    
    # Donor information
    donor_name = models.CharField(max_length=100)
    donor_email = models.EmailField()
    donor_phone = models.CharField(max_length=15, blank=True, null=True)
    
    # Payment gateway details
    gateway_payment_id = models.CharField(max_length=100, blank=True, null=True)
    gateway_signature = models.CharField(max_length=200, blank=True, null=True)
    
    # Transaction details
    transaction_fee = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    net_amount = models.DecimalField(max_digits=12, decimal_places=2)  # Amount after fees
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    payment_completed_at = models.DateTimeField(blank=True, null=True)
    expires_at = models.DateTimeField()  # Order expiry
    
    # Additional data
    notes = models.JSONField(default=dict, blank=True)
    failure_reason = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order_id']),
            models.Index(fields=['gateway_order_id']),
            models.Index(fields=['status']),
            models.Index(fields=['user', 'status']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.order_id:
            self.order_id = self.generate_order_id()
        
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=15)  # 15 min expiry
        
        # Calculate net amount (no fees deducted for donations)
        if not self.net_amount:
            self.transaction_fee = Decimal('0.00')  # No gateway fee for donations
            self.net_amount = self.amount  # Full amount goes to campaign
        
        super().save(*args, **kwargs)
    
    def generate_order_id(self):
        """Generate unique order ID"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_suffix = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(6))
        return f"DON_{timestamp}_{random_suffix}"
    
    def is_expired(self):
        """Check if order has expired"""
        return timezone.now() > self.expires_at
    
    def can_be_paid(self):
        """Check if order can be paid"""
        return self.status in ['created', 'pending'] and not self.is_expired()
    
    def __str__(self):
        return f"Order {self.order_id} - ₹{self.amount} - {self.status}"

class PaymentTransaction(models.Model):
    """Individual payment transaction attempts"""
    
    STATUS_CHOICES = [
        ('initiated', 'Initiated'),
        ('processing', 'Processing'),
        ('success', 'Success'),
        ('failed', 'Failed'),
        ('timeout', 'Timeout'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(PaymentOrder, on_delete=models.CASCADE, related_name='transactions')
    
    # Transaction details
    transaction_id = models.CharField(max_length=100, unique=True)
    gateway_transaction_id = models.CharField(max_length=100, blank=True, null=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='initiated')
    
    # Payment method details
    payment_method = models.CharField(max_length=20)
    card_last4 = models.CharField(max_length=4, blank=True, null=True)
    bank_name = models.CharField(max_length=100, blank=True, null=True)
    upi_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Response data
    gateway_response = models.JSONField(default=dict, blank=True)
    error_code = models.CharField(max_length=50, blank=True, null=True)
    error_message = models.TextField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = self.generate_transaction_id()
        super().save(*args, **kwargs)
    
    def generate_transaction_id(self):
        """Generate unique transaction ID"""
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        random_suffix = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
        return f"TXN_{timestamp}_{random_suffix}"
    
    def __str__(self):
        return f"Transaction {self.transaction_id} - {self.status}"

class WebhookLog(models.Model):
    """Log of webhook calls from payment gateway"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(PaymentOrder, on_delete=models.CASCADE, related_name='webhook_logs', null=True, blank=True)
    
    # Webhook details
    event_type = models.CharField(max_length=50)
    payload = models.JSONField()
    signature = models.CharField(max_length=200, blank=True, null=True)
    
    # Processing status
    processed = models.BooleanField(default=False)
    processing_error = models.TextField(blank=True, null=True)
    
    # Timestamps
    received_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        ordering = ['-received_at']
    
    def __str__(self):
        return f"Webhook {self.event_type} - {self.received_at}"

class PaymentGatewayConfig(models.Model):
    """Configuration for sandbox payment gateway"""
    
    # Gateway settings
    gateway_name = models.CharField(max_length=50, default='DONAURA_SANDBOX')
    api_key = models.CharField(max_length=100, default='test_api_key_12345')
    secret_key = models.CharField(max_length=100, default='test_secret_key_67890')
    webhook_secret = models.CharField(max_length=100, default='webhook_secret_abcdef')
    
    # URLs
    gateway_url = models.URLField(default='https://sandbox.donaura.com/payment')
    webhook_url = models.URLField(default='http://localhost:8000/api/payment/webhook/')
    
    # Settings
    is_sandbox = models.BooleanField(default=True)
    auto_capture = models.BooleanField(default=True)
    currency = models.CharField(max_length=3, default='INR')
    
    # Success rates for simulation
    success_rate = models.IntegerField(default=80)  # 80% success rate
    failure_rate = models.IntegerField(default=15)  # 15% failure rate
    pending_rate = models.IntegerField(default=5)   # 5% pending rate
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Payment Gateway Config"
        verbose_name_plural = "Payment Gateway Configs"
    
    def __str__(self):
        return f"{self.gateway_name} ({'Sandbox' if self.is_sandbox else 'Live'})"