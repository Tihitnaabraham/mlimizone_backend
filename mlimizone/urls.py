from django.urls import path
from .ussd import farmer_ussd_callback

urlpatterns = [
    path('api/ussd/callback/', farmer_ussd_callback, name='ussd-callback'),
]
