from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CroplistingViewSet, CartViewSet, OrderViewSet, PaymentViewSet, MarketPriceViewSet, CropViewSet
from .ussd import USSDView, farmer_ussd_callback, wholesaler_ussd_callback

router = DefaultRouter()
router.register(r'croplistings', CroplistingViewSet)
router.register(r'carts', CartViewSet)
router.register(r'orders', OrderViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'marketprices', MarketPriceViewSet)
router.register(r'crops', CropViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('api/ussd/callback/', USSDView.as_view(), name='ussd-callback'),
    path('api/ussd/farmer/', farmer_ussd_callback, name='farmer-ussd-callback'),
    path('api/ussd/wholesaler/', wholesaler_ussd_callback, name='wholesaler-ussd-callback'),
]