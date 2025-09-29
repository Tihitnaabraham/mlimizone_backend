
from rest_framework import viewsets, status
from rest_framework.response import Response


from .models import Croplisting, Cart, Order, Payment, MarketPrice, Crop, User
from .serializers import (
    CroplistingSerializer, CartSerializer, OrderSerializer,
    PaymentSerializer, MarketPriceSerializer, CropSerializer
)
from .permissions import (
    FarmerListingPermission, WholesalerCartPermission,
    OrderPermission, PaymentPermission, IsProjectAdmin
)


class CroplistingViewSet(viewsets.ModelViewSet):
    queryset = Croplisting.objects.all()
    serializer_class = CroplistingSerializer
    permission_classes = [FarmerListingPermission]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'role', None) == 'farmer':
            return Croplisting.objects.filter(farmer=user)
        return super().get_queryset()


class CartViewSet(viewsets.ModelViewSet):
    queryset = Cart.objects.all()
    serializer_class = CartSerializer
    permission_classes = [WholesalerCartPermission]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'role', None) == 'wholesaler':
            return Cart.objects.filter(wholesaler=user)
        return Cart.objects.none()

    def destroy(self, request, *args, **kwargs):
        return Response({'detail': 'Cart deletion not allowed.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [OrderPermission]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'role', None) == 'wholesaler':
            return Order.objects.filter(wholesaler=user)
        elif getattr(user, 'role', None) == 'farmer':
            return Order.objects.filter(croplisting__farmer=user)
        return Order.objects.none()


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [PaymentPermission]

    def get_queryset(self):
        user = self.request.user
        if getattr(user, 'role', None) == 'wholesaler':
            return Payment.objects.filter(order__wholesaler=user)
        elif getattr(user, 'role', None) == 'farmer':
            return Payment.objects.filter(order__croplisting__farmer=user)
        return Payment.objects.none()


class MarketPriceViewSet(viewsets.ModelViewSet):
    queryset = MarketPrice.objects.all()
    serializer_class = MarketPriceSerializer
    permission_classes = [IsProjectAdmin]


class CropViewSet(viewsets.ModelViewSet):
    queryset = Crop.objects.all()
    serializer_class = CropSerializer
    permission_classes = [IsProjectAdmin]


import json
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponseBadRequest
from .models import Order, Payment
import logging

logger = logging.getLogger(__name__)

@csrf_exempt
def daraja_payment_callback(request):
    if request.method != "POST":
        return HttpResponseBadRequest("Invalid request method.")

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return HttpResponseBadRequest("Invalid JSON payload.")

    result_code = data.get("Body", {}).get("stkCallback", {}).get("ResultCode")
    merchant_request_id = data.get("Body", {}).get("stkCallback", {}).get("MerchantRequestID")
    checkout_request_id = data.get("Body", {}).get("stkCallback", {}).get("CheckoutRequestID")
    callback_metadata = data.get("Body", {}).get("stkCallback", {}).get("CallbackMetadata", {}).get("Item", [])

    try:
        payment = Payment.objects.get(checkout_request_id=checkout_request_id)
        order = payment.order
    except Payment.DoesNotExist:
        logger.error(f"Payment not found for CheckoutRequestID: {checkout_request_id}")
        return JsonResponse({"ResultCode": 1, "ResultDesc": "Payment record not found"})

    if result_code == 0:
        payment.status = "completed"
        payment.save()
        order.status = "paid"
        order.save()
        logger.info(f"Payment successful for order {order.id}")
    else:
        payment.status = "failed"
        payment.save()
        logger.info(f"Payment failed for order {order.id}, result code {result_code}")

    return JsonResponse({"ResultCode": 0, "ResultDesc": "Accepted"})
