from django.db import migrations
from django.utils.text import slugify


def assign_existing_records(apps, schema_editor):
    User = apps.get_model('accounts', 'User')
    Restaurant = apps.get_model('restaurants', 'Restaurant')
    Food = apps.get_model('products', 'Food')
    Order = apps.get_model('orders', 'Order')

    owner = User.objects.filter(role='RESTAURANT_OWNER').order_by('id').first()
    if owner is None:
        owner = User.objects.create(
            username='foodhub-system-restaurant',
            email='restaurant-system@foodhub.local',
            full_name='FoodHub System Restaurant Owner',
            mobile='9000000000',
            role='RESTAURANT_OWNER',
            is_active=False,
            password='!',
        )
    restaurant, _ = Restaurant.objects.get_or_create(
        slug='foodhub-kitchen',
        defaults={
            'owner': owner,
            'name': 'FoodHub Kitchen',
            'description': 'Default kitchen for the original FoodHub catalogue.',
            'address': 'Bengaluru, India',
            'pincode': '560001',
            'preparation_time': 25,
            'is_active': True,
        },
    )
    Food.objects.filter(restaurant__isnull=True).update(restaurant=restaurant)
    Order.objects.filter(restaurant__isnull=True).update(restaurant=restaurant)


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0002_user_role'),
        ('products', '0002_food_restaurant'),
        ('orders', '0002_order_restaurant'),
        ('restaurants', '0001_initial'),
    ]

    operations = [migrations.RunPython(assign_existing_records, migrations.RunPython.noop)]
