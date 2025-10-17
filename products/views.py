from django.shortcuts import render
from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer
from services.platzi_api import PlatziAPI

# Create your views here.
class ProductListView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Product.objects.filter(is_active = True)
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category = category)
        search_query = self.request.query_params.get('q')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains = search_query) |
                Q(description__icontains = search_query)
            )
        return queryset
    
class ProductDetailView(generics.RetrieveAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    queryset = Product.objects.filter(is_active = True)

class SellerProductListCreateView(generics.ListCreateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Product.objects.filter(seller = self.request.user, source = 'seller')

    def perform_create(self, serializer):
        serializer.save(seller = self.request.user, source = 'seller')

class SellerProductDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Product.objects.filter(seller = self.request.user, source = 'seller')

class CategoryListView(generics.ListAPIView):
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    queryset = Category.objects.all()

@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def sync_platzi_products(request):
    try:
        synced_count = PlatziAPI.sync_products()
        return Response({
            'message': f'Successfully synced {synced_count} products from Platzi API'
        }, status = status.HTTP_200_OK)
    except Exception as e:
        return Response({
            'error': f'failed to sync products: {str(e)}'
        }, status = status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_search(request):
    query = request.GET.get('q', '')
    if not query:
        return Response([])

    products = Product.objects.filter(
        Q(title__icontains = query) |
        Q(description__icontains = query),
        is_active = True
    )[:20]
    serializer = ProductSerializer(products, many = True)
    return Response(serializer.data)

