from decimal import Decimal

from django.db import transaction

from catalog.models import Product

from .models import Order, OrderItem

class CheckoutError(Exception):
    pass

@transaction.atomic
def create_order(user, cart, delivery_address):
    items = cart.items_for_checkout()
    if not items:
        raise CheckoutError('Корзина пуста.')

    product_ids = [product.id for product, _ in items]

    locked_products = {
        product.id: product
        for product in Product.objects.select_for_update().filter(id__in=product_ids)
    }

    order = Order.objects.create(
        user=user,
        delivery_address=delivery_address,
        total_amount=Decimal('0.00'),
    )

    total = Decimal('0.00')
    for product, quantity in items:
        locked = locked_products.get(product.id)
        if locked is None:
            raise CheckoutError(f'Товар «{product.title}» больше недоступен.')

        if locked.stock_quantity < quantity:
            raise CheckoutError(
                f'Недостаточно товара «{locked.title}» на складе '
                f'(доступно {locked.stock_quantity}, запрошено {quantity}).'
            )

        price = locked.price
        OrderItem.objects.create(
            order=order,
            product=locked,
            quantity=quantity,
            price_at_purchase=price,
        )

        locked.stock_quantity -= quantity
        locked.save(update_fields=['stock_quantity'])

        total += price * quantity

    order.total_amount = total
    order.save(update_fields=['total_amount'])
    return order
