from django.conf import settings
from django.contrib.auth import login
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import LoginSerializer, RegistrationSerializer, UserSerializer
from .services import authenticate_user, issue_tokens


def set_refresh_cookie(response, refresh_token):
    response.set_cookie('foodhub_refresh', refresh_token, max_age=int(settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'].total_seconds()), httponly=True, secure=not settings.DEBUG, samesite='Lax', path='/api/auth/')
    return response


class RegisterView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        tokens = issue_tokens(user)
        response = Response({'access': tokens['access'], 'user': UserSerializer(user).data}, status=status.HTTP_201_CREATED)
        return set_refresh_cookie(response, tokens['refresh'])


class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate_user(serializer.validated_data['email'], serializer.validated_data['password'])
        tokens = issue_tokens(user)
        response = Response({'access': tokens['access'], 'user': UserSerializer(user).data})
        return set_refresh_cookie(response, tokens['refresh'])


class SessionRestoreView(APIView):
    def post(self, request):
        if not request.COOKIES.get('foodhub_refresh'):
            return Response(status=status.HTTP_204_NO_CONTENT)
        return CookieTokenRefreshView().post(request)


class CookieTokenRefreshView(APIView):
    def post(self, request):
        refresh = request.COOKIES.get('foodhub_refresh')
        if not refresh:
            return Response({'detail': 'Refresh token is missing.'}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = TokenRefreshSerializer(data={'refresh': refresh})
        try:
            serializer.is_valid(raise_exception=True)
        except (TokenError, Exception):
            return Response({'detail': 'Refresh session is invalid or expired.'}, status=status.HTTP_401_UNAUTHORIZED)
        data = serializer.validated_data
        response = Response({'access': data['access']})
        if data.get('refresh'):
            set_refresh_cookie(response, data['refresh'])
        return response


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh = request.COOKIES.get('foodhub_refresh')
        if refresh:
            try:
                RefreshToken(refresh).blacklist()
            except TokenError:
                pass
        response = Response(status=status.HTTP_204_NO_CONTENT)
        response.delete_cookie('foodhub_refresh', path='/api/auth/')
        return response


class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user
