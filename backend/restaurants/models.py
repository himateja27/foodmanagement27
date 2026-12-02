from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


class Restaurant(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='owned_restaurants')
    staff = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='staff_restaurants', blank=True)
    name = models.CharField(max_length=160, unique=True)
    slug = models.SlugField(max_length=180, unique=True)
    description = models.TextField(blank=True)
    address = models.TextField()
    pincode = models.CharField(max_length=6, validators=[RegexValidator(r'^\d{6}$')])
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, validators=[MinValueValidator(-90), MaxValueValidator(90)])
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, validators=[MinValueValidator(-180), MaxValueValidator(180)])
    preparation_time = models.PositiveSmallIntegerField(default=25)
    image = models.URLField(max_length=500, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        constraints = [models.CheckConstraint(condition=models.Q(preparation_time__gte=1), name='restaurant_preparation_positive')]

    def __str__(self):
        return self.name

    def has_member(self, user):
        return self.owner_id == user.id or self.staff.filter(pk=user.id).exists()
