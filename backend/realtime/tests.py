from asgiref.sync import async_to_sync
from channels.db import database_sync_to_async
from channels.layers import get_channel_layer
from channels.testing import WebsocketCommunicator
from django.contrib.auth import get_user_model
from django.test import TransactionTestCase
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from config.asgi import application
from orders.models import Order
from products.models import Food
from restaurants.models import Restaurant
from .models import Notification


class WebSocketTests(TransactionTestCase):
    def setUp(self):
        self.customer = get_user_model().objects.create_user(username='customer@example.com', email='customer@example.com', full_name='Socket Customer', mobile='9876543210', password='Secure#123')
        self.other = get_user_model().objects.create_user(username='other@example.com', email='other@example.com', full_name='Other Customer', mobile='9876543211', password='Secure#123')
        self.owner = get_user_model().objects.create_user(username='owner@example.com', email='owner@example.com', full_name='Socket Owner', mobile='9876543212', password='Secure#123', role='RESTAURANT_OWNER')
        self.restaurant = Restaurant.objects.create(owner=self.owner, name='Socket Kitchen', slug='socket-kitchen', address='24 Residency Road', pincode='560001')
        self.food = Food.objects.create(restaurant=self.restaurant, name='Socket Biryani', description='Rice', category='Biryani', food_type='VEG', price='199.00')
        self.order = Order.objects.create(user=self.customer, restaurant=self.restaurant, order_number='SOCKET1', customer_name='Socket Customer', delivery_address='24 Residency Road', mobile_number='9876543210', pincode='560001', payment_method='cash', subtotal='199.00', total_amount='234.00')

    def headers(self, user, origin='http://localhost:5173'):
        token = str(RefreshToken.for_user(user))
        return [(b'origin', origin.encode()), (b'cookie', f'foodhub_refresh={token}'.encode())]

    def test_owner_and_customer_connect_but_other_customer_is_rejected(self):
        customer_headers = self.headers(self.customer)
        owner_headers = self.headers(self.owner)
        other_headers = self.headers(self.other)

        async def scenario():
            customer = WebsocketCommunicator(application, f'/ws/orders/{self.order.id}/', headers=customer_headers)
            connected, _ = await customer.connect()
            self.assertTrue(connected)
            self.assertEqual((await customer.receive_json_from())['type'], 'connected')
            await customer.disconnect()

            owner = WebsocketCommunicator(application, f'/ws/orders/{self.order.id}/', headers=owner_headers)
            connected, _ = await owner.connect()
            self.assertTrue(connected)
            self.assertEqual((await owner.receive_json_from())['order_id'], self.order.id)
            await owner.disconnect()

            unauthorized = WebsocketCommunicator(application, f'/ws/orders/{self.order.id}/', headers=other_headers)
            connected, close_code = await unauthorized.connect()
            self.assertFalse(connected)
            self.assertEqual(close_code, 4403)
        async_to_sync(scenario)()

    def test_origin_auth_and_terminal_order_are_rejected(self):
        customer_headers = self.headers(self.customer)

        async def scenario():
            no_origin = WebsocketCommunicator(application, f'/ws/orders/{self.order.id}/', headers=[(b'cookie', customer_headers[1][1])])
            connected, close_code = await no_origin.connect()
            self.assertFalse(connected)
            self.assertEqual(close_code, 4403)

            anonymous = WebsocketCommunicator(application, f'/ws/orders/{self.order.id}/', headers=[(b'origin', b'http://localhost:5173')])
            connected, close_code = await anonymous.connect()
            self.assertFalse(connected)
            self.assertEqual(close_code, 4403)

            await database_sync_to_async(Order.objects.filter(pk=self.order.id).update)(status=Order.Status.DELIVERED)
            completed = WebsocketCommunicator(application, f'/ws/orders/{self.order.id}/', headers=customer_headers)
            connected, close_code = await completed.connect()
            self.assertFalse(connected)
            self.assertEqual(close_code, 4403)
        async_to_sync(scenario)()

    def test_private_notification_group_message_validation_and_disconnect_cleanup(self):
        customer_headers = self.headers(self.customer)

        async def scenario():
            socket = WebsocketCommunicator(application, '/ws/notifications/', headers=customer_headers)
            connected, _ = await socket.connect()
            self.assertTrue(connected)
            await socket.receive_json_from()
            await socket.send_json_to({'type': 'unknown'})
            self.assertEqual((await socket.receive_json_from())['code'], 'unsupported_message')

            await get_channel_layer().group_send(f'user_{self.customer.id}_notifications', {'type': 'realtime.event', 'payload': {'type': 'order_status', 'event_id': 'event-1', 'data': {'order_id': self.order.id}}})
            self.assertEqual((await socket.receive_json_from())['event_id'], 'event-1')
            await socket.disconnect()
        async_to_sync(scenario)()


class NotificationAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='notify@example.com', email='notify@example.com', full_name='Notify User', mobile='9876543230', password='Secure#123')
        self.other = get_user_model().objects.create_user(username='notify-other@example.com', email='notify-other@example.com', full_name='Other User', mobile='9876543231', password='Secure#123')
        self.notification = Notification.objects.create(user=self.user, event_type='order_status', title='Order updated', message='Preparing', data={'order_id': 1})

    def test_notifications_are_private_and_can_be_marked_read(self):
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.patch(f'/api/realtime/notifications/{self.notification.id}/read/', {}, format='json').status_code, 404)
        self.client.force_authenticate(self.user)
        response = self.client.get('/api/realtime/notifications/')
        self.assertEqual(response.data['count'], 1)
        read = self.client.patch(f'/api/realtime/notifications/{self.notification.id}/read/', {}, format='json')
        self.assertEqual(read.status_code, 200)
        self.assertTrue(read.data['is_read'])
