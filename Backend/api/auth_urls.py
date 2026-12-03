from django.urls import path
from .views import auth_status, register_user, login_user, logout_user, send_otp, verify_otp, login_with_otp, forgot_password, reset_password

urlpatterns = [
    path('auth-status/', auth_status, name='auth_status'),
    path('register/', register_user, name='register_user'),
    path('login/', login_user, name='login_user'),
    path('logout/', logout_user, name='logout_user'),
    
    # OTP endpoints
    path('send-otp/', send_otp, name='send_otp'),
    path('verify-otp/', verify_otp, name='verify_otp'),
    path('login-with-otp/', login_with_otp, name='login_with_otp'),
    
    # Password reset
    path('forgot-password/', forgot_password, name='forgot_password'),
    path('reset-password/', reset_password, name='reset_password'),
]
