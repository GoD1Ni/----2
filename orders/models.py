from decimal import Decimal

from django.conf import settings
from django.db import models

class Order(models.Model):

    class Status(models.TextChoices):
        NEW = 'new', 'Новый'
        PROCESSING = 'processing', 'В обработке'
        SHIPPED = 'shipped', 'Отправлен'
        COMPLETED = 'completed', 'Завершён'
        CANCELLED = 'cancelled', 'Отменён'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='Покупатель',
    )
    total_amount = models.DecimalField(
        'Итоговая сумма', max_digits=10, decimal_places=2, default=Decimal('0.00')
    )
    status = models.CharField(
        'Статус', max_length=20, choices=Status.choices, default=Status.NEW
    )
    delivery_address = models.TextField('Адрес доставки')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Заказ №{self.pk} от {self.created_at:%d.%m.%Y}'

    @property
    def status_badge_class(self):
        mapping = {
            self.Status.NEW: 'badge--new',
            self.Status.PROCESSING: 'badge--processing',
            self.Status.SHIPPED: 'badge--shipped',
            self.Status.COMPLETED: 'badge--completed',
            self.Status.CANCELLED: 'badge--cancelled',
        }
        return mapping.get(self.status, 'badge--new')

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Заказ',
    )
    product = models.ForeignKey(
        'catalog.Product',
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name='Товар',
    )
    quantity = models.PositiveIntegerField('Количество', default=1)
    price_at_purchase = models.DecimalField(
        'Цена на момент покупки', max_digits=10, decimal_places=2
    )

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'
        ordering = ['id']

    def __str__(self):
        return f'{self.product.title} × {self.quantity}'

    @property
    def subtotal(self):
        return self.price_at_purchase * self.quantity

