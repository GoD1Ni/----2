from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product

User = get_user_model()

ADMIN_EMAIL = 'admin@shop.ru'
ADMIN_PASSWORD = 'Admin12345'
CUSTOMER_EMAIL = 'user@shop.ru'
CUSTOMER_PASSWORD = 'User12345'

CATEGORIES = [
    {'name': 'Смартфоны', 'slug': 'smartfony'},
    {'name': 'Ноутбуки', 'slug': 'noutbuki'},
    {'name': 'Наушники', 'slug': 'naushniki'},
    {'name': 'Аксессуары', 'slug': 'aksessuary'},
    {'name': 'Умный дом', 'slug': 'umnyj-dom'},
]

PRODUCTS = [
    ('smartfony', 'Смартфон iPhone 15 128 ГБ',
     'Флагман Apple с чипом A16 Bionic, дисплеем Super Retina XDR 6.1" '
     'и двойной камерой 48 Мп. Поддерживает USB-C и MagSafe.', '79990.00', 25),
    ('smartfony', 'Смартфон Samsung Galaxy S24 256 ГБ',
     'Компактный флагман с процессором Exynos 2400, экраном Dynamic AMOLED 2X '
     '120 Гц и продвинутыми ИИ-функциями Galaxy AI.', '74990.00', 18),
    ('smartfony', 'Смартфон Xiaomi Redmi Note 13 Pro',
     'Баланс цены и производительности: AMOLED 120 Гц, камера 200 Мп, '
     'аккумулятор 5100 мАч и быстрая зарядка 67 Вт.', '29990.00', 40),
    ('noutbuki', 'Ноутбук Apple MacBook Air 13 M3',
     'Тонкий и лёгкий ноутбук на чипе Apple M3, 8 ГБ объединённой памяти, '
     'SSD 256 ГБ. До 18 часов автономной работы.', '114990.00', 12),
    ('noutbuki', 'Игровой ноутбук ASUS ROG Strix G16',
     'Мощная игровая станция: Intel Core i7, NVIDIA GeForce RTX 4060, '
     '16 ГБ DDR5 и экран 165 Гц.', '154990.00', 7),
    ('noutbuki', 'Ноутбук Lenovo IdeaPad 3 15"',
     'Надёжный ноутбук для учёбы и работы: AMD Ryzen 5, 16 ГБ ОЗУ, '
     'SSD 512 ГБ и матовый Full HD экран.', '47990.00', 22),
    ('naushniki', 'Наушники Sony WH-1000XM5',
     'Беспроводные накладные наушники с лучшим в классе активным '
     'шумоподавлением и до 30 часов работы.', '34990.00', 30),
    ('naushniki', 'Наушники Apple AirPods Pro 2 (USB-C)',
     'Активное шумоподавление, адаптивный режим прозрачности и '
     'персонализированный пространственный звук.', '24990.00', 35),
    ('aksessuary', 'Беспроводная мышь Logitech MX Master 3S',
     'Эргономичная мышь для профессионалов: сенсор 8000 DPI, '
     'бесшумные кнопки и работа на любой поверхности.', '9990.00', 50),
    ('aksessuary', 'Внешний аккумулятор Anker PowerCore 20000',
     'Ёмкий павербанк на 20000 мАч с технологией PowerIQ и зарядкой '
     'двух устройств одновременно.', '4990.00', 60),
    ('umnyj-dom', 'Умная колонка Яндекс Станция Мини',
     'Компактная умная колонка с голосовым ассистентом Алиса, '
     'управлением умным домом и качественным звуком.', '8490.00', 45),
    ('umnyj-dom', 'Робот-пылесос Xiaomi Robot Vacuum S10',
     'Робот-пылесос с влажной уборкой, лидаром для навигации и '
     'управлением через приложение.', '27990.00', 15),
]

class Command(BaseCommand):
    help = 'Наполняет базу тестовыми данными (пользователи, категории, товары).'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING(
            'Наполнение базы тестовыми данными...'
        ))

        self._ensure_user(
            email=ADMIN_EMAIL,
            password=ADMIN_PASSWORD,
            full_name='Администратор Магазина',
            phone='+7 (999) 000-00-01',
            role=User.Role.ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        self._ensure_user(
            email=CUSTOMER_EMAIL,
            password=CUSTOMER_PASSWORD,
            full_name='Иван Иванов',
            phone='+7 (999) 000-00-02',
            role=User.Role.CUSTOMER,
            default_address='г. Москва, ул. Примерная, д. 1, кв. 10',
        )

        categories = {}
        for data in CATEGORIES:
            category, _ = Category.objects.get_or_create(
                slug=data['slug'], defaults={'name': data['name']}
            )
            categories[data['slug']] = category
        self.stdout.write(f'  Категорий: {len(categories)}')

        created_products = 0
        for index, row in enumerate(PRODUCTS, start=1):
            slug, title, description, price, stock = row
            _, created = Product.objects.get_or_create(
                title=title,
                defaults={
                    'category': categories[slug],
                    'description': description,
                    'price': Decimal(price),
                    'stock_quantity': stock,
                    'image_url': f'https://picsum.photos/seed/shop{index}/600/400',
                },
            )
            if created:
                created_products += 1
        self.stdout.write(
            f'  Товаров создано: {created_products} '
            f'(всего в базе: {Product.objects.count()})'
        )

        self._print_summary()

    def _ensure_user(self, email, password, full_name, role, **extra):
        user = User.objects.filter(email=email).first()
        if user is None:
            User.objects.create_user(
                email=email, password=password, full_name=full_name,
                role=role, **extra,
            )
            self.stdout.write(f'  Создан пользователь: {email}')
        else:
            self.stdout.write(f'  Пользователь уже существует: {email}')
        return user

    def _print_summary(self):
        line = '=' * 54
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(line))
        self.stdout.write(self.style.SUCCESS('  База успешно наполнена!'))
        self.stdout.write(self.style.SUCCESS(line))
        self.stdout.write('  Учётные данные для входа:')
        self.stdout.write(self.style.WARNING(
            f'   Администратор: {ADMIN_EMAIL} / {ADMIN_PASSWORD}'
        ))
        self.stdout.write(self.style.WARNING(
            f'   Покупатель:    {CUSTOMER_EMAIL} / {CUSTOMER_PASSWORD}'
        ))
        self.stdout.write('  Панель управления: /admin/')
        self.stdout.write(self.style.SUCCESS(line))

