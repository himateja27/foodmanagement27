from http.cookies import SimpleCookie
from urllib.parse import urlparse

from channels.db import database_sync_to_async
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from rest_framework_simplejwt.tokens import RefreshToken


@database_sync_to_async
def user_from_refresh_token(raw_token):
    try:
        token = RefreshToken(raw_token)
        user_id = token.payload.get('user_id')
        return get_user_model().objects.filter(pk=user_id, is_active=True).first() or AnonymousUser()
    except Exception:
        return AnonymousUser()


class RefreshCookieAuthMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        scope = dict(scope)
        cookie = SimpleCookie()
        for name, value in scope.get('headers', []):
            if name == b'cookie':
                cookie.load(value.decode('latin1'))
        raw_token = cookie.get('foodhub_refresh')
        scope['user'] = await user_from_refresh_token(raw_token.value) if raw_token else AnonymousUser()
        return await self.app(scope, receive, send)


class OriginValidationMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope.get('type') == 'websocket':
            origin = dict(scope.get('headers', [])).get(b'origin', b'').decode()
            allowed_origins = {settings.FRONTEND_URL.rstrip('/'), *[value.rstrip('/') for value in getattr(settings, 'CORS_ALLOWED_ORIGINS', [])]}
            if not origin or origin.rstrip('/') not in allowed_origins:
                await send({'type': 'websocket.close', 'code': 4403})
                return
        return await self.app(scope, receive, send)


def RealtimeAuthMiddlewareStack(app):
    return OriginValidationMiddleware(RefreshCookieAuthMiddleware(app))
