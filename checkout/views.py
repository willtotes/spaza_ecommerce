from django.shortcuts import render, get_object_or_404, redirect
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from cart.views import get_or_create_cart
from cart.models import Cart, CartItem
from orders.models import Order, OrderItem
from users.models import Customer, Address
import requests
from services.email_service import EmailService


# Create your views here.
@login_required
def checkout_view(request):
    cart, created = Cart.objects.get_or_create(user = request.user)
    cart_items = cart.items.all()
    if not cart_items:
        messages.warning(request, 'Your cart is empty. Add items before checkout.')
        return redirect('cart-detail')
    customer, created = Customer.objects.get_or_create(user = request.user)
    addresses = customer.addresses.all()
    cart_total = sum(item.total_price for item in cart_items)
    shipping_cost = 50.00
    total_with_shipping = cart_total + shipping_cost
    context = {
        'cart_items': cart_items,
        'cart_total': cart_total,
        'shipping_cost': shipping_cost,
        'total_with_shipping': total_with_shipping,
        'addresses': addresses,
    }
    return render(request, 'checkout/checkout.html', context)
    
def order_summary(request):
    cart = get_or_create_cart(request)
    
    if cart.total_items == 0:
        return Response({
            'error': 'Cart is empty'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    customer, created = Customer.objects.get_or_create(user = request.user)
    addresses = customer.addresses.all()
    
    return Response({
        'cart_total': float(cart.total_price),
        'total_items': cart.total_items,
        'addresses': [{
                'id': address.id,
                'street_address': address.street_address,
                'city': address.city,
                'postal_code': address.postal_code,
                'country': address.country,
                'is_primary': address.is_primary
            }
            for address in addresses
        ]
    })

@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_order(request):
    cart = get_or_create_cart(request)
    address_id = request.data.get('address_id')
    
    if cart.total_items == 0:
        return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)
    
    if not address_id:
        return Response({'error': 'Address ID is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    customer, created = Customer.objects.get_or_create(user = request.user)
    address = get_object_or_404(Address, id = address_id, customer=customer)
    
    order = Order.objects.create(
        customer = customer,
        address = address,
        total_amount = cart.total_price,
        status = 'pending'
    )
    for cart_item in cart.items.all():
        OrderItem.objects.create(
            order = order,
            product = cart_item.product,
            quantity = cart_item.quantity,
            price_at_purchase = cart_item.product.price,
            product_source = cart_item.product.source
        )
    cart.items.all().delete()
    
    EmailService.send_order_confirmation(order, customer.email)
    EmailService.send_seller_notification(order)
    return Response({
        'message': 'Order created successfully',
        'order_id': order.id,
        'total_amount': float(order.total_amount)
    })