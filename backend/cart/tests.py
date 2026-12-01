from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from products.models import Food


class CartAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='buyer@example.com', email='buyer@example.com', full_name='Test Buyer', mobile='9876543210', password='Secure#123')
        self.other = get_user_model().objects.create_user(username='other@example.com', email='other@example.com', full_name='Other Buyer', mobile='9876543211', password='Secure#123')
        self.food = Food.objects.create(name='Biryani', description='Rice', category='Biryani', food_type='NON_VEG', price='249.00', rating='4.8')
        self.client.force_authenticate(self.user)

    def test_cart_crud_and_owner_access(self):
        added = self.client.post('/api/cart/add/', {'food_id': self.food.id, 'quantity': 2}, format='json')
        self.assertEqual(added.status_code, 200)
        self.assertEqual(added.data['total'], '533.00')
        item_id = added.data['items'][0]['id']
        updated = self.client.patch(f'/api/cart/update/{item_id}/', {'quantity': 1}, format='json')
        self.assertEqual(updated.data['total'], '284.00')
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.delete(f'/api/cart/remove/{item_id}/').status_code, 404)
        self.assertEqual(self.client.get('/api/cart/').data['item_count'], 0)
