from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CroplistingViewSet,
    CartViewSet,
    OrderViewSet,
    PaymentViewSet,
    MarketPriceViewSet,
    CropViewSet,
)
from mlimizone.ussd import USSDView, farmer_ussd_callback, wholesaler_ussd_callback
from .views import daraja_payment_callback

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
