from django.urls import path
from . import views

urlpatterns = [
    path('order-summary/', views.order_summary, name='order-summary'),
    path('create-order/', views.create_order, name='create-order'),
]