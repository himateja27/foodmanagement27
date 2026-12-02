import os

from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django_asgi_application = get_asgi_application()

from realtime.middleware import RealtimeAuthMiddlewareStack
from .routing import websocket_urlpatterns

application = ProtocolTypeRouter({
    'http': django_asgi_application,
    'websocket': RealtimeAuthMiddlewareStack(URLRouter(websocket_urlpatterns)),
})
