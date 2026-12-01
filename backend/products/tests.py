from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Food


class FoodAPITests(APITestCase):
    def setUp(self):
        Food.objects.create(name='Veg Test', description='Fresh paneer bowl', category='Dinner', food_type='VEG', price='199.00', rating='4.8')
        Food.objects.create(name='Chicken Test', description='Spicy chicken bowl', category='Dinner', food_type='NON_VEG', price='249.00', rating='4.5')

    def test_search_filter_and_categories(self):
        response = self.client.get('/api/foods/search/', {'search': 'paneer', 'max_price': 200})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 1)
        vegetarian = self.client.get('/api/foods/vegetarian/')
        self.assertEqual(vegetarian.data['count'], 1)
        categories = self.client.get('/api/foods/categories/')
        self.assertIn('Dinner', categories.data['categories'])
