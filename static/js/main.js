
(function () {
    'use strict';

    const SHOP = window.SHOP || {};

    function getCsrfToken() {
        if (SHOP.csrfToken) return SHOP.csrfToken;
        const meta = document.querySelector('meta[name="csrf-token"]');
        return meta ? meta.getAttribute('content') : '';
    }

    function postJSON(url, data) {
        return fetch(url, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCsrfToken(),
                'X-Requested-With': 'XMLHttpRequest'
            },
            body: JSON.stringify(data || {}),
            credentials: 'same-origin'
        }).then(function (response) {
            return response.json().catch(function () { return {}; })
                .then(function (json) {
                    if (!response.ok) {
                        throw new Error(json.error || 'Ошибка запроса');
                    }
                    return json;
                });
        });
    }
    window.shopPostJSON = postJSON;

    function showToast(message, type) {
        const container = document.getElementById('toastContainer');
        if (!container) return;
        const toast = document.createElement('div');
        toast.className = 'toast toast--' + (type || 'success');
        const dot = document.createElement('span');
        dot.className = 'toast__dot';
        const text = document.createElement('span');
        text.textContent = message;
        toast.appendChild(dot);
        toast.appendChild(text);
        container.appendChild(toast);
        requestAnimationFrame(function () { toast.classList.add('is-visible'); });
        setTimeout(function () {
            toast.classList.remove('is-visible');
            setTimeout(function () { toast.remove(); }, 320);
        }, 2900);
    }
    window.showToast = showToast;

    function updateCartBadge(count) {
        const badge = document.getElementById('cartCount');
        const inline = document.getElementById('cartCountInline');
        if (badge) {
            badge.textContent = count;
            badge.classList.remove('is-bump');
            void badge.offsetWidth;
            badge.classList.add('is-bump');
        }
        if (inline) inline.textContent = count;
    }
    window.shopUpdateCartBadge = updateCartBadge;

    function initBurger() {
        const burger = document.getElementById('burgerBtn');
        const nav = document.getElementById('mainNav');
        if (!burger || !nav) return;
        burger.addEventListener('click', function () {
            const isOpen = nav.classList.toggle('is-open');
            burger.classList.toggle('is-active', isOpen);
            burger.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        });
    }

    function initSteppers() {
        document.querySelectorAll('.qty').forEach(function (box) {
            const input = box.querySelector('.qty__input');
            if (!input) return;
            const max = parseInt(box.getAttribute('data-max') || input.getAttribute('max') || '999', 10);
            const min = parseInt(input.getAttribute('min') || '1', 10);

            function clamp(value) {
                if (isNaN(value)) value = min;
                return Math.max(min, Math.min(max, value));
            }
            const minus = box.querySelector('.js-qty-minus');
            const plus = box.querySelector('.js-qty-plus');
            if (minus) minus.addEventListener('click', function () {
                input.value = clamp(parseInt(input.value, 10) - 1);
            });
            if (plus) plus.addEventListener('click', function () {
                input.value = clamp(parseInt(input.value, 10) + 1);
            });
            input.addEventListener('change', function () {
                input.value = clamp(parseInt(input.value, 10));
            });
        });
    }

    function initAddToCart() {
        document.addEventListener('click', function (event) {
            const button = event.target.closest('.js-add-to-cart');
            if (!button) return;
            event.preventDefault();

            const productId = button.getAttribute('data-product-id');
            let quantity = 1;
            const qtySelector = button.getAttribute('data-qty-input');
            if (qtySelector) {
                const qtyInput = document.querySelector(qtySelector);
                if (qtyInput) quantity = parseInt(qtyInput.value, 10) || 1;
            }

            button.disabled = true;
            postJSON(SHOP.cartAddUrl, { product_id: productId, quantity: quantity })
                .then(function (data) {
                    updateCartBadge(data.count);
                    showToast(data.message || 'Товар добавлен в корзину', 'success');
                })
                .catch(function (error) {
                    showToast(error.message, 'error');
                })
                .finally(function () { button.disabled = false; });
        });
    }

    function setFieldError(field, message) {
        const group = field.closest('.form-group');
        if (!group) return;
        let errorEl = group.querySelector('.form-error');
        if (!errorEl) {
            errorEl = document.createElement('span');
            errorEl.className = 'form-error';
            group.appendChild(errorEl);
        }
        errorEl.textContent = message;
    }

    function validateForm(form) {
        let valid = true;
        form.querySelectorAll('.form-error').forEach(function (el) { el.textContent = ''; });

        form.querySelectorAll('input, textarea, select').forEach(function (field) {
            if (field.type === 'hidden' || field.type === 'submit') return;
            const value = (field.value || '').trim();
            const isRequired = field.hasAttribute('required');
            const minLength = parseInt(field.getAttribute('minlength') || '0', 10);
            const isEmail = field.type === 'email';

            if (isRequired && !value) {
                setFieldError(field, 'Поле обязательно для заполнения');
                valid = false;
                return;
            }
            if (value && isEmail && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
                setFieldError(field, 'Некорректный email');
                valid = false;
                return;
            }
            if (value && minLength && value.length < minLength) {
                setFieldError(field, 'Минимум ' + minLength + ' символов');
                valid = false;
            }
        });

        const p1 = form.querySelector('input[name="password1"]');
        const p2 = form.querySelector('input[name="password2"]');
        if (p1 && p2 && p1.value !== p2.value) {
            setFieldError(p2, 'Пароли не совпадают');
            valid = false;
        }
        return valid;
    }

    function initFormValidation() {
        document.querySelectorAll('form').forEach(function (form) {
            form.addEventListener('submit', function (event) {
                if (!validateForm(form)) {
                    event.preventDefault();
                    const firstError = form.querySelector('.form-error');
                    if (firstError) firstError.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            });
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        initBurger();
        initSteppers();
        initAddToCart();
        initFormValidation();
    });
})();

