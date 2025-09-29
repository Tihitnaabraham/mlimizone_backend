from django.contrib import admin
from .models import User, MarketPrice, Croplisting, Order, Payment

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone_number', 'role', 'location')

@admin.register(MarketPrice)
class MarketPriceAdmin(admin.ModelAdmin):
    list_display = ('crop', 'location', 'price_per_unit', 'updated_at')
    list_filter = ('location', 'crop')

@admin.register(Croplisting)
class CroplistingAdmin(admin.ModelAdmin):
    list_display = ('farmer', 'crop', 'quantity', 'price_per_kg', 'booked')
    list_filter = ('crop', 'booked')
   
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('wholesaler', 'croplisting', 'status')
    list_filter = ('status',)

@admin.register(Payment)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('order', 'status', 'created_at')
