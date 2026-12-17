
(function () {
    'use strict';

    const SHOP = window.SHOP || {};
    const list = document.getElementById('cartItems');
    if (!list || !window.shopPostJSON) return;

    function formatMoney(value) {
        const number = Math.round(parseFloat(value) || 0);
        return number.toLocaleString('ru-RU') + '\u00a0₽';
    }

    function refresh(data) {
        window.shopUpdateCartBadge(data.count);

        const totalEl = document.getElementById('cartTotal');
        if (totalEl) totalEl.textContent = formatMoney(data.total);

        (data.items || []).forEach(function (item) {
            const row = list.querySelector('.cart-row[data-product-id="' + item.product_id + '"]');
            if (!row) return;
            const subtotal = row.querySelector('.js-cart-subtotal');
            if (subtotal) subtotal.textContent = formatMoney(item.subtotal);
            const input = row.querySelector('.js-cart-input');
            if (input) input.value = item.quantity;
        });
    }

    function handleUpdate(productId, quantity) {
        return window.shopPostJSON(SHOP.cartUpdateUrl, {
            product_id: productId,
            quantity: quantity
        })
            .then(function (data) {
                if (quantity <= 0) {
                    removeRow(productId);
                }
                refresh(data);
                if (!data.items || data.items.length === 0) {
                    window.location.reload();
                }
            })
            .catch(function (error) { window.showToast(error.message, 'error'); });
    }

    function handleRemove(productId) {
        return window.shopPostJSON(SHOP.cartRemoveUrl, { product_id: productId })
            .then(function (data) {
                removeRow(productId);
                refresh(data);
                window.showToast('Товар удалён из корзины', 'info');
                if (!data.items || data.items.length === 0) {
                    window.location.reload();
                }
            })
            .catch(function (error) { window.showToast(error.message, 'error'); });
    }

    function removeRow(productId) {
        const row = list.querySelector('.cart-row[data-product-id="' + productId + '"]');
        if (row) {
            row.style.transition = 'opacity .2s ease, transform .2s ease';
            row.style.opacity = '0';
            row.style.transform = 'translateX(-12px)';
            setTimeout(function () { row.remove(); }, 200);
        }
    }

    list.addEventListener('click', function (event) {
        const row = event.target.closest('.cart-row');
        if (!row) return;
        const productId = row.getAttribute('data-product-id');
        const input = row.querySelector('.js-cart-input');
        const max = parseInt(row.querySelector('.qty').getAttribute('data-max') || '999', 10);
        const current = parseInt(input.value, 10) || 0;

        if (event.target.closest('.js-cart-plus')) {
            if (current >= max) {
                window.showToast('Достигнут максимум по остаткам на складе', 'error');
                return;
            }
            handleUpdate(productId, current + 1);
        } else if (event.target.closest('.js-cart-minus')) {
            handleUpdate(productId, current - 1);
        } else if (event.target.closest('.js-cart-remove')) {
            handleRemove(productId);
        }
    });

    list.addEventListener('change', function (event) {
        const input = event.target.closest('.js-cart-input');
        if (!input) return;
        const row = input.closest('.cart-row');
        const productId = row.getAttribute('data-product-id');
        const max = parseInt(row.querySelector('.qty').getAttribute('data-max') || '999', 10);
        let value = parseInt(input.value, 10);
        if (isNaN(value) || value < 0) value = 0;
        if (value > max) value = max;
        handleUpdate(productId, value);
    });
})();
