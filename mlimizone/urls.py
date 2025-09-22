# ussd_app/urls.py
from django.urls import path
from .views import USSDView, farmer_ussd_callback, wholesaler_ussd_callback

urlpatterns = [
    path('api/ussd/callback/', USSDView.as_view(), name='ussd-callback'),
    path('api/ussd/farmer/', farmer_ussd_callback, name='farmer-ussd-callback'),
    path('api/ussd/wholesaler/', wholesaler_ussd_callback, name='wholesaler-ussd-callback'),
]