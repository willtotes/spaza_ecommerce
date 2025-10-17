from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from rest_framework.response import Response
from rest_framework.decorators import permission_classes, api_view
from rest_framework import status, permissions, generics
from .serializers import UserLoginSerializer, UserRegistrationSerializer, CustomerSerializer, AddressSerializer
from .models import Customer, Address, CustomUser

# Create your views here.
def user_login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username = username, password = password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {username}")
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'users/login.html')
    
def user_registration_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        is_seller = request.POST.get('is_seller') == 'on'

        if password != password2:
            messages.error(request, 'Passwords do not match!')
        elif CustomUser.objects.filter(username = username).exists():
            messages.error(request, 'Username already exists!')
        elif CustomUser.objects.filter(email = email).exists():
            messages.error(request, 'Email is already registered!')
        else:
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                is_seller=is_seller
            )
            Customer.objects.create(user = user, email = email)
            messages.success(request, f'Account created successfully! Please Login.')
            return redirect('login')
    return render(request, 'users/register.html')

@login_required
def user_logout_view(request):
    logout(request)
    messages.success(request, "You have logged out successfully")
    return redirect('home')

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
