from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import CustomUser


class UserListTests(APITestCase):
    url = '/api/users/'

    def setUp(self):
        self.user = CustomUser.objects.create_user(
            username='tester', email='tester@example.com', password='Pass12345!'
        )

    def test_requires_authentication(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 401)

    def test_returns_users_for_authenticated_user(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        emails = [item['email'] for item in response.json()]
        self.assertIn('tester@example.com', emails)
        self.assertNotIn('password', response.json()[0])


class SeedUsersTests(APITestCase):
    def test_seed_is_idempotent(self):
        call_command('seed_users')
        count = CustomUser.objects.count()
        call_command('seed_users')
        self.assertEqual(CustomUser.objects.count(), count)
        self.assertTrue(CustomUser.objects.filter(email='admin@example.com').exists())
