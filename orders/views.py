from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from cart.cart import Cart

from .models import Order
from .services import CheckoutError, create_order

@login_required
@require_http_methods(['GET', 'POST'])
def checkout(request):
    cart = Cart(request)
    if cart.is_empty():
        messages.warning(request, 'Ваша корзина пуста — сначала добавьте товары.')
        return redirect('cart:cart_detail')

    if request.method == 'POST':
        address = request.POST.get('delivery_address', '').strip()
        if not address:
            messages.error(request, 'Укажите адрес доставки.')
        else:
            try:
                order = create_order(request.user, cart, address)
            except CheckoutError as exc:
                messages.error(request, str(exc))
            else:
                cart.clear()
                messages.success(
                    request, f'Заказ №{order.pk} успешно оформлен! Спасибо за покупку.'
                )
                return redirect('orders:order_detail', pk=order.pk)

    context = {
        'cart': cart,
        'address': request.user.default_address,
    }
    return render(request, 'orders/checkout.html', context)

@login_required
def order_history(request):
    orders = (
        request.user.orders.prefetch_related('items__product').all()
    )
    return render(request, 'orders/order_history.html', {'orders': orders})

@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.prefetch_related('items__product'), pk=pk
    )

    if order.user_id != request.user.id and not request.user.is_admin_role:
        messages.error(request, 'У вас нет доступа к этому заказу.')
        return redirect('orders:order_history')

    return render(request, 'orders/order_detail.html', {'order': order})

