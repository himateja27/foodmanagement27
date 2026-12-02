from rest_framework import serializers

from .models import Food


class FoodManagementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Food
        fields = ('id', 'name', 'description', 'category', 'food_type', 'price', 'image', 'rating', 'preparation_time', 'ingredients', 'is_available')
        read_only_fields = ('id',)

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError('Price cannot be negative.')
        return value

    def validate_name(self, value):
        value = ' '.join(value.split())
        if len(value) < 3:
            raise serializers.ValidationError('Food name must contain at least 3 characters.')
        return value
