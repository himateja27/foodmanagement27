from rest_framework import serializers

from products.serializers import FoodSerializer

from .models import Order, OrderItem
from .services import create_order


class OrderItemSerializer(serializers.ModelSerializer):
    food = FoodSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = ('id', 'food', 'quantity', 'price_at_purchase')


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ('id', 'order_number', 'restaurant', 'customer_name', 'mobile_number', 'delivery_address', 'pincode', 'payment_method', 'status', 'subtotal', 'delivery_charge', 'total_amount', 'created_at', 'items')
        read_only_fields = ('id', 'order_number', 'restaurant', 'status', 'subtotal', 'delivery_charge', 'total_amount', 'created_at', 'items')

    def validate_customer_name(self, value):
        value = ' '.join(value.split())
        if len(value) < 3:
            raise serializers.ValidationError('Customer name must contain at least 3 characters.')
        return value

    def validate_mobile_number(self, value):
        if not value.isdigit() or len(value) != 10:
            raise serializers.ValidationError('Mobile number must contain exactly 10 digits.')
        return value

    def validate_delivery_address(self, value):
        value = ' '.join(value.split())
        if len(value) < 8:
            raise serializers.ValidationError('Delivery address must contain at least 8 characters.')
        return value

    def validate_pincode(self, value):
        if not value.isdigit() or len(value) != 6:
            raise serializers.ValidationError('Pincode must contain exactly 6 digits.')
        return value

    def create(self, validated_data):
        return create_order(self.context['request'].user, validated_data)
