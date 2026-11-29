from django.test import TestCase, Client
from django.urls import reverse
from .models import Property
from accounts.models import User

class PropertyTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_user(
            username='admin_prop',
            email='admin_prop@test.com',
            password='Password123!',
            role=User.Role.ADMIN,
            is_staff=True
        )
        self.tenant_user = User.objects.create_user(
            username='tenant_prop',
            email='tenant_prop@test.com',
            password='Password123!',
            role=User.Role.TENANT
        )
        self.property1 = Property.objects.create(
            title='Maple Grove Apartment',
            description='Lovely 2 bedroom in downtown.',
            property_type=Property.PropertyType.APARTMENT,
            address='123 Main St',
            city='Bellevue',
            state='WA',
            postal_code='98004',
            monthly_rent=2500.00,
            security_deposit=2500.00,
            bedrooms=2,
            bathrooms=2,
            area_sqft=1100,
            status=Property.Status.AVAILABLE
        )
        self.property2 = Property.objects.create(
            title='Secluded Mountain Cabin',
            description='Rustic cabin.',
            property_type=Property.PropertyType.HOUSE,
            address='456 Mountain Rd',
            city='Issaquah',
            state='WA',
            postal_code='98027',
            monthly_rent=3200.00,
            security_deposit=3200.00,
            bedrooms=3,
            bathrooms=2,
            area_sqft=1800,
            status=Property.Status.OCCUPIED
        )

    def test_tenant_browse_only_shows_available_properties(self):
        response = self.client.get(reverse('properties:browse'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Maple Grove Apartment')
        self.assertNotContains(response, 'Secluded Mountain Cabin')

    def test_property_search_and_filter(self):
        # Search by city
        response = self.client.get(reverse('properties:browse'), {'city': 'Bellevue'})
        self.assertContains(response, 'Maple Grove Apartment')

        # Filter by type
        response = self.client.get(reverse('properties:browse'), {'type': 'STUDIO'})
        self.assertNotContains(response, 'Maple Grove Apartment')

    def test_property_detail_view(self):
        response = self.client.get(reverse('properties:detail', kwargs={'pk': self.property1.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Maple Grove Apartment')
        self.assertContains(response, '$2,500.00')

    def test_admin_create_property(self):
        self.client.login(username='admin_prop', password='Password123!')
        response = self.client.post(reverse('properties:create'), {
            'title': 'New Luxury Villa',
            'description': 'Super luxurious with pool.',
            'property_type': 'VILLA',
            'address': '777 Ocean Way',
            'city': 'Seattle',
            'state': 'WA',
            'postal_code': '98101',
            'monthly_rent': 5500.00,
            'security_deposit': 5500.00,
            'bedrooms': 4,
            'bathrooms': 3,
            'area_sqft': 3500,
            'status': 'AVAILABLE',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Property.objects.filter(title='New Luxury Villa').exists())

    def test_tenant_cannot_create_property(self):
        self.client.login(username='tenant_prop', password='Password123!')
        response = self.client.get(reverse('properties:create'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard:tenant_dashboard'))

    def test_admin_delete_property(self):
        self.client.login(username='admin_prop', password='Password123!')
        prop_to_delete = Property.objects.create(
            title='Delete Me Unit',
            description='Will be removed.',
            property_type=Property.PropertyType.STUDIO,
            address='999 Delete St',
            city='Seattle',
            state='WA',
            postal_code='98101',
            monthly_rent=1000.00,
            security_deposit=1000.00,
            bedrooms=1,
            bathrooms=1,
            area_sqft=400,
            status=Property.Status.AVAILABLE
        )
        response = self.client.post(reverse('properties:delete', kwargs={'pk': prop_to_delete.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Property.objects.filter(pk=prop_to_delete.pk).exists())
