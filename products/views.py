from django.shortcuts import render
from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from .models import Product, Category
from .serializers import ProductSerializer, CategorySerializer

# Create your views here.
def home(request):
    featured_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    categories = Category.objects.all()[:6]
    
    context = {
        'featured_products': featured_products,
        'categories': categories
    }
    return render(request, 'home.html', context)

def product_list(request):
    category = request.GET.get('category')
    search_query = request.GET.get('q')
    products = Product.objects.filter(is_active = True)
    if category:
        products = products.filter(category = category)
    if search_query:
        products = products.filter(
            Q(title__icontains = search_query) |
            Q(description__icontains = search_query)
        )    
    
    categories = Category.objects.all()
    return render(request, 'products/list.html', {
        'product': products[:50],
        'categories': categories,
        'selected_category': category,
        'search_query': search_query or ''
    })

def category_list(request):
    categories = Category.objects.all()
    return render(request, 'products/categories.html', {
        'categories': categories
    })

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

