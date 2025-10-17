from django.shortcuts import render
from django.shortcuts import get_object_or_404
from rest_framework import status, permissions
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from products.models import Product

# Create your views here.
def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user = request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key = session_key, user = None)
    return cart

@api_view(['GET'])
def cart_detail(request):
    cart = get_or_create_cart(request)
    serializer = CartSerializer(cart)
    return Response(serializer.data)

@api_view(['POST'])
def add_to_cart(request):
    product_id = request.data.get('product_id')
    quantity = int(request.data.get('quantity', 1))

    if not product_id:
        return Response({
            'error': 'Product ID is required!'
        }, status = status.HTTP_400_BAD_REQUEST)
    product = get_object_or_404(Product, id = product_id, is_active = True)
    cart = get_or_create_cart(request)
    cart_item, created = CartItem.objects.get_or_create(
        cart = cart,
        product = product,
        defaults = {'quantity': quantity}
    )
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    serializer = CartSerializer(cart_item)
    return Response(serializer.data, status = status.HTTP_200_OK)

@api_view(['PUT'])
def update_cart_item(request, item_id):
    quantity = request.data.get('quantity')
    if quantity is None:
        return Response({
            'error': 'Quantity is required!'
        }, status = status.HTTP_400_BAD_REQUEST)
    cart = get_or_create_cart(request)
    cart_item = get_object_or_404(CartItem, id = item_id, cart = cart)
    if quantity <= 0:
        cart_item.delete()
        return Response({
            'message': 'Item is removed from cart'
        })
    cart_item.quantity = quantity
    cart_item.save()
    
    serializer = CartItemSerializer(cart_item)
    return Response(serializer.data)

@api_view(['DELETE'])
def remove_from_cart(request, item_id):
    cart = get_or_create_cart(request)
    cart_item = get_object_or_404(CartItem, id = item_id, cart = cart)
    cart_item.delete()
    
    return Response({
        'message': 'Item(s) removed from cart'
    })

@api_view(['DELETE'])
def clear_cart(request):
    cart = get_or_create_cart(request)
    cart.items.all().delete()

    return Response({
        'message': 'Cart cleared!'
    })

@api_view(['GET'])
def cart_count(request):
    cart = get_or_create_cart(request)
    return Response({
        'count': cart.total_items
    })
