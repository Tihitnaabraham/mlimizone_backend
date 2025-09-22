from django.db import models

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
