from django.urls import path
from . import views

urlpatterns = [
    path('', views.OrderListView.as_view(), name='order-list'),
    path('<int:pk>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('<int:order_id>/cancel/', views.cancel_order, name='cancel-order'),
    path('seller/orders/', views.SellerOrderListView.as_view(), name='seller-order-list'),
    path('seller/orders/<int:order_id>/status/', views.update_order_status, name='update-order-status'),
]