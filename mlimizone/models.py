from django.db import models
from django.core.validators import MinValueValidator
from django.contrib.auth.models import User
from decimal import Decimal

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
        db_table = 'mlimizone_ussdsession'

class Croplisting(models.Model):
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='croplistings')
    crop = models.CharField(max_length=50)
    quantity = models.FloatField()
    price_per_kg = models.FloatField()
    booked = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.crop} {self.quantity} KG by {self.farmer.phone_number}"

class Order(models.Model):
    wholesaler = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    croplisting = models.ForeignKey(Croplisting, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, default='booked')

    def __str__(self):
        return f"Order of {self.croplisting.crop} by {self.wholesaler.phone_number}"

class Payment(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=50, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment of {self.amount} for {self.order}"

class Cart(models.Model):
    wholesaler = models.ForeignKey(User, on_delete=models.CASCADE)
    croplisting = models.ForeignKey(Croplisting, on_delete=models.CASCADE)
    quantity = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart: {self.quantity} KG of {self.croplisting.crop} by {self.wholesaler.phone_number}"

class Transaction(models.Model):
   order = models.OneToOneField(Order, on_delete=models.CASCADE)
   transaction_date = models.DateTimeField(auto_now_add=True)
   mpesa_transaction_id = models.CharField(max_length=100)


   def __str__(self):
       return f"Transaction for Order {self.order.id} - {self.mpesa_transaction_id}"
