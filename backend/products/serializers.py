from rest_framework import serializers

from .models import Food


class FoodSerializer(serializers.ModelSerializer):
    type = serializers.SerializerMethodField()
    time = serializers.SerializerMethodField()

    class Meta:
        model = Food
        fields = ('id', 'name', 'description', 'category', 'food_type', 'type', 'price', 'image', 'rating', 'preparation_time', 'time', 'ingredients', 'is_available')
        read_only_fields = fields

    def get_type(self, obj):
        return 'veg' if obj.food_type == Food.FoodType.VEG else 'non-veg'

    def get_time(self, obj):
        return f'{obj.preparation_time} min'
