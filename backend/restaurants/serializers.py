from rest_framework import serializers

from .models import Restaurant


class RestaurantSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source='owner.full_name', read_only=True)

    class Meta:
        model = Restaurant
        fields = ('id', 'name', 'slug', 'description', 'address', 'pincode', 'latitude', 'longitude', 'preparation_time', 'image', 'owner_name', 'is_active')
        read_only_fields = ('id', 'slug', 'owner_name', 'is_active')

    def validate_name(self, value):
        value = ' '.join(value.split())
        if len(value) < 3:
            raise serializers.ValidationError('Restaurant name must contain at least 3 characters.')
        return value

    def validate_address(self, value):
        value = ' '.join(value.split())
        if len(value) < 8:
            raise serializers.ValidationError('Enter a complete restaurant address.')
        return value
