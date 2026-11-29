from django.test import TestCase, Client
from django.urls import reverse
from .models import User

class AuthenticationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='test_admin',
            email='admin@test.com',
            password='Password123!',
            role=User.Role.ADMIN,
            is_staff=True
        )
        self.tenant_user = User.objects.create_user(
            username='test_tenant',
            email='tenant@test.com',
            password='Password123!',
            role=User.Role.TENANT
        )

    def test_tenant_registration(self):
        response = self.client.post(reverse('accounts:register'), {
            'first_name': 'New',
            'last_name': 'Tenant',
            'email': 'newtenant@example.com',
            'phone': '1234567890',
            'password': 'Password123!',
            'confirm_password': 'Password123!',
        })
        self.assertEqual(response.status_code, 302)
        user = User.objects.filter(email='newtenant@example.com').first()
        self.assertIsNotNone(user)
        self.assertEqual(user.role, User.Role.TENANT)
        self.assertTrue(user.is_tenant_user)

    def test_duplicate_email_registration_fails(self):
        response = self.client.post(reverse('accounts:register'), {
            'first_name': 'Dupe',
            'last_name': 'User',
            'email': 'tenant@test.com',
            'phone': '1234567890',
            'password': 'Password123!',
            'confirm_password': 'Password123!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An account with this email address already exists.")

    def test_login_valid_credentials(self):
        response = self.client.post(reverse('accounts:login'), {
            'username_or_email': 'tenant@test.com',
            'password': 'Password123!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard:tenant_dashboard'))

    def test_login_invalid_credentials(self):
        response = self.client.post(reverse('accounts:login'), {
            'username_or_email': 'tenant@test.com',
            'password': 'WrongPassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid email/username or password")

    def test_logout(self):
        self.client.login(username='test_tenant', password='Password123!')
        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('accounts:login'))

    def test_tenant_cannot_access_admin_tenant_list(self):
        self.client.login(username='test_tenant', password='Password123!')
        response = self.client.get(reverse('accounts:tenant_list'))
        # Should redirect with permission warning
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard:tenant_dashboard'))

    def test_admin_can_access_tenant_list(self):
        self.client.login(username='test_admin', password='Password123!')
        response = self.client.get(reverse('accounts:tenant_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tenant Directory")
