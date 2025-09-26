# from django.contrib import admin
# from .models import User, MarketPrice, Croplisting, Order, Transaction


# @admin.register(User)
# class UserAdmin(admin.ModelAdmin):
#    list_display = ('name', 'phone_number', 'role', 'location', 'region')


# @admin.register(MarketPrice)
# class MarketPriceAdmin(admin.ModelAdmin):
#    list_display = ('crop', 'region', 'price_per_kg', 'last_updated')
#    list_filter = ('region', 'crop')


# @admin.register(Croplisting)
# class CroplistingAdmin(admin.ModelAdmin):
#    list_display = ('farmer', 'crop', 'quantity_kg', 'price_per_kg', 'is_ordered', 'posted_at')
#    list_filter = ('crop', 'is_ordered')


# @admin.register(Order)
# class OrderAdmin(admin.ModelAdmin):
#    list_display = ('wholesaler', 'listing', 'quantity_kg', 'total_price', 'is_paid', 'ordered_at', 'expires_at')
#    list_filter = ('is_paid',)


# @admin.register(Transaction)
# class TransactionAdmin(admin.ModelAdmin):
#    list_display = ('order', 'transaction_date', 'mpesa_transaction_id')