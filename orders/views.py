from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from .models import Order, OrderItem
from .serializers import OrderSerializer
from users.models import Customer


# Create your views here.
@login_required
def order_list_view(request):
    customer, created = Customer.objects.get_or_create(user = request.user)
    orders = Order.objects.filter(customer = customer).order_by('-created_at')
    context = {
        'orders': orders
    }
    return render(request, 'orders/order_list.html', context)

@login_required
def order_detail_view(request, order_id):
    customer, created = Customer.objects.get_or_create(user = request.user)
    order = get_object_or_404(Order, id = order_id, customer = customer)
    context = {
        'order': order
    }
    return render(request, 'orders/order_detail.html', context)

class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        customer, created = Customer.objects.get_or_create(user = self.request.user)
        return Order.objects.filter(customer = customer)
        
class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        customer, created = Customer.objects.get_or_create(user = self.request.user)
        return Order.objects.filter(customer = customer)

class SellerOrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(
            items__product__seller = self.request.user,
            items__product__source = 'sellelr'
        ).distinct()

@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def cancel_order(request, order_id):
    customer, created = Customer.objects.get_or_create(user = request.user)
    order = get_object_or_404(Order, id = order_id, customer = customer)
    if order.status not in ['pending', 'confirmed']:
        return Response({
            'error': 'Cannot cancel your order in current status'
        }, status = status.HTTP_400_BAD_REQUEST)
    
    order.status = 'cancelled'
    order.save()
    serializer = OrderSerializer(order)
    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_order_status(request, order_id):
    if not request.user.is_seller:
        return Response({
            'error': 'Only sellers can update the order status'
        }, status = status.HTTP_403_FORBIDDEN)
    order = get_object_or_404(Order, id = order_id)
    new_status = request.data.get('status')
    if new_status not in dict(Order.STATUS_CHOICES):
        return Response({
            'error': 'Invalid status'
        }, status = status.HTTP_400_BAD_REQUEST)
    order.status = new_status
    order.save()

    serializer = OrderSerializer(order)
    return Response(serializer.data)

