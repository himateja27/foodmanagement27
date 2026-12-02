from django.core.management.base import BaseCommand

from django.contrib.auth import get_user_model

from ai_agent.vector_store import rebuild_food_index
from products.models import Food
from restaurants.models import Restaurant

FOODS = [
    ('Chicken Biryani', 'Fragrant basmati rice layered with tender chicken, saffron and aromatic spices.', 'Biryani', 'NON_VEG', 249, 4.8, 30, 'https://images.unsplash.com/photo-1563379926898-05f4575a45d8?auto=format&fit=crop&w=900&q=85', ['Basmati rice', 'Chicken', 'Saffron', 'Fried onion', 'Mint']),
    ('Veg Biryani', 'Garden vegetables and long-grain rice slow-cooked with whole spices.', 'Biryani', 'VEG', 199, 4.5, 25, 'https://images.unsplash.com/photo-1642821373181-696a54913e93?auto=format&fit=crop&w=900&q=85', ['Basmati rice', 'Seasonal vegetables', 'Yogurt', 'Mint', 'Spices']),
    ('Paneer Butter Masala', 'Creamy tomato and cashew gravy with soft paneer cubes and butter.', 'North Indian', 'VEG', 229, 4.7, 25, 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=900&q=85', ['Paneer', 'Tomato', 'Cashew', 'Butter', 'Cream']),
    ('Chicken 65', 'Crispy, spicy chicken bites tossed with curry leaves and chillies.', 'Starters', 'NON_VEG', 219, 4.6, 20, 'https://images.unsplash.com/photo-1610057099431-d73a1c9d2f2f?auto=format&fit=crop&w=900&q=85', ['Chicken', 'Yogurt', 'Red chilli', 'Curry leaves', 'Ginger']),
    ('Masala Dosa', 'Crisp golden dosa filled with spiced potato, served with chutneys.', 'South Indian', 'VEG', 129, 4.8, 18, 'https://images.unsplash.com/photo-1668236543090-82eba5ee5976?auto=format&fit=crop&w=900&q=85', ['Rice batter', 'Potato', 'Mustard seeds', 'Coconut chutney', 'Sambar']),
    ('Chicken Pizza', 'Stone-baked pizza with smoky chicken, peppers, onion and mozzarella.', 'Pizza', 'NON_VEG', 329, 4.7, 35, 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&w=900&q=85', ['Pizza dough', 'Chicken', 'Mozzarella', 'Bell pepper', 'Tomato sauce']),
    ('Veg Burger', 'Crunchy vegetable patty, fresh salad and house sauce in a brioche bun.', 'Burgers', 'VEG', 149, 4.4, 22, 'https://images.unsplash.com/photo-1520072959219-c595dc870360?auto=format&fit=crop&w=900&q=85', ['Brioche bun', 'Vegetable patty', 'Lettuce', 'Tomato', 'House sauce']),
    ('French Fries', 'Golden fries tossed in a bold peri peri seasoning and served hot.', 'Snacks', 'VEG', 99, 4.3, 15, 'https://images.unsplash.com/photo-1630384060421-cb20d0e0649d?auto=format&fit=crop&w=900&q=85', ['Potato', 'Peri peri spice', 'Salt', 'Herbs']),
    ('Butter Naan', 'Soft tandoor-baked naan finished with butter and coriander.', 'North Indian', 'VEG', 55, 4.6, 12, 'https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=900&q=85', ['Refined flour', 'Yogurt', 'Butter', 'Coriander']),
    ('Chicken Fried Rice', 'Wok-tossed rice with chicken, vegetables and savoury soy sauce.', 'Chinese', 'NON_VEG', 189, 4.5, 24, 'https://images.unsplash.com/photo-1603133872878-684f208fb84b?auto=format&fit=crop&w=900&q=85', ['Rice', 'Chicken', 'Egg', 'Vegetables', 'Soy sauce']),
    ('Chocolate Lava Cake', 'Warm dark chocolate cake with a flowing molten centre.', 'Desserts', 'VEG', 159, 4.9, 15, 'https://images.unsplash.com/photo-1624353365286-3f8d62daad51?auto=format&fit=crop&w=900&q=85', ['Dark chocolate', 'Butter', 'Flour', 'Egg', 'Cocoa']),
    ('Mango Lassi', 'Chilled yogurt blended with ripe mango and a touch of cardamom.', 'Beverages', 'VEG', 89, 4.7, 10, 'https://images.unsplash.com/photo-1551024709-8f23befc6f87?auto=format&fit=crop&w=900&q=85', ['Mango', 'Yogurt', 'Milk', 'Cardamom', 'Honey']),
]


class Command(BaseCommand):
    help = 'Idempotently seed the FoodHub menu.'

    def handle(self, *args, **options):
        owner, _ = get_user_model().objects.get_or_create(email='restaurant@foodhub.local', defaults={'username': 'restaurant-foodhub', 'full_name': 'FoodHub Restaurant Owner', 'mobile': '9000000001', 'role': 'RESTAURANT_OWNER', 'is_active': False, 'password': '!'})
        restaurant, _ = Restaurant.objects.get_or_create(slug='foodhub-kitchen', defaults={'owner': owner, 'name': 'FoodHub Kitchen', 'description': 'FoodHub demo kitchen', 'address': 'Bengaluru, India', 'pincode': '560001'})
        created = 0
        for name, description, category, food_type, price, rating, preparation_time, image, ingredients in FOODS:
            _, was_created = Food.objects.update_or_create(name=name, defaults={'restaurant': restaurant, 'description': description, 'category': category, 'food_type': food_type, 'price': price, 'rating': rating, 'preparation_time': preparation_time, 'image': image, 'ingredients': ingredients, 'is_available': True})
            created += int(was_created)
        rebuild_food_index()
        self.stdout.write(self.style.SUCCESS(f'Food seed and vector index complete. {created} created; {len(FOODS) - created} updated.'))
