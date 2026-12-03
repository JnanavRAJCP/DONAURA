"""
Script to fix all payment orders - remove fees and set net_amount = amount
"""
import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from payment_gateway.models import PaymentOrder
from decimal import Decimal

def fix_order_fees():
    """Fix all orders to have no fees"""
    
    print("="*60)
    print("FIXING ALL PAYMENT ORDERS")
    print("="*60)
    
    # Get all orders
    all_orders = PaymentOrder.objects.all()
    print(f"\nTotal orders: {all_orders.count()}")
    
    # Find orders with fees
    orders_with_fees = PaymentOrder.objects.filter(
        transaction_fee__gt=Decimal('0.00')
    )
    
    print(f"Orders with fees: {orders_with_fees.count()}")
    
    if orders_with_fees.count() == 0:
        print("\n✅ No orders with fees found. All good!")
        return
    
    print("\n" + "-"*60)
    print("FIXING ORDERS:")
    print("-"*60)
    
    fixed_count = 0
    for order in orders_with_fees:
        old_fee = order.transaction_fee
        old_net = order.net_amount
        
        # Fix the order
        order.transaction_fee = Decimal('0.00')
        order.net_amount = order.amount
        order.save()
        
        fixed_count += 1
        print(f"\n{fixed_count}. Order: {order.order_id}")
        print(f"   Amount: ₹{order.amount}")
        print(f"   Old Fee: ₹{old_fee} → New Fee: ₹{order.transaction_fee}")
        print(f"   Old Net: ₹{old_net} → New Net: ₹{order.net_amount}")
        print(f"   ✅ Fixed!")
    
    print("\n" + "="*60)
    print(f"✅ FIXED {fixed_count} ORDER(S)")
    print("="*60)
    
    # Verify
    remaining_fees = PaymentOrder.objects.filter(
        transaction_fee__gt=Decimal('0.00')
    ).count()
    
    if remaining_fees == 0:
        print("\n✅ All orders now have zero fees!")
    else:
        print(f"\n⚠️  Still {remaining_fees} orders with fees")

if __name__ == '__main__':
    fix_order_fees()
