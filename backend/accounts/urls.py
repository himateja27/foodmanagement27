from django.urls import path

from .views import CookieTokenRefreshView, LoginView, LogoutView, ProfileView, RegisterView, SessionRestoreView

app_name = 'accounts'
urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('token/refresh/', CookieTokenRefreshView.as_view(), name='token-refresh'),
    path('session/restore/', SessionRestoreView.as_view(), name='session-restore'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
]
