from decimal import Decimal, InvalidOperation

from cart.services import add_food, cart_summary
from orders.models import Order
from products.models import Food
from products.services import filter_foods

from .vector_store import semantic_food_search


def food_data(food):
    return {'id': food.id, 'name': food.name, 'price': str(food.price), 'rating': str(food.rating), 'food_type': food.food_type, 'availability': food.is_available, 'image': food.image}


class AITools:
    def __init__(self, user):
        self.user = user if getattr(user, 'is_authenticated', False) else None

    def search_food(self, food_name='', category='', food_type='', max_price=None, minimum_rating=None):
        params = {'search': food_name, 'category': category, 'food_type': food_type, 'max_price': max_price, 'min_rating': minimum_rating}
        return [food_data(food) for food in filter_foods(params)[:8]]

    def recommend_food(self, preferences='', budget=None, food_type='', category='', minimum_rating=None):
        try:
            max_price = Decimal(str(budget)) if budget not in (None, '') else None
        except (InvalidOperation, ValueError):
            max_price = None
        normalized_type = {'veg': 'VEG', 'vegetarian': 'VEG', 'non-veg': 'NON_VEG', 'non vegetarian': 'NON_VEG'}.get(food_type.lower(), food_type.upper())
        query = ' '.join(part for part in [preferences, category, 'vegetarian' if normalized_type == 'VEG' else 'non vegetarian'] if part)
        foods = semantic_food_search(query, category=category or None, food_type=normalized_type or None, max_price=max_price)
        if minimum_rating not in (None, ''):
            foods = [food for food in foods if food.rating >= Decimal(str(minimum_rating))]
        return [food_data(food) for food in foods[:6]]

    def get_food_details(self, food_id):
        food = Food.objects.filter(pk=food_id, is_available=True).first()
        if not food:
            return {'error': 'Food not found or unavailable.'}
        return {**food_data(food), 'description': food.description, 'category': food.category, 'preparation_time': food.preparation_time, 'ingredients': food.ingredients}

    def add_to_cart(self, food_id, quantity=1):
        if not self.user:
            return {'authentication_required': True, 'message': 'Log in to add food to your cart.'}
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return {'error': 'Quantity must be a whole number from 1 to 20.'}
        if quantity < 1 or quantity > 20:
            return {'error': 'Quantity must be from 1 to 20.'}
        food = Food.objects.filter(pk=food_id, is_available=True).first()
        if not food:
            return {'error': 'Food is unavailable or does not exist.'}
        return {'confirmation_required': True, 'action': {'tool': 'add_to_cart', 'food_id': food.id, 'quantity': quantity}, 'food': food_data(food), 'quantity': quantity}

    def confirm_add_to_cart(self, action):
        if not self.user:
            return {'authentication_required': True}
        return self.get_serialized_cart(add_food(self.user, int(action['food_id']), int(action['quantity'])))

    def get_serialized_cart(self, summary):
        return {'items': [{'id': item.id, 'food': food_data(item.food), 'quantity': item.quantity} for item in summary['items']], 'item_count': summary['item_count'], 'subtotal': str(summary['subtotal']), 'delivery': str(summary['delivery']), 'total': str(summary['total'])}

    def get_cart_summary(self):
        if not self.user:
            return {'authentication_required': True, 'message': 'Log in to view your cart.'}
        return self.get_serialized_cart(cart_summary(self.user))

    def get_order_history(self):
        if not self.user:
            return {'authentication_required': True, 'message': 'Log in to view your orders.'}
        return [{'id': order.id, 'order_number': order.order_number, 'status': order.status, 'total': str(order.total_amount), 'created_at': order.created_at.isoformat()} for order in Order.objects.filter(user=self.user)[:10]]

    def get_order_status(self, order_id=None):
        if not self.user:
            return {'authentication_required': True, 'message': 'Log in to view order status.'}
        order = Order.objects.filter(user=self.user).order_by('-created_at')
        order = order.filter(pk=order_id).first() if order_id else order.first()
        return {'order_number': order.order_number, 'status': order.status, 'updated_at': order.updated_at.isoformat()} if order else {'error': 'No order found.'}
