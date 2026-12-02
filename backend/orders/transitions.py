from django.db import transaction
from rest_framework.exceptions import PermissionDenied, ValidationError

from accounts.models import User
from realtime.events import notify_user, publish_order_event

from .models import Order

ALLOWED_TRANSITIONS = {
    Order.Status.PLACED: {Order.Status.ACCEPTED, Order.Status.REJECTED},
    Order.Status.CONFIRMED: {Order.Status.ACCEPTED, Order.Status.REJECTED},
    Order.Status.ACCEPTED: {Order.Status.PREPARING, Order.Status.CANCELLED},
    Order.Status.PREPARING: {Order.Status.READY_FOR_PICKUP},
    Order.Status.READY_FOR_PICKUP: {Order.Status.PICKED_UP},
    Order.Status.PICKED_UP: {Order.Status.OUT_FOR_DELIVERY},
    Order.Status.OUT_FOR_DELIVERY: {Order.Status.DELIVERED},
}

RESTAURANT_TARGETS = {
    Order.Status.ACCEPTED,
    Order.Status.REJECTED,
    Order.Status.PREPARING,
    Order.Status.READY_FOR_PICKUP,
}
DELIVERY_TARGETS = {Order.Status.PICKED_UP, Order.Status.OUT_FOR_DELIVERY, Order.Status.DELIVERED}


def transition_order(order_id, actor, target_status):
    if target_status not in Order.Status.values:
        raise ValidationError({'status': 'Unknown order status.'})
    with transaction.atomic():
        order = Order.objects.select_for_update().select_related('restaurant').get(pk=order_id)
        if target_status in RESTAURANT_TARGETS:
            if actor.role not in {User.Role.RESTAURANT_OWNER, User.Role.RESTAURANT_STAFF} or not order.restaurant.has_member(actor):
                raise PermissionDenied('You cannot manage this restaurant order.')
        elif target_status in DELIVERY_TARGETS:
            if actor.role != User.Role.ADMIN:
                raise PermissionDenied('Delivery transitions require an assigned delivery session.')
        elif actor.role != User.Role.ADMIN:
            raise PermissionDenied('Only an administrator can perform this transition.')

        allowed = ALLOWED_TRANSITIONS.get(order.status, set())
        if target_status not in allowed:
            raise ValidationError({'status': f'Cannot transition {order.status} to {target_status}.'})
        order.status = target_status
        order.save(update_fields=['status', 'updated_at'])
        notify_user(order.user, 'order_status', 'Order updated', f'Order #{order.order_number} is now {order.status.replace("_", " ").lower()}.', {'order_id': order.id, 'status': order.status})
        publish_order_event(order)
        return order
