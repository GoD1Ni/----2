from django.contrib import admin

from .models import Category, Product

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'products_count')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

    @admin.display(description='Товаров')
    def products_count(self, obj):
        return obj.products.count()

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'title', 'category', 'price', 'stock_quantity', 'in_stock', 'created_at',
    )
    list_filter = ('category', 'created_at')
    search_fields = ('title', 'description')
    list_editable = ('price', 'stock_quantity')
    ordering = ('-created_at',)

    @admin.display(boolean=True, description='В наличии')
    def in_stock(self, obj):
        return obj.in_stock

