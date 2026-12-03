from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import (
    UserProfile, Campaign, Donation, Receipt, 
    SocialPost, PostLike, FAQ
)

# Inline admin for UserProfile
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'  # Specify which ForeignKey to use

# Extend User admin to include profile
class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'profile__role')
    
    def get_role(self, obj):
        return obj.profile.role if hasattr(obj, 'profile') else 'No Profile'
    get_role.short_description = 'Role'

# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone_number', 'created_at')
    list_filter = ('role', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone_number')

@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('title', 'creator', 'category', 'goal_amount', 'raised_amount', 'progress_percentage', 'status', 'created_at')
    list_filter = ('category', 'status', 'created_at')
    search_fields = ('title', 'description', 'creator__username')
    readonly_fields = ('id', 'progress_percentage', 'is_completed', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'category', 'creator')
        }),
        ('Financial Details', {
            'fields': ('goal_amount', 'raised_amount', 'status')
        }),
        ('Media & Location', {
            'fields': ('image_url', 'location')
        }),
        ('Dates', {
            'fields': ('start_date', 'end_date')
        }),
        ('Metadata', {
            'fields': ('id', 'progress_percentage', 'is_completed', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('donor_name', 'campaign', 'amount', 'payment_status', 'is_anonymous', 'created_at')
    list_filter = ('payment_status', 'is_anonymous', 'created_at', 'campaign__category')
    search_fields = ('donor_name', 'donor_email', 'campaign__title', 'transaction_id')
    readonly_fields = ('id', 'created_at', 'updated_at')
    
    fieldsets = (
        ('Donation Details', {
            'fields': ('donor', 'campaign', 'amount', 'message', 'is_anonymous')
        }),
        ('Donor Information', {
            'fields': ('donor_name', 'donor_email', 'donor_phone')
        }),
        ('Payment Details', {
            'fields': ('payment_status', 'payment_method', 'transaction_id')
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    list_display = ('receipt_number', 'donation', 'issued_date', 'financial_year', 'section_80g_eligible')
    list_filter = ('section_80g_eligible', 'financial_year', 'issued_date')
    search_fields = ('receipt_number', 'donation__donor_name', 'donation__campaign__title')
    readonly_fields = ('id', 'receipt_number', 'issued_date')

@admin.register(SocialPost)
class SocialPostAdmin(admin.ModelAdmin):
    list_display = ('author', 'post_type', 'content_preview', 'campaign', 'likes_count', 'created_at')
    list_filter = ('post_type', 'created_at')
    search_fields = ('author__username', 'content', 'campaign__title')
    readonly_fields = ('id', 'likes_count', 'created_at', 'updated_at')
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content Preview'

@admin.register(PostLike)
class PostLikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'post__content')

@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ('question_preview', 'category', 'is_active', 'order')
    list_filter = ('category', 'is_active')
    search_fields = ('question', 'answer', 'category')
    list_editable = ('is_active', 'order')
    
    def question_preview(self, obj):
        return obj.question[:100] + '...' if len(obj.question) > 100 else obj.question
    question_preview.short_description = 'Question'

# Customize admin site headers
admin.site.site_header = 'DONAURA Administration'
admin.site.site_title = 'DONAURA Admin'
admin.site.index_title = 'Welcome to DONAURA Administration'
