from django.urls import reverse
from rest_framework.test import APITestCase


class AuthenticationAPITests(APITestCase):
    payload = {'full_name': 'Aarav Sharma', 'email': 'aarav@example.com', 'mobile': '9876543210', 'password': 'Secure#123', 'confirm_password': 'Secure#123'}

    def test_registration_requires_strong_password_and_unique_email(self):
        weak = self.client.post(reverse('accounts:register'), {**self.payload, 'password': 'weak', 'confirm_password': 'weak'}, format='json')
        self.assertEqual(weak.status_code, 400)
        self.assertEqual(self.client.post(reverse('accounts:register'), self.payload, format='json').status_code, 201)
        duplicate = self.client.post(reverse('accounts:register'), {**self.payload, 'mobile': '9876543211'}, format='json')
        self.assertEqual(duplicate.status_code, 400)

    def test_login_profile_refresh_and_logout(self):
        self.client.post(reverse('accounts:register'), self.payload, format='json')
        login = self.client.post(reverse('accounts:login'), {'email': self.payload['email'], 'password': self.payload['password']}, format='json')
        self.assertIn('access', login.data)
        self.assertIn('foodhub_refresh', login.cookies)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        self.assertEqual(self.client.get(reverse('accounts:profile')).status_code, 200)
        self.assertIn('access', self.client.post(reverse('accounts:token-refresh'), {}, format='json').data)
        self.assertEqual(self.client.post(reverse('accounts:logout'), {}, format='json').status_code, 204)
