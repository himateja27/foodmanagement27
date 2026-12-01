from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models


class User(AbstractUser):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=150)
    mobile = models.CharField(max_length=10, unique=True, validators=[RegexValidator(r'^\d{10}$', 'Mobile number must contain exactly 10 digits.')])

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'full_name', 'mobile']

    def __str__(self):
        return self.full_name or self.email
