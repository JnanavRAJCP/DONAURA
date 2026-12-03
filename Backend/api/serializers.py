from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from .models import (
    UserProfile, Campaign, Donation, Receipt, 
    SocialPost, PostLike, Comment, CommentLike, FAQ
)

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['role', 'phone_number', 'date_of_birth', 'address', 'profile_picture']

class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    full_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'full_name', 'date_joined', 'profile']
    
    def get_full_name(self):
        obj = self.instance
        return f"{obj.first_name} {obj.last_name}".strip() or obj.username

class UserRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    first_name = serializers.CharField(max_length=30, required=False, allow_blank=True)
    last_name = serializers.CharField(max_length=30, required=False, allow_blank=True)
    password = serializers.CharField(min_length=8, write_only=True)
    password_confirm = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES, default='User')
    phone_number = serializers.CharField(max_length=15, required=False, allow_blank=True)
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        
        if User.objects.filter(username=data['username']).exists():
            raise serializers.ValidationError("Username already exists")
        
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError("Email already exists")
        
        return data
    
    def create(self, validated_data):
        # Remove password_confirm from validated_data
        validated_data.pop('password_confirm')
        
        # Extract profile data
        role = validated_data.pop('role', 'User')
        phone_number = validated_data.pop('phone_number', '')
        
        # Security: Prevent admin registration through API
        if role == 'Admin':
            raise serializers.ValidationError("Admin accounts can only be created by existing administrators")
        
        # Create user
        user = User.objects.create_user(**validated_data)
        
        # Determine initial status based on role
        initial_status = 'pending' if role == 'Benificiary' else 'active'
        
        # Create or update profile
        profile, created = UserProfile.objects.get_or_create(
            user=user,
            defaults={
                'role': role,
                'status': initial_status,
                'phone_number': phone_number
            }
        )
        
        return user

class UserLoginSerializer(serializers.Serializer):
    username_or_email = serializers.CharField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, data):
        username_or_email = data.get('username_or_email')
        password = data.get('password')
        
        if not username_or_email or not password:
            raise serializers.ValidationError("Username/email and password are required")
        
        # Try to authenticate with username first
        user = authenticate(username=username_or_email, password=password)
        
        # If authentication failed and input looks like email, try to find user by email
        if user is None and '@' in username_or_email:
            try:
                user_obj = User.objects.get(email=username_or_email)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                user = None
        
        if user is None:
            raise serializers.ValidationError("Invalid username/email or password")
        
        if not user.is_active:
            raise serializers.ValidationError("User account is disabled")
        
        data['user'] = user
        return data

class CampaignSerializer(serializers.ModelSerializer):
    creator_name = serializers.CharField(source='creator.get_full_name', read_only=True)
    creator_username = serializers.CharField(source='creator.username', read_only=True)
    progress_percentage = serializers.ReadOnlyField()
    is_completed = serializers.ReadOnlyField()
    donations_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Campaign
        fields = [
            'id', 'title', 'description', 'category', 'goal_amount', 'raised_amount',
            'status', 'creator', 'creator_name', 'creator_username', 'image_url', 'location',
            'start_date', 'end_date', 'progress_percentage', 'is_completed',
            'donations_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'creator', 'raised_amount', 'created_at', 'updated_at']
    
    def get_donations_count(self, obj):
        return obj.donations.filter(payment_status='completed').count()

class DonationSerializer(serializers.ModelSerializer):
    campaign_title = serializers.CharField(source='campaign.title', read_only=True)
    
    class Meta:
        model = Donation
        fields = [
            'id', 'donor', 'campaign', 'campaign_title', 'amount', 'payment_status',
            'payment_method', 'transaction_id', 'donor_name', 'donor_email',
            'donor_phone', 'message', 'is_anonymous', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'donor', 'created_at', 'updated_at']

class ReceiptSerializer(serializers.ModelSerializer):
    donation_details = DonationSerializer(source='donation', read_only=True)
    
    class Meta:
        model = Receipt
        fields = [
            'id', 'receipt_number', 'issued_date', 'financial_year',
            'section_80g_eligible', 'exemption_percentage', 'donation_details'
        ]

class SocialPostSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()
    campaign_title = serializers.CharField(source='campaign.title', read_only=True)
    is_liked = serializers.SerializerMethodField()
    
    class Meta:
        model = SocialPost
        fields = [
            'id', 'author', 'author_name', 'post_type', 'content', 'campaign',
            'campaign_title', 'donation', 'image_url', 'likes_count',
            'is_liked', 'is_anonymous', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'author', 'likes_count', 'created_at', 'updated_at']
    
    def get_author_name(self, obj):
        """Return 'Anonymous Donor' if post is anonymous, otherwise return author's name"""
        if obj.is_anonymous:
            return 'Anonymous Donor'
        return obj.author.get_full_name() or obj.author.username
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return PostLike.objects.filter(user=request.user, post=obj).exists()
        return False

class CommentSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.get_full_name', read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    likes_count = serializers.SerializerMethodField()
    is_liked = serializers.SerializerMethodField()
    replies_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Comment
        fields = [
            'id', 'post', 'author', 'author_name', 'author_username', 'content', 
            'parent', 'likes_count', 'is_liked', 'replies_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
    
    def get_likes_count(self, obj):
        return obj.likes.count()
    
    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return CommentLike.objects.filter(user=request.user, comment=obj).exists()
        return False
    
    def get_replies_count(self, obj):
        return obj.replies.count()

class FAQSerializer(serializers.ModelSerializer):
    class Meta:
        model = FAQ
        fields = ['id', 'question', 'answer', 'category', 'is_active', 'order']