from decimal import Decimal

from django.db import transaction
from rest_framework.exceptions import NotFound, ValidationError

from products.models import Food

from .models import Cart, CartItem

DELIVERY_FEE = Decimal('35.00')
FREE_DELIVERY_THRESHOLD = Decimal('499.00')
MAX_QUANTITY = 20


def get_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


def cart_summary(user):
    cart = get_user_cart(user)
    items = list(cart.items.select_related('food').order_by('id'))
    subtotal = sum((item.food.price * item.quantity for item in items), Decimal('0.00'))
    delivery = Decimal('0.00') if not subtotal or subtotal >= FREE_DELIVERY_THRESHOLD else DELIVERY_FEE
    return {'cart_id': cart.id, 'items': items, 'item_count': sum(item.quantity for item in items), 'subtotal': subtotal, 'delivery': delivery, 'total': subtotal + delivery}


def add_food(user, food_id, quantity):
    if not 1 <= quantity <= MAX_QUANTITY:
        raise ValidationError({'quantity': f'Quantity must be between 1 and {MAX_QUANTITY}.'})
    try:
        food = Food.objects.get(pk=food_id, is_available=True)
    except Food.DoesNotExist:
        raise NotFound('Food is unavailable or does not exist.')
    with transaction.atomic():
        cart = get_user_cart(user)
        existing_restaurant = cart.items.values_list('food__restaurant_id', flat=True).first()
        if existing_restaurant and existing_restaurant != food.restaurant_id:
            raise ValidationError({'cart': 'Your cart already contains food from another restaurant. Clear it before switching restaurants.'})
        item, created = CartItem.objects.select_for_update().get_or_create(cart=cart, food=food, defaults={'quantity': quantity})
        if not created:
            item.quantity = min(item.quantity + quantity, MAX_QUANTITY)
            item.save(update_fields=['quantity', 'updated_at'])
    return cart_summary(user)


def update_item(user, item_id, quantity):
    if quantity < 1 or quantity > MAX_QUANTITY:
        raise ValidationError({'quantity': f'Quantity must be between 1 and {MAX_QUANTITY}.'})
    try:
        item = CartItem.objects.select_related('food').get(pk=item_id, cart__user=user)
    except CartItem.DoesNotExist:
        raise NotFound('Cart item not found.')
    if not item.food.is_available:
        raise ValidationError({'food': 'This item is no longer available.'})
    item.quantity = quantity
    item.save(update_fields=['quantity', 'updated_at'])
    return cart_summary(user)


def remove_item(user, item_id):
    deleted, _ = CartItem.objects.filter(pk=item_id, cart__user=user).delete()
    if not deleted:
        raise NotFound('Cart item not found.')
    return cart_summary(user)


def clear_cart(user):
    CartItem.objects.filter(cart__user=user).delete()
    return cart_summary(user)
