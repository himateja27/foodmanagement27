from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.models import User
from .models import Order
from .serializers import OrderSerializer
from .transitions import transition_order


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        queryset = Order.objects.prefetch_related('items__food').select_related('restaurant')
        if self.request.user.role == User.Role.ADMIN:
            return queryset
        if self.request.user.role == User.Role.RESTAURANT_OWNER:
            return queryset.filter(restaurant__owner=self.request.user)
        if self.request.user.role == User.Role.RESTAURANT_STAFF:
            return queryset.filter(restaurant__staff=self.request.user)
        return queryset.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(self.get_serializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def transition(self, request, pk=None):
        order = transition_order(self.kwargs['pk'], request.user, request.data.get('status'))
        return Response(self.get_serializer(order).data)

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        order = self.get_object()
        return Response({'id': order.id, 'order_number': order.order_number, 'status': order.status, 'updated_at': order.updated_at})
