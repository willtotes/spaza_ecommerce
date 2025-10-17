from rest_framework import serializers
from .models import Order, OrderItem
from users.serializers import AddressSerializer, CustomerSerializer
from products.serializers import ProductSerializer

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only = True)
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many = True, read_only = True)
    address = AddressSerializer(read_only = True)
    customer = CustomerSerializer(read_only = True)

    class Meta:
        model = Order
        fields = '__all__'