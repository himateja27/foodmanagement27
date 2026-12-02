from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Restaurant


class RestaurantAPITests(APITestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(username='owner@example.com', email='owner@example.com', full_name='Owner User', mobile='9876543210', password='Secure#123', role='RESTAURANT_OWNER')
        self.customer = get_user_model().objects.create_user(username='customer@example.com', email='customer@example.com', full_name='Customer User', mobile='9876543211', password='Secure#123')
        self.restaurant = Restaurant.objects.create(owner=self.owner, name='Owner Kitchen', slug='owner-kitchen', address='24 Residency Road', pincode='560001')

    def test_public_discovery_and_owner_scope(self):
        self.assertEqual(self.client.get('/api/restaurants/').status_code, 200)
        self.client.force_authenticate(self.owner)
        response = self.client.get('/api/restaurants/manage/')
        self.assertEqual(response.data[0]['id'], self.restaurant.id)

    def test_customer_cannot_create_or_update_restaurant(self):
        self.client.force_authenticate(self.customer)
        self.assertEqual(self.client.post('/api/restaurants/', {'name': 'No Access', 'address': '24 Residency Road', 'pincode': '560001'}, format='json').status_code, 403)
        self.assertEqual(self.client.patch(f'/api/restaurants/{self.restaurant.id}/', {'name': 'Changed'}, format='json').status_code, 403)
        self.assertEqual(self.client.post(f'/api/restaurants/{self.restaurant.id}/menu/', {'name': 'Hacked Dish', 'description': 'No', 'category': 'Dinner', 'food_type': 'VEG', 'price': '100.00'}, format='json').status_code, 403)

    def test_owner_can_create_and_update_menu_item(self):
        self.client.force_authenticate(self.owner)
        created = self.client.post(f'/api/restaurants/{self.restaurant.id}/menu/', {'name': 'Owner Dish', 'description': 'Fresh', 'category': 'Dinner', 'food_type': 'VEG', 'price': '149.00', 'ingredients': []}, format='json')
        self.assertEqual(created.status_code, 201)
        updated = self.client.patch(f"/api/restaurants/{self.restaurant.id}/menu/{created.data['id']}/", {'is_available': False}, format='json')
        self.assertEqual(updated.status_code, 200)
        self.assertFalse(updated.data['is_available'])
