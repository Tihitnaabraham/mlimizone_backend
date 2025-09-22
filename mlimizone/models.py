from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from django.db.models.signals import post_save
from django.dispatch import receiver

# Create your models here.

class User(models.Model):
    ROLE_CHOICES = (
        ('farmer', 'Farmer'),
        ('wholesaler', 'Wholesaler'),
        ('admin', 'Admin')
    )
    name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    location = models.CharField(max_length=50, null=True, blank=True)
    phone_number = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.phone_number}) [{self.role}]"


class MarketPrice(models.Model):
    LOCATION_CHOICES = (
      'Lilongwe',
      'Limbe'
    )
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='market_prices')
    location = models.CharField(max_length=10, choices=LOCATION_CHOICES)
    price_per_unit = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.00'))])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.crop.crop_name} @ {self.location} = {self.price_per_unit}"

