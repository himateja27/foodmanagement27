from django.urls import path

from .consumers import DeliveryConsumer, NotificationConsumer, OrderConsumer, SupportConsumer

websocket_urlpatterns = [
    path('ws/orders/<int:order_id>/', OrderConsumer.as_asgi()),
    path('ws/delivery/<int:order_id>/', DeliveryConsumer.as_asgi()),
    path('ws/notifications/', NotificationConsumer.as_asgi()),
    path('ws/support/<int:conversation_id>/', SupportConsumer.as_asgi()),
]
