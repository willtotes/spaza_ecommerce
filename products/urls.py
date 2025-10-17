from django.urls import path
from . import views

urlpatterns = [
    path('', views.ProductListView.as_view(), name='product-list'),
    path('<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    path('search/', views.product_search, name='product-search'),
    path('seller/products/', views.SellerProductListCreateView.as_view(), name='seller-product-list'),
    path('seller/products/<int:pk>/', views.SellerProductDetailView.as_view(), name='seller-product-detail'),
    path('sync/platzi-products/', views.sync_platzi_products, name='sync-platzi-products'),
]