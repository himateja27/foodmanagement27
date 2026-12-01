from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import AddCartSerializer, CartSummarySerializer, QuantitySerializer
from .services import add_food, cart_summary, clear_cart, remove_item, update_item


class AuthenticatedCartView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def response(self, summary):
        return Response(CartSummarySerializer(summary).data)


class CartDetailView(AuthenticatedCartView):
    def get(self, request):
        return self.response(cart_summary(request.user))


class CartAddView(AuthenticatedCartView):
    def post(self, request):
        serializer = AddCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return self.response(add_food(request.user, **serializer.validated_data))


class CartItemUpdateView(AuthenticatedCartView):
    def patch(self, request, item_id):
        serializer = QuantitySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return self.response(update_item(request.user, item_id, serializer.validated_data['quantity']))


class CartItemRemoveView(AuthenticatedCartView):
    def delete(self, request, item_id):
        return self.response(remove_item(request.user, item_id))


class CartClearView(AuthenticatedCartView):
    def delete(self, request):
        return self.response(clear_cart(request.user))
