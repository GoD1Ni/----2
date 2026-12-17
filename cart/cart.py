from decimal import Decimal

from django.conf import settings

from catalog.models import Product

class Cart:

    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not cart:
            cart = self.session[settings.CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, product, quantity=1, override_quantity=False):
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {'quantity': 0}

        if override_quantity:
            new_quantity = quantity
        else:
            new_quantity = self.cart[product_id]['quantity'] + quantity

        new_quantity = max(0, min(new_quantity, product.stock_quantity))

        if new_quantity <= 0:
            self.remove(product)
        else:
            self.cart[product_id]['quantity'] = new_quantity
            self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def clear(self):
        self.session[settings.CART_SESSION_ID] = {}
        self.save()

    def save(self):

        self.session.modified = True

    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        products_map = {str(p.id): p for p in products}

        for product_id, item in self.cart.items():
            product = products_map.get(product_id)
            if product is None:
                continue
            price = product.price
            yield {
                'product': product,
                'quantity': item['quantity'],
                'price': price,
                'subtotal': price * item['quantity'],
            }

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        product_ids = self.cart.keys()
        prices = {
            str(p.id): p.price
            for p in Product.objects.filter(id__in=product_ids)
        }
        total = sum(
            prices.get(pid, Decimal('0.00')) * item['quantity']
            for pid, item in self.cart.items()
        )
        return total

    def is_empty(self):
        return len(self.cart) == 0

    def items_for_checkout(self):
        product_ids = self.cart.keys()
        products_map = {
            str(p.id): p for p in Product.objects.filter(id__in=product_ids)
        }
        result = []
        for product_id, item in self.cart.items():
            product = products_map.get(product_id)
            if product is not None:
                result.append((product, item['quantity']))
        return result
