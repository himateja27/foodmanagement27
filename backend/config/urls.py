from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/foods/', include('products.urls')),
    path('api/cart/', include('cart.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/ai/', include('ai_agent.urls')),
    path('api/restaurants/', include('restaurants.urls')),
    path('api/realtime/', include('realtime.urls')),
]
