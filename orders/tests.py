import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from catalog.models import Category, Product

from .models import Order

User = get_user_model()

class ShopFlowTests(TestCase):

    def setUp(self):
        self.customer = User.objects.create_user(
            email='customer@test.ru',
            password='TestPass123',
            full_name='Тестовый Покупатель',
        )
        self.category = Category.objects.create(name='Тесты', slug='testy')
        self.product = Product.objects.create(
            category=self.category,
            title='Тестовый товар',
            description='Описание тестового товара',
            price=Decimal('1000.00'),
            stock_quantity=10,
            image_url='',
        )

    def test_catalog_and_search(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(
            self.client.get('/?category=testy&sort=price_asc').status_code, 200
        )
        self.assertEqual(self.client.get('/?q=тестовый').status_code, 200)

    def test_product_detail(self):
        response = self.client.get(f'/product/{self.product.pk}/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.title)

    def test_cart_add_via_json(self):
        response = self.client.post(
            '/cart/add/',
            data=json.dumps({'product_id': self.product.id, 'quantity': 2}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['count'], 2)

    def test_cart_quantity_limited_by_stock(self):
        response = self.client.post(
            '/cart/add/',
            data=json.dumps({'product_id': self.product.id, 'quantity': 999}),
            content_type='application/json',
        )
        self.assertEqual(response.json()['count'], self.product.stock_quantity)

    def test_checkout_creates_order_and_decrements_stock(self):
        self.client.login(email='customer@test.ru', password='TestPass123')
        self.client.post(
            '/cart/add/',
            data=json.dumps({'product_id': self.product.id, 'quantity': 3}),
            content_type='application/json',
        )
        response = self.client.post(
            '/checkout/', {'delivery_address': 'г. Москва, ул. Тест, д. 1'}
        )
        self.assertEqual(response.status_code, 302)

        order = Order.objects.get()
        self.assertEqual(order.user, self.customer)
        self.assertEqual(order.total_amount, Decimal('3000.00'))
        self.assertEqual(order.items.count(), 1)

        self.product.refresh_from_db()
        self.assertEqual(self.product.stock_quantity, 7)

        self.assertEqual(self.client.get('/cart/count/').json()['count'], 0)

    def test_checkout_requires_login(self):
        response = self.client.get('/checkout/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_order_detail_access_control(self):
        other = User.objects.create_user(
            email='other@test.ru', password='TestPass123', full_name='Другой'
        )
        order = Order.objects.create(
            user=self.customer, total_amount=Decimal('1000.00'),
            delivery_address='addr',
        )
        self.client.force_login(other)
        response = self.client.get(f'/orders/{order.pk}/')
        self.assertEqual(response.status_code, 302)

        self.client.force_login(self.customer)
        response = self.client.get(f'/orders/{order.pk}/')
        self.assertEqual(response.status_code, 200)

