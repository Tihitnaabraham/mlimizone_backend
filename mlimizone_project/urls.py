"""
URL configuration for mlimizone_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# from django.urls import path, include
# from rest_framework.routers import DefaultRouter
# from mlimizone.views import CroplistingViewSet, CartViewSet, OrderViewSet, PaymentViewSet, MarketPriceViewSet, CropViewSet
# from .ussd import USSDView, farmer_ussd_callback, wholesaler_ussd_callback

# router = DefaultRouter()
# router.register(r'croplistings', CroplistingViewSet, basename='croplisting')
# router.register(r'carts', CartViewSet, basename='cart')
# router.register(r'orders', OrderViewSet, basename='order')
# router.register(r'payments', PaymentViewSet, basename='payment')
# router.register(r'marketprices', MarketPriceViewSet, basename='marketprice')
# router.register(r'crops', CropViewSet, basename='crop')

# urlpatterns = [
#     # REST API routing for all model viewsets
#     path('api', include(router.urls)),

#     # USSD API endpoints
#     path('api/ussd/callback/', USSDView.as_view(), name='ussd-callback'),
#     path('api/ussd/farmer/', farmer_ussd_callback, name='farmer-ussd-callback'),
#     path('api/ussd/wholesaler/', wholesaler_ussd_callback, name='wholesaler-ussd-callback'),
# ]


from django.urls import path, include
from rest_framework.routers import DefaultRouter
from mlimizone.views import (
    CroplistingViewSet,
    CartViewSet,
    OrderViewSet,
    PaymentViewSet,
    MarketPriceViewSet,
    CropViewSet,
)
from mlimizone.ussd import USSDView, farmer_ussd_callback, wholesaler_ussd_callback
from mlimizone.views import daraja_payment_callback

router = DefaultRouter()
router.register(r'croplistings', CroplistingViewSet, basename='croplisting')
router.register(r'carts', CartViewSet, basename='cart')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'marketprices', MarketPriceViewSet, basename='marketprice')
router.register(r'crops', CropViewSet, basename='crop')

urlpatterns = [
    path('', include(router.urls)),
    path('api/ussd/callback/', USSDView.as_view(), name='ussd-callback'),
    path('api/ussd/farmer/', farmer_ussd_callback, name='farmer-ussd-callback'),
    path('api/ussd/wholesaler/', wholesaler_ussd_callback, name='wholesaler-ussd-callback'),
    path('payment/callback/', daraja_payment_callback, name='daraja-payment-callback'),
]
