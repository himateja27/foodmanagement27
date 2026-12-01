from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import Food
from .serializers import FoodSerializer
from .services import filter_foods


class FoodViewSet(ReadOnlyModelViewSet):
    serializer_class = FoodSerializer
    queryset = Food.objects.filter(is_available=True)

    def get_queryset(self):
        return filter_foods(self.request.query_params)

    @action(detail=False, methods=['get'])
    def categories(self, request):
        categories = list(Food.objects.filter(is_available=True).order_by('category').values_list('category', flat=True).distinct())
        return Response({'categories': categories})

    @action(detail=False, methods=['get'], url_path='search')
    def search(self, request):
        return self.list(request)

    @action(detail=False, methods=['get'], url_path='vegetarian')
    def vegetarian(self, request):
        queryset = filter_foods({**request.query_params.dict(), 'food_type': Food.FoodType.VEG})
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(detail=False, methods=['get'], url_path='non-vegetarian')
    def non_vegetarian(self, request):
        queryset = filter_foods({**request.query_params.dict(), 'food_type': Food.FoodType.NON_VEG})
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
