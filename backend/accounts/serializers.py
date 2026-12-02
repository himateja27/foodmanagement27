from django.contrib.auth.password_validation import validate_password
from django.core.validators import RegexValidator
from rest_framework import serializers

from .models import User


class RegistrationSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(min_length=3, max_length=150, trim_whitespace=True)
    email = serializers.EmailField()
    mobile = serializers.CharField(validators=[RegexValidator(r'^\d{10}$', 'Mobile number must contain exactly 10 digits.')])
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirm_password = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta:
        model = User
        fields = ('id', 'full_name', 'email', 'mobile', 'password', 'confirm_password')

    def validate_full_name(self, value):
        return ' '.join(value.split())

    def validate_email(self, value):
        email = value.strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise serializers.ValidationError('An account with this email already exists.')
        return email

    def validate_mobile(self, value):
        if User.objects.filter(mobile=value).exists():
            raise serializers.ValidationError('An account with this mobile number already exists.')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError({'confirm_password': 'Passwords do not match.'})
        validate_password(attrs['password'])
        return attrs

    def create(self, validated_data):
        validated_data.pop('confirm_password')
        return User.objects.create_user(username=validated_data['email'], **validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(trim_whitespace=False)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'full_name', 'email', 'mobile', 'role', 'date_joined')
        read_only_fields = ('id', 'email', 'role', 'date_joined')

    def validate_full_name(self, value):
        value = ' '.join(value.split())
        if len(value) < 3:
            raise serializers.ValidationError('Full name must contain at least 3 characters.')
        return value

    def validate_mobile(self, value):
        if len(value) != 10 or not value.isdigit():
            raise serializers.ValidationError('Mobile number must contain exactly 10 digits.')
        if User.objects.exclude(pk=self.instance.pk).filter(mobile=value).exists():
            raise serializers.ValidationError('This mobile number is already in use.')
        return value
