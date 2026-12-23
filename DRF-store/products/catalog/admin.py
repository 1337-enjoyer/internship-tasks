from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug', 'subcategory', 'price')
    list_filter = ('subcategory__category', 'subcategory')
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}
