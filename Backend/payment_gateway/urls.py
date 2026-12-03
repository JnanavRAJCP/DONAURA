"""
Payment Gateway URLs for DONAURA Sandbox Payment System
"""

from django.urls import path
from . import views

urlpatterns = [
    # Campaign endpoints for payment
    path('campaigns/', views.list_campaigns_for_payment, name='payment_campaigns_list'),
    path('campaigns/<uuid:campaign_id>/', views.get_campaign_details, name='payment_campaign_details'),
    
    # Payment order management
    path('orders/create/', views.create_payment_order, name='create_payment_order'),
    path('orders/<str:order_id>/', views.get_payment_order, name='get_payment_order'),
    path('orders/<str:order_id>/status/', views.get_payment_status, name='get_payment_status'),
    
    # Razorpay integration
    path('razorpay/create-order/', views.create_razorpay_order, name='create_razorpay_order'),
    path('razorpay/verify-payment/', views.verify_razorpay_payment, name='verify_razorpay_payment'),
    
    # Payment processing (legacy)
    path('initiate/', views.initiate_payment, name='initiate_payment'),
    path('status/<str:order_id>/', views.get_payment_status, name='payment_status'),
    
    # Webhook endpoint
    path('webhook/', views.payment_webhook, name='payment_webhook'),
    
    # User payment history
    path('history/', views.get_user_payment_history, name='payment_history'),
]