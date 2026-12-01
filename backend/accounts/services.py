from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken


def issue_tokens(user):
    refresh = RefreshToken.for_user(user)
    return {'access': str(refresh.access_token), 'refresh': str(refresh)}


def authenticate_user(email, password):
    user = authenticate(username=email.strip().lower(), password=password)
    if not user or not user.is_active:
        raise AuthenticationFailed('Invalid email or password.')
    return user
