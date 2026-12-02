from django.urls import reverse
from rest_framework.test import APITestCase

from django.contrib.auth import get_user_model
from restaurants.models import Restaurant
from .models import Food


class FoodAPITests(APITestCase):
    def setUp(self):
        owner = get_user_model().objects.create_user(username='owner@example.com', email='owner@example.com', full_name='Test Owner', mobile='9876543200', password='Secure#123', role='RESTAURANT_OWNER')
        self.restaurant = Restaurant.objects.create(owner=owner, name='Test Kitchen', slug='test-kitchen', address='24 Residency Road', pincode='560001')
        Food.objects.create(restaurant=self.restaurant, name='Veg Test', description='Fresh paneer bowl', category='Dinner', food_type='VEG', price='199.00', rating='4.8')
        Food.objects.create(restaurant=self.restaurant, name='Chicken Test', description='Spicy chicken bowl', category='Dinner', food_type='NON_VEG', price='249.00', rating='4.5')

    def test_search_filter_and_categories(self):
        response = self.client.get('/api/foods/search/', {'search': 'paneer', 'max_price': 200})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        vegetarian = self.client.get('/api/foods/vegetarian/')
        self.assertEqual(vegetarian.data['count'], 1)
        categories = self.client.get('/api/foods/categories/')
        self.assertIn('Dinner', categories.data['categories'])
