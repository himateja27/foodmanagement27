import json

from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .permissions import can_access_conversation, can_access_order, is_authenticated_user


class BaseRealtimeConsumer(AsyncJsonWebsocketConsumer):
    async def reject(self, code=4403):
        await self.close(code=code)

    async def receive_json(self, content, **kwargs):
        message_type = content.get('type')
        if message_type == 'ping':
            await self.send_json({'type': 'pong', 'request_id': content.get('request_id')})
            return
        await self.send_json({'type': 'error', 'code': 'unsupported_message'})

    async def realtime_event(self, event):
        await self.send_json(event['payload'])


class OrderConsumer(BaseRealtimeConsumer):
    async def connect(self):
        self.order_id = int(self.scope['url_route']['kwargs']['order_id'])
        user = self.scope.get('user')
        if not user.is_authenticated or not await can_access_order(user.id, self.order_id):
            return await self.reject()
        self.group_name = f'order_{self.order_id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_json({'type': 'connected', 'order_id': self.order_id})

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)


class DeliveryConsumer(OrderConsumer):
    pass


class NotificationConsumer(BaseRealtimeConsumer):
    async def connect(self):
        user = self.scope.get('user')
        if not user.is_authenticated or not await is_authenticated_user(user.id):
            return await self.reject()
        self.group_name = f'user_{user.id}_notifications'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_json({'type': 'connected'})

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)


class SupportConsumer(BaseRealtimeConsumer):
    async def connect(self):
        self.conversation_id = int(self.scope['url_route']['kwargs']['conversation_id'])
        user = self.scope.get('user')
        if not user.is_authenticated or not await can_access_conversation(user.id, self.conversation_id):
            return await self.reject()
        self.group_name = f'support_{self.conversation_id}'
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_json({'type': 'connected', 'conversation_id': self.conversation_id})

    async def disconnect(self, close_code):
        if hasattr(self, 'group_name'):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)
