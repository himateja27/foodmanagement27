from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Food(models.Model):
    class FoodType(models.TextChoices):
        VEG = 'VEG', 'Vegetarian'
        NON_VEG = 'NON_VEG', 'Non-vegetarian'

    restaurant = models.ForeignKey('restaurants.Restaurant', on_delete=models.PROTECT, related_name='foods')
    name = models.CharField(max_length=160, unique=True)
    description = models.TextField()
    category = models.CharField(max_length=80, db_index=True)
    food_type = models.CharField(max_length=8, choices=FoodType.choices, db_index=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    image = models.URLField(max_length=500, blank=True)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    preparation_time = models.PositiveSmallIntegerField(default=20)
    ingredients = models.JSONField(default=list, blank=True)
    is_available = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-rating', 'name']
        constraints = [models.CheckConstraint(condition=models.Q(price__gte=0), name='food_price_nonnegative')]

    def __str__(self):
        return self.name
