from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        CUSTOMER = 'CUSTOMER', 'Customer'
        RESTAURANT_OWNER = 'RESTAURANT_OWNER', 'Restaurant owner'
        RESTAURANT_STAFF = 'RESTAURANT_STAFF', 'Restaurant staff'
        DELIVERY_PARTNER = 'DELIVERY_PARTNER', 'Delivery partner'
        ADMIN = 'ADMIN', 'Admin'

    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CUSTOMER, db_index=True)
    mobile = models.CharField(max_length=10, unique=True, validators=[RegexValidator(r'^\d{10}$', 'Mobile number must contain exactly 10 digits.')])

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'full_name', 'mobile']

    def __str__(self):
        return self.full_name or self.email
