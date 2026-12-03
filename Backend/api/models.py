from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid

class UserProfile(models.Model):
    """Extended user profile with additional fields"""
    ROLE_CHOICES = [
        ('User', 'Donor'),
        ('NGO', 'NGO/Beneficiary'),
        ('Benificiary', 'NGO/Beneficiary'),  # Keep for backward compatibility
        ('Admin', 'Administrator'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('pending', 'Pending Verification'),
        ('suspended', 'Suspended'),
        ('rejected', 'Rejected'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='User')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    profile_picture = models.URLField(blank=True, null=True)
    
    # Verification fields for NGOs
    organization_name = models.CharField(max_length=200, blank=True, null=True)
    registration_number = models.CharField(max_length=100, blank=True, null=True)
    verification_documents = models.TextField(blank=True, null=True)  # JSON field for document URLs/paths
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_profiles')
    verified_at = models.DateTimeField(null=True, blank=True)
    
    # Enhanced verification fields
    website_url = models.URLField(blank=True, null=True)
    verification_score = models.IntegerField(default=0)  # 0-100 credibility score
    verification_notes = models.TextField(blank=True, null=True)  # Admin notes
    rejection_reason = models.TextField(blank=True, null=True)  # Reason for rejection
    document_count = models.IntegerField(default=0)  # Number of uploaded documents
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    @property
    def is_verified_ngo(self):
        return (self.role in ['NGO', 'Benificiary']) and self.status == 'active'
    
    @property
    def can_create_campaigns(self):
        return (self.role == 'Admin') or ((self.role in ['NGO', 'Benificiary']) and self.status == 'active')
    
    def __str__(self):
        return f"{self.user.username} - {self.role}"


class VerificationDocument(models.Model):
    """Model to store individual verification documents"""
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='documents')
    document_name = models.CharField(max_length=255)
    document_file = models.FileField(upload_to='verification_documents/')
    document_type = models.CharField(max_length=50, default='pdf')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file_size = models.IntegerField(default=0)  # Size in bytes
    
    class Meta:
        unique_together = ['profile', 'document_name']
    
    def __str__(self):
        return f"{self.profile.organization_name} - {self.document_name}"

class Campaign(models.Model):
    """Donation campaigns created by NGOs"""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('paused', 'Paused'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    CATEGORY_CHOICES = [
        ('education', 'Education'),
        ('healthcare', 'Healthcare'),
        ('food', 'Food & Nutrition'),
        ('environment', 'Environment'),
        ('disaster', 'Disaster Relief'),
        ('sports', 'Sports'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    goal_amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('1.00'))])
    raised_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Campaign creator (NGO/Beneficiary)
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_campaigns')
    
    # Campaign details
    image_url = models.URLField(blank=True, null=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField(blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
    
    @property
    def progress_percentage(self):
        if self.goal_amount > 0:
            return min(100, (self.raised_amount / self.goal_amount) * 100)
        return 0
    
    @property
    def is_completed(self):
        return self.raised_amount >= self.goal_amount

class Donation(models.Model):
    """Individual donations made by users"""
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    donor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='donations')
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='donations')
    amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('1.00'))])
    
    # Payment details
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Donor details (for receipt)
    donor_name = models.CharField(max_length=100)
    donor_email = models.EmailField()
    donor_phone = models.CharField(max_length=15, blank=True, null=True)
    
    # Optional message from donor
    message = models.TextField(blank=True, null=True)
    
    # Anonymous donation option
    is_anonymous = models.BooleanField(default=False)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.donor_name} - ₹{self.amount} to {self.campaign.title}"

class Receipt(models.Model):
    """Tax receipts for donations"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    donation = models.OneToOneField(Donation, on_delete=models.CASCADE, related_name='receipt')
    receipt_number = models.CharField(max_length=50, unique=True)
    
    # Receipt details
    issued_date = models.DateTimeField(auto_now_add=True)
    financial_year = models.CharField(max_length=10)  # e.g., "2024-25"
    
    # Tax exemption details
    section_80g_eligible = models.BooleanField(default=True)
    exemption_percentage = models.IntegerField(default=50, validators=[MinValueValidator(0), MaxValueValidator(100)])
    
    def __str__(self):
        return f"Receipt {self.receipt_number} - {self.donation.donor_name}"
    
    def save(self, *args, **kwargs):
        if not self.receipt_number:
            # Generate receipt number: RCP + year + sequential number
            from datetime import datetime
            year = datetime.now().year
            count = Receipt.objects.filter(receipt_number__startswith=f'RCP{year}').count() + 1
            self.receipt_number = f'RCP{year}{count:06d}'
        
        if not self.financial_year:
            # Calculate financial year (April to March)
            from datetime import datetime
            now = datetime.now()
            if now.month >= 4:  # April onwards
                self.financial_year = f"{now.year}-{str(now.year + 1)[2:]}"
            else:  # January to March
                self.financial_year = f"{now.year - 1}-{str(now.year)[2:]}"
        
        super().save(*args, **kwargs)

class SocialPost(models.Model):
    """Social feed posts for donations and campaign updates"""
    POST_TYPES = [
        ('donation', 'Donation'),
        ('campaign', 'Campaign Update'),
        ('milestone', 'Milestone'),
        ('story', 'Success Story'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='social_posts')
    post_type = models.CharField(max_length=20, choices=POST_TYPES)
    content = models.TextField()
    
    # Related objects
    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, blank=True, null=True, related_name='social_posts')
    donation = models.ForeignKey(Donation, on_delete=models.CASCADE, blank=True, null=True, related_name='social_posts')
    
    # Privacy
    is_anonymous = models.BooleanField(default=False)
    
    # Media
    image_url = models.URLField(blank=True, null=True)
    
    # Engagement
    likes_count = models.PositiveIntegerField(default=0)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.author.username} - {self.post_type} - {self.created_at.strftime('%Y-%m-%d')}"

class PostLike(models.Model):
    """Likes on social posts"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(SocialPost, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'post')
    
    def __str__(self):
        return f"{self.user.username} likes {self.post.id}"

class Comment(models.Model):
    """Comments on social posts"""
    post = models.ForeignKey(SocialPost, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField(max_length=1000)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.id}"

class CommentLike(models.Model):
    """Likes on comments"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name='likes')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'comment')
    
    def __str__(self):
        return f"{self.user.username} likes comment {self.comment.id}"

class PasswordResetToken(models.Model):
    """Password reset tokens"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    
    def is_valid(self):
        from django.utils import timezone
        return not self.used and timezone.now() < self.expires_at
    
    def __str__(self):
        return f"Reset token for {self.user.email}"

class FAQ(models.Model):
    """Frequently Asked Questions"""
    question = models.CharField(max_length=500)
    answer = models.TextField()
    category = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['order', 'question']
    
    def __str__(self):
        return self.question
class EmailOTP(models.Model):
    """Store email OTPs for verification"""
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20, default='registration')  # registration, password_reset, etc.
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def is_valid(self):
        """Check if OTP is still valid"""
        from django.utils import timezone
        return not self.is_used and timezone.now() < self.expires_at
    
    def __str__(self):
        return f"OTP for {self.email} - {self.otp}"