from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import User

class DashboardTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(
            username='admin_dash',
            email='admin_dash@test.com',
            password='Password123!',
            role=User.Role.ADMIN,
            is_staff=True
        )
        self.tenant = User.objects.create_user(
            username='tenant_dash',
            email='tenant_dash@test.com',
            password='Password123!',
            role=User.Role.TENANT
        )

    def test_unauthenticated_redirect(self):
        response = self.client.get(reverse('dashboard:index'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:login'), response.url)

    def test_admin_dashboard_access(self):
        self.client.login(username='admin_dash', password='Password123!')
        response = self.client.get(reverse('dashboard:admin_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Executive Dashboard')
        self.assertContains(response, 'Portfolio Overview')

    def test_tenant_dashboard_access(self):
        self.client.login(username='tenant_dash', password='Password123!')
        response = self.client.get(reverse('dashboard:tenant_dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Hello, tenant_dash!')

    def test_tenant_cannot_access_admin_dashboard(self):
        self.client.login(username='tenant_dash', password='Password123!')
        response = self.client.get(reverse('dashboard:admin_dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard:tenant_dashboard'))
