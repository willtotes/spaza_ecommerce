from django.shortcuts import render
from django.contrib.auth import login, logout
from rest_framework.response import Response
from rest_framework.decorators import permission_classes, api_view
from rest_framework import status, permissions, generics
from .serializers import UserLoginSerializer, UserRegistrationSerializer, CustomerSerializer, AddressSerializer
from .models import Customer, Address, CustomUser

# Create your views here.
@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register_view(request):
    serializer = UserRegistrationSerializer(data = request.data)
    if serializer.is_valid():
        user = serializer.save()

        Customer.objects.create(
            user = user,
            email = user.email
        )
        return Response({
            'message': 'User registered successfully!',
            'user_id': user.id,
            'is_seller': user.is_seller
        }, status = status.HTTP_201_CREATED)
    return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_view(request):
    serializer = UserLoginSerializer(data = request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        return Response({
            'message': 'You have logged in successfully!',
            'user_id': user.id,
            'username': user.username,
            'is_seller': user.is_seller
        }, status = status.HTTP_202_ACCEPTED)
    return Response(serializer.errors, status = status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def logout_view(request):
    logout(request)
    return Response({
        'message': 'Logged out successfully!'
    })

@api_view(['GET'])
def user_info_view(request):
    user = request.user
    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'is_seller': user.is_seller
    })

class CustomerDetailView(generics.RetrieveUpdateAPIView):
    serializer_class = CustomerSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        customer, created = Customer.objects.get_or_create(user = self.request.user)
        return customer

class AddressListCreateView(generics.ListCreateAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        customer, created = Customer.objects.get_or_create(user = self.request.user)
        return Address.objects.filter(customer = customer)

    def perform_create(self, serializer):
        customer, created = Customer.objects.get_or_create(user = self.request.user)
        serializer.save(customer = customer)

class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        customer, created = Customer.objects.get_or_create(user = self.request.user)
        return Address.objects.filter(customer = customer)
