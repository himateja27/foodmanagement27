from channels.db import database_sync_to_async

from accounts.models import User
from ai_agent.models import AIConversation
from orders.models import Order


@database_sync_to_async
def can_access_order(user_id, order_id):
    user = User.objects.filter(pk=user_id, is_active=True).first()
    if not user:
        return False
    order = Order.objects.filter(pk=order_id).select_related('restaurant__owner').first()
    if not order or order.status in {Order.Status.CANCELLED, Order.Status.DELIVERED, Order.Status.REJECTED}:
        return False
    if user.role == User.Role.ADMIN or order.user_id == user.id:
        return True
    return user.role in {User.Role.RESTAURANT_OWNER, User.Role.RESTAURANT_STAFF} and order.restaurant.has_member(user)


@database_sync_to_async
def can_access_conversation(user_id, conversation_id):
    return AIConversation.objects.filter(pk=conversation_id, user_id=user_id).exists()


@database_sync_to_async
def is_authenticated_user(user_id):
    return User.objects.filter(pk=user_id, is_active=True).exists()
