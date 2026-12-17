from django.contrib.auth import get_user_model
from django.test import TestCase

User = get_user_model()

class AuthTests(TestCase):
    def test_register_creates_customer(self):
        response = self.client.post('/accounts/register/', {
            'full_name': 'Иван Иванов',
            'email': 'new@test.ru',
            'phone': '+7 (900) 000-00-00',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(email='new@test.ru')
        self.assertEqual(user.role, User.Role.CUSTOMER)
        self.assertTrue(user.check_password('StrongPass123'))

    def test_register_rejects_duplicate_email(self):
        User.objects.create_user(
            email='dup@test.ru', password='StrongPass123', full_name='Dup User'
        )
        response = self.client.post('/accounts/register/', {
            'full_name': 'Второй Пользователь',
            'email': 'dup@test.ru',
            'phone': '',
            'password1': 'StrongPass123',
            'password2': 'StrongPass123',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'уже существует')

    def test_login_with_email(self):
        User.objects.create_user(
            email='log@test.ru', password='StrongPass123', full_name='Log User'
        )
        response = self.client.post(
            '/accounts/login/',
            {'username': 'log@test.ru', 'password': 'StrongPass123'},
        )
        self.assertEqual(response.status_code, 302)

    def test_profile_requires_login(self):
        response = self.client.get('/accounts/profile/')
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_profile_update(self):
        user = User.objects.create_user(
            email='prof@test.ru', password='StrongPass123', full_name='Prof User'
        )
        self.client.force_login(user)
        response = self.client.post('/accounts/profile/', {
            'full_name': 'Обновлённое Имя',
            'phone': '+7 (999) 111-22-33',
            'default_address': 'г. Санкт-Петербург, ул. Новая, д. 7',
        })
        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertEqual(user.full_name, 'Обновлённое Имя')
        self.assertIn('Санкт-Петербург', user.default_address)

