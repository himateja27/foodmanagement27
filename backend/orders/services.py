import secrets

from django.db import transaction
from rest_framework.exceptions import ValidationError

from cart.models import CartItem
from cart.services import cart_summary
from realtime.events import notify_user, publish_order_event
from .models import Order, OrderItem


def create_order(user, validated_data):
    with transaction.atomic():
        locked_items = list(CartItem.objects.select_for_update().filter(cart__user=user).select_related('food'))
        summary = cart_summary(user)
        if not summary['items']:
            raise ValidationError({'cart': 'Cannot place an order with an empty cart.'})
        items = locked_items
        restaurant_ids = {item.food.restaurant_id for item in items}
        if len(restaurant_ids) != 1:
            raise ValidationError({'cart': 'A single order must contain food from one restaurant.'})
        restaurant = items[0].food.restaurant
        for item in items:
            item.food.refresh_from_db(fields=['is_available', 'price'])
            if not item.food.is_available:
                raise ValidationError({'cart': f'{item.food.name} is no longer available.'})
        summary = cart_summary(user)
        order = Order.objects.create(
            user=user,
            restaurant=restaurant,
            order_number=f"FH{secrets.token_hex(5).upper()}",
            customer_name=validated_data['customer_name'],
            delivery_address=validated_data['delivery_address'],
            mobile_number=validated_data['mobile_number'],
            pincode=validated_data['pincode'],
            payment_method=validated_data['payment_method'],
            subtotal=summary['subtotal'],
            delivery_charge=summary['delivery'],
            total_amount=summary['total'],
        )
        OrderItem.objects.bulk_create([
            OrderItem(order=order, food=item.food, quantity=item.quantity, price_at_purchase=item.food.price)
            for item in summary['items']
        ])
        locked_items[0].cart.items.all().delete()
        notify_user(user, 'order_placed', 'Order placed', f'Order #{order.order_number} was placed successfully.', {'order_id': order.id, 'status': order.status})
        notify_user(restaurant.owner, 'restaurant_order', 'New order received', f'Order #{order.order_number} is waiting for action.', {'order_id': order.id, 'status': order.status})
        publish_order_event(order)
        return order
