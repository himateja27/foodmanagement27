from unittest.mock import patch

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from ai_agent.agent import FoodHubAgent
from ai_agent.models import AIConversation, AIMessage, VectorDocument
from ai_agent.vector_store import rebuild_food_index, semantic_food_search
from products.models import Food
from restaurants.models import Restaurant


class AIAgentAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='buyer@example.com', email='buyer@example.com', full_name='AI Buyer', mobile='9876543210', password='Secure#123')
        owner = get_user_model().objects.create_user(username='owner@example.com', email='owner@example.com', full_name='AI Owner', mobile='9876543211', password='Secure#123', role='RESTAURANT_OWNER')
        self.restaurant = Restaurant.objects.create(owner=owner, name='AI Kitchen', slug='ai-kitchen', address='24 Residency Road', pincode='560001')
        self.food = Food.objects.create(restaurant=self.restaurant, name='Chicken Biryani', description='Chicken rice', category='Biryani', food_type='NON_VEG', price='249.00', rating='4.8')

    @patch('ai_agent.services.FoodHubAgent.run')
    def test_public_recommendation_persists_history(self, agent_run):
        agent_run.return_value = {'message': 'Try chicken biryani.', 'recommendations': [], 'pending_action': {}}
        response = self.client.post('/api/ai/chat/', {'message': 'Suggest chicken food', 'session_key': 'public-session'}, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(AIMessage.objects.count(), 2)
        history = self.client.get(f"/api/ai/conversations/{response.data['conversation_id']}/", {'session_key': 'public-session'})
        self.assertEqual(len(history.data['messages']), 2)

    @patch('ai_agent.services.FoodHubAgent.run')
    def test_cart_action_requires_confirmation(self, agent_run):
        agent_run.return_value = {'message': 'Confirm adding one biryani?', 'recommendations': [], 'pending_action': {'tool': 'add_to_cart', 'food_id': self.food.id, 'quantity': 1}}
        self.client.force_authenticate(self.user)
        first = self.client.post('/api/ai/chat/', {'message': 'Add biryani'}, format='json')
        self.assertTrue(first.data['pending_action'])
        self.assertEqual(self.client.get('/api/cart/').data['item_count'], 0)
        confirmed = self.client.post('/api/ai/chat/', {'message': 'Yes, add it', 'conversation_id': first.data['conversation_id'], 'confirm_action': True}, format='json')
        self.assertIn('Added the confirmed food', confirmed.data['message']['content'])
        self.assertEqual(self.client.get('/api/cart/').data['item_count'], 1)

    def test_vector_rag_index_and_tool_schema(self):
        rebuild_food_index()
        self.assertEqual(VectorDocument.objects.filter(document_type='food').count(), 1)
        matches = semantic_food_search('spicy chicken biryani dinner')
        self.assertEqual(matches[0].name, 'Chicken Biryani')
        declarations = FoodHubAgent(user=None).declarations()[0].function_declarations
        self.assertEqual({declaration.name for declaration in declarations}, {'search_food', 'recommend_food', 'get_food_details', 'add_to_cart', 'get_cart_summary', 'get_order_status', 'get_order_history'})
