from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Customer, CustomUser, Address

# Register your models here.
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_seller', 'date_joined')
    list_filter = ('is_seller', 'date_joined')
    fieldsets = UserAdmin.fieldsets + (
        ('Seller Info', {'fields': ('is_seller',)}),
    )

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('email', 'user', 'created_at')
    search_fields = ('email', 'user__username')

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('customer', 'city', 'postal_code', 'is_primary')
    list_filter = ('city', 'country', 'is_primary')

