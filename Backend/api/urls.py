from django.urls import path, include
from .views import (
    test_api, auth_status, register_user, login_user, logout_user,
    get_campaigns, get_campaign, create_campaign,
    create_donation, get_donations, get_donation_stats,
    dashboard_stats, get_social_posts, create_social_post,
    get_faqs, home_stats, get_pending_ngos, get_verification_stats,
    upload_ngo_documents, verify_ngo_simple, view_document, download_document
)

urlpatterns = [
    # Test endpoint
    path('test/', test_api, name='test_api'),
    
    # Authentication endpoints
    path('auth/status/', auth_status, name='auth_status'),
    path('auth/register/', register_user, name='register_user'),
    path('auth/login/', login_user, name='login_user'),
    path('auth/logout/', logout_user, name='logout_user'),
    path('auth/upload-documents/', upload_ngo_documents, name='upload_ngo_documents'),
    
    # Campaign endpoints
    path('campaigns/', get_campaigns, name='get_campaigns'),
    path('campaigns/<uuid:campaign_id>/', get_campaign, name='get_campaign'),
    path('campaigns/<uuid:campaign_id>/donations/', get_donations, name='get_campaign_donations'),
    path('campaigns/create/', create_campaign, name='create_campaign'),
    
    # Donation endpoints
    path('donations/', get_donations, name='get_donations'),
    path('donations/create/', create_donation, name='create_donation'),
    path('donations/stats/', get_donation_stats, name='get_donation_stats'),
    
    # Dashboard endpoints
    path('dashboard/stats/', dashboard_stats, name='dashboard_stats'),
    
    # Social feed endpoints
    path('social/', get_social_posts, name='get_social_posts'),
    path('social/create/', create_social_post, name='create_social_post'),
    
    # FAQ endpoints
    path('faqs/', get_faqs, name='get_faqs'),
    
    # Home page stats
    path('stats/', home_stats, name='home_stats'),
    
    # Admin endpoints
    path('admin/pending-ngos/', get_pending_ngos, name='get_pending_ngos'),
    path('admin/verification-stats/', get_verification_stats, name='get_verification_stats'),
    path('admin/verify-ngo-simple/<int:user_id>/', verify_ngo_simple, name='verify_ngo_simple'),
    path('admin/documents/<int:user_id>/<str:document_name>/', view_document, name='view_document'),
    path('admin/documents/<int:user_id>/<str:document_name>/download/', download_document, name='download_document'),
]