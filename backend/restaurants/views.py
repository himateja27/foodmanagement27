from django.utils.text import slugify
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.models import User
from products.management_serializers import FoodManagementSerializer
from products.models import Food

from .models import Restaurant
from .permissions import CanManageRestaurant
from .serializers import RestaurantSerializer


class RestaurantViewSet(viewsets.ModelViewSet):
    serializer_class = RestaurantSerializer

    def get_permissions(self):
        if self.action in {'list', 'retrieve'}:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), CanManageRestaurant()]

    def get_queryset(self):
        queryset = Restaurant.objects.filter(is_active=True)
        if self.action == 'manage':
            return Restaurant.objects.filter(owner=self.request.user) if self.request.user.role == User.Role.RESTAURANT_OWNER else Restaurant.objects.filter(staff=self.request.user)
        return queryset

    def perform_create(self, serializer):
        if self.request.user.role not in {User.Role.RESTAURANT_OWNER, User.Role.ADMIN}:
            self.permission_denied(self.request, message='Only restaurant owners can create restaurants.')
        name = serializer.validated_data['name']
        base_slug = slugify(name)
        slug = base_slug
        suffix = 1
        while Restaurant.objects.filter(slug=slug).exists():
            slug = f'{base_slug}-{suffix}'
            suffix += 1
        serializer.save(owner=self.request.user, slug=slug)

    @action(detail=False, methods=['get'])
    def manage(self, request):
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get', 'post'], url_path='menu')
    def menu(self, request, pk=None):
        restaurant = self.get_object()
        if request.method == 'GET':
            return Response(FoodManagementSerializer(restaurant.foods.all(), many=True).data)
        serializer = FoodManagementSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(restaurant=restaurant)
        return Response(serializer.data, status=201)

    @action(detail=True, methods=['patch'], url_path=r'menu/(?P<food_id>\d+)')
    def menu_item(self, request, pk=None, food_id=None):
        restaurant = self.get_object()
        food = Food.objects.filter(pk=food_id, restaurant=restaurant).first()
        if not food:
            return Response({'detail': 'Food not found.'}, status=404)
        serializer = FoodManagementSerializer(food, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def update(self, request, *args, **kwargs):
        restaurant = self.get_object()
        self.check_object_permissions(request, restaurant)
        return super().update(request, *args, **kwargs)
