"""
URL configuration for spaza_ecommerce project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import JsonResponse
import django
from django.utils import timezone
from products.views import home, category_list, product_list
from django.views.generic import TemplateView
from users.views import user_login_view, user_registration_view, user_logout_view
from checkout.views import checkout_view
from orders.views import order_detail_view, order_list_view
from cart.views import cart_detail_view

def health_check(request):
    return JsonResponse({
        'status': 'healthy',
        'timestamp': timezone.now().isoformat(),
        'django_version': django.get_version(),
        'message': 'Spaza Platform API is running successfully'
    })

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/cart/', include('cart.urls')),
    path('api/checkout/', include('checkout.urls')),
    path('api/products/', include('products.urls')),

    path('', home, name='home'),
    path('categories/', category_list, name='category-list'),
    path('login/', user_login_view, name='login'),
    path('register/', user_registration_view, name='register'),
    path('logout/', user_logout_view, name='logout'),
    path('products/', product_list, name='product-list'),
    path('checkout/', checkout_view, name='checkout'),
    path('cart/', cart_detail_view, name='cart-detail'),
    path('order/', order_list_view, name='order-list'),
    path('order/<int:order_id>/', order_detail_view, name='order-detail'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)


