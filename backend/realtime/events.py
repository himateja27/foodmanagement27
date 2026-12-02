from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction

from .models import Notification


def notify_user(user, event_type, title, message, data=None):
    def publish():
        notification = Notification.objects.create(user=user, event_type=event_type, title=title, message=message, data=data or {})
        async_to_sync(get_channel_layer().group_send)(
            f'user_{user.id}_notifications',
            {'type': 'realtime.event', 'payload': {'type': event_type, 'event_id': str(notification.id), 'title': title, 'message': message, 'data': notification.data, 'created_at': notification.created_at.isoformat()}},
        )
    transaction.on_commit(publish)


def publish_order_event(order):
    payload = {'type': 'order_status', 'event_id': f'order-{order.id}-{order.updated_at.timestamp()}', 'data': {'order_id': order.id, 'order_number': order.order_number, 'status': order.status, 'updated_at': order.updated_at.isoformat()}}
    def publish():
        async_to_sync(get_channel_layer().group_send)(f'order_{order.id}', {'type': 'realtime.event', 'payload': payload})
    transaction.on_commit(publish)
