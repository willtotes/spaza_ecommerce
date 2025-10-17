from django.contrib import admin
from .models import Category, Product


# Register your models here.
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'category', 'source', 'seller', 'is_active')
    list_filter = ('source', 'category', 'is_active')
    search_fields = ('title', 'description')
    readonly_fields = ('created_at')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
