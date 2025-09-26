from rest_framework import serializers
from .models import Croplisting, Cart, Order, Payment, MarketPrice, Crop, User

class CropSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crop
        fields = ['id', 'crop_name']

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'role', 'location', 'phone_number']

class MarketPriceSerializer(serializers.ModelSerializer):
    crop = CropSerializer(read_only=True)
    crop_id = serializers.PrimaryKeyRelatedField(queryset=Crop.objects.all(), source='crop', write_only=True)

    class Meta:
        model = MarketPrice
        fields = ['id', 'crop', 'crop_id', 'location', 'price_per_unit', 'created_at', 'updated_at']

class CroplistingSerializer(serializers.ModelSerializer):
    farmer = UserSerializer(read_only=True)
    farmer_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='farmer', write_only=True)

    class Meta:
        model = Croplisting
        fields = ['id', 'farmer', 'farmer_id', 'crop', 'quantity', 'price_per_kg', 'booked']

class CartSerializer(serializers.ModelSerializer):
    wholesaler = UserSerializer(read_only=True)
    wholesaler_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='wholesaler', write_only=True)
    croplisting = CroplistingSerializer(read_only=True)
    croplisting_id = serializers.PrimaryKeyRelatedField(queryset=Croplisting.objects.all(), source='croplisting', write_only=True)

    class Meta:
        model = Cart
        fields = ['id', 'wholesaler', 'wholesaler_id', 'croplisting', 'croplisting_id', 'quantity', 'created_at']

class OrderSerializer(serializers.ModelSerializer):
    wholesaler = UserSerializer(read_only=True)
    wholesaler_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='wholesaler', write_only=True)
    croplisting = CroplistingSerializer(read_only=True)
    croplisting_id = serializers.PrimaryKeyRelatedField(queryset=Croplisting.objects.all(), source='croplisting', write_only=True)

    class Meta:
        model = Order
        fields = ['id', 'wholesaler', 'wholesaler_id', 'croplisting', 'croplisting_id', 'status']

class PaymentSerializer(serializers.ModelSerializer):
    order = OrderSerializer(read_only=True)
    order_id = serializers.PrimaryKeyRelatedField(queryset=Order.objects.all(), source='order', write_only=True)

    class Meta:
        model = Payment
        fields = ['id', 'order', 'order_id', 'amount', 'status', 'created_at']