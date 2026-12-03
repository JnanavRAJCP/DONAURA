from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('profile/', views.get_user_profile, name='profile'),
    path('auth-status/', views.check_auth_status, name='auth-status'),
    
    # NGO Verification endpoints
    path('admin/pending-ngos/', views.get_pending_ngos, name='pending-ngos'),
    path('admin/verification-stats/', views.get_verification_stats, name='verification-stats'),
    path('admin/approve-ngo/<int:user_id>/', views.approve_ngo, name='approve-ngo'),
    path('admin/reject-ngo/<int:user_id>/', views.reject_ngo, name='reject-ngo'),
]