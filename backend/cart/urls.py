from django.urls import path

from .views import CartAddView, CartClearView, CartDetailView, CartItemRemoveView, CartItemUpdateView

urlpatterns = [
    path('', CartDetailView.as_view(), name='cart-detail'),
    path('add/', CartAddView.as_view(), name='cart-add'),
    path('update/<int:item_id>/', CartItemUpdateView.as_view(), name='cart-update'),
    path('remove/<int:item_id>/', CartItemRemoveView.as_view(), name='cart-remove'),
    path('clear/', CartClearView.as_view(), name='cart-clear'),
]
