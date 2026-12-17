import json

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from catalog.models import Product

from .cart import Cart

def _cart_payload(cart):
    items = [
        {
            'product_id': item['product'].id,
            'title': item['product'].title,
            'quantity': item['quantity'],
            'price': str(item['price']),
            'subtotal': str(item['subtotal']),
            'stock': item['product'].stock_quantity,
            'image_url': item['product'].image_url,
        }
        for item in cart
    ]
    return {
        'count': len(cart),
        'total': str(cart.get_total_price()),
        'items': items,
    }

def _get_payload(request):
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body or '{}')
        except (ValueError, TypeError):
            return {}
    return request.POST.dict()

def cart_detail(request):
    cart = Cart(request)
    return render(request, 'cart/cart.html', {'cart': cart})

@require_POST
def cart_add(request):
    data = _get_payload(request)
    product_id = data.get('product_id')
    try:
        quantity = int(data.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(1, quantity)

    product = get_object_or_404(Product, id=product_id)

    if product.stock_quantity <= 0:
        return JsonResponse(
            {'ok': False, 'error': 'Товара нет в наличии'}, status=400
        )

    cart = Cart(request)
    cart.add(product, quantity=quantity)
    return JsonResponse({
        'ok': True,
        'message': f'«{product.title}» добавлен в корзину',
        **_cart_payload(cart),
    })

@require_POST
def cart_update(request):
    data = _get_payload(request)
    product_id = data.get('product_id')
    try:
        quantity = int(data.get('quantity', 1))
    except (TypeError, ValueError):
        quantity = 1
    quantity = max(0, quantity)

    product = get_object_or_404(Product, id=product_id)
    cart = Cart(request)
    cart.add(product, quantity=quantity, override_quantity=True)
    return JsonResponse({'ok': True, **_cart_payload(cart)})

@require_POST
def cart_remove(request):
    data = _get_payload(request)
    product_id = data.get('product_id')
    product = get_object_or_404(Product, id=product_id)
    cart = Cart(request)
    cart.remove(product)
    return JsonResponse({
        'ok': True,
        'message': f'«{product.title}» удалён из корзины',
        **_cart_payload(cart),
    })

def cart_count(request):
    cart = Cart(request)
    return JsonResponse({'count': len(cart)})

