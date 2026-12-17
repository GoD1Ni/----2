from django.contrib import admin

from .models import Order, OrderItem

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'quantity', 'price_at_purchase')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'total_amount', 'status', 'created_at',
    )
    list_filter = ('status', 'created_at')
    search_fields = ('user__email', 'user__full_name', 'delivery_address')
    list_editable = ('status',)
    inlines = [OrderItemInline]
    readonly_fields = ('created_at',)
    actions = ['mark_processing', 'mark_shipped', 'mark_completed', 'mark_cancelled']

    @admin.action(description='Перевести в статус «В обработке»')
    def mark_processing(self, request, queryset):
        queryset.update(status=Order.Status.PROCESSING)

    @admin.action(description='Перевести в статус «Отправлен»')
    def mark_shipped(self, request, queryset):
        queryset.update(status=Order.Status.SHIPPED)

    @admin.action(description='Перевести в статус «Завершён»')
    def mark_completed(self, request, queryset):
        queryset.update(status=Order.Status.COMPLETED)

    @admin.action(description='Перевести в статус «Отменён»')
    def mark_cancelled(self, request, queryset):
        queryset.update(status=Order.Status.CANCELLED)

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product', 'quantity', 'price_at_purchase')
    search_fields = ('product__title',)

