from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from products.models import Food


class OrderAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='buyer@example.com', email='buyer@example.com', full_name='Test Buyer', mobile='9876543210', password='Secure#123')
        self.food = Food.objects.create(name='Biryani', description='Rice', category='Biryani', food_type='NON_VEG', price='249.00', rating='4.8')
        self.client.force_authenticate(self.user)
        self.client.post('/api/cart/add/', {'food_id': self.food.id, 'quantity': 2}, format='json')

    def test_order_creation_uses_database_prices_and_clears_cart(self):
        payload = {'customer_name': 'Test Buyer', 'mobile_number': '9876543210', 'delivery_address': '24 Residency Road', 'pincode': '560001', 'payment_method': 'cash'}
        response = self.client.post('/api/orders/', payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['total_amount'], '533.00')
        self.assertEqual(response.data['items'][0]['price_at_purchase'], '249.00')
        self.assertEqual(self.client.get('/api/cart/').data['item_count'], 0)
        self.assertEqual(self.client.get('/api/orders/').data['count'], 1)
        self.assertEqual(self.client.get(f"/api/orders/{response.data['id']}/status/").data['status'], 'PLACED')

    def test_empty_cart_cannot_checkout(self):
        self.client.delete('/api/cart/clear/')
        response = self.client.post('/api/orders/', {'customer_name': 'Test Buyer', 'mobile_number': '9876543210', 'delivery_address': '24 Residency Road', 'pincode': '560001', 'payment_method': 'cash'}, format='json')
        self.assertEqual(response.status_code, 400)
