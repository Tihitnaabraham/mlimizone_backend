from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from django.db.models.signals import post_save
from django.dispatch import receiver

class Crop(models.Model):
    crop_name = models.CharField(max_length=100)
    def __str__(self):
        return self.crop_name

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
        ('Lilongwe', 'Lilongwe'),
        ('Limbe', 'Limbe')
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

class USSDSession(models.Model):
    session_id = models.CharField(max_length=100, unique=True)
    phone_number = models.CharField(max_length=15)
    data = models.JSONField(default=dict)

    class Meta:
        db_table = 'ussd_app_ussdsession'

class CropListing(models.Model):
    farmer_phone = models.CharField(max_length=15)
    crop = models.CharField(max_length=50)
    quantity = models.FloatField()
    price_per_kg = models.FloatField()
    booked = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.crop} {self.quantity} KG by {self.farmer_phone}"

class Order(models.Model):
    wholesaler_phone = models.CharField(max_length=15)
    listing = models.ForeignKey(CropListing, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, default='booked')