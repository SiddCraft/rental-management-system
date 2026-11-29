import datetime
from django.test import TestCase, Client
from django.urls import reverse
from properties.models import Property
from accounts.models import User
from applications.models import RentalApplication

class ApplicationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(
            username='admin_app',
            email='admin_app@test.com',
            password='Password123!',
            role=User.Role.ADMIN,
            is_staff=True
        )
        self.tenant = User.objects.create_user(
            username='tenant_app',
            email='tenant_app@test.com',
            password='Password123!',
            role=User.Role.TENANT
        )
        self.other_tenant = User.objects.create_user(
            username='other_tenant',
            email='other_tenant@test.com',
            password='Password123!',
            role=User.Role.TENANT
        )
        self.available_property = Property.objects.create(
            title='Parkside Condo',
            description='Sunny condo.',
            property_type=Property.PropertyType.APARTMENT,
            address='100 Park Ave',
            city='Seattle',
            state='WA',
            postal_code='98101',
            monthly_rent=2000.00,
            security_deposit=2000.00,
            bedrooms=2,
            bathrooms=1,
            area_sqft=900,
            status=Property.Status.AVAILABLE
        )
        self.occupied_property = Property.objects.create(
            title='Occupied Manor',
            description='Not available.',
            property_type=Property.PropertyType.HOUSE,
            address='200 Manor Rd',
            city='Seattle',
            state='WA',
            postal_code='98101',
            monthly_rent=3500.00,
            security_deposit=3500.00,
            bedrooms=3,
            bathrooms=2,
            area_sqft=2000,
            status=Property.Status.OCCUPIED
        )

    def test_tenant_can_apply_for_available_property(self):
        self.client.login(username='tenant_app', password='Password123!')
        response = self.client.post(
            reverse('applications:apply', kwargs={'property_pk': self.available_property.pk}),
            {
                'requested_move_in_date': '2026-12-01',
                'message': 'Good credit and stable job.',
            }
        )
        self.assertEqual(response.status_code, 302)
        app = RentalApplication.objects.filter(tenant=self.tenant, property=self.available_property).first()
        self.assertIsNotNone(app)
        self.assertEqual(app.status, RentalApplication.Status.PENDING)

    def test_cannot_apply_for_occupied_property(self):
        self.client.login(username='tenant_app', password='Password123!')
        response = self.client.post(
            reverse('applications:apply', kwargs={'property_pk': self.occupied_property.pk}),
            {
                'requested_move_in_date': '2026-12-01',
                'message': 'Want this house.',
            }
        )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(RentalApplication.objects.filter(tenant=self.tenant, property=self.occupied_property).exists())

    def test_duplicate_active_application_prevented(self):
        RentalApplication.objects.create(
            tenant=self.tenant,
            property=self.available_property,
            requested_move_in_date=datetime.date(2026, 12, 1),
            status=RentalApplication.Status.PENDING
        )
        self.client.login(username='tenant_app', password='Password123!')
        # Attempt second application
        response = self.client.get(reverse('applications:apply', kwargs={'property_pk': self.available_property.pk}))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('applications:my_applications'))

    def test_tenant_data_isolation(self):
        # Create application for other_tenant
        app = RentalApplication.objects.create(
            tenant=self.other_tenant,
            property=self.available_property,
            requested_move_in_date=datetime.date(2026, 12, 1),
            status=RentalApplication.Status.PENDING
        )
        # Log in as self.tenant
        self.client.login(username='tenant_app', password='Password123!')
        response = self.client.get(reverse('applications:my_applications'))
        self.assertNotContains(response, f"#APP-{app.id}")

    def test_admin_review_application(self):
        app = RentalApplication.objects.create(
            tenant=self.tenant,
            property=self.available_property,
            requested_move_in_date=datetime.date(2026, 12, 1),
            status=RentalApplication.Status.PENDING
        )
        self.client.login(username='admin_app', password='Password123!')
        response = self.client.post(
            reverse('applications:detail', kwargs={'pk': app.pk}),
            {
                'status': 'APPROVED',
                'admin_notes': 'Verified references and approved.',
            }
        )
        self.assertEqual(response.status_code, 302)
        app.refresh_from_db()
        self.assertEqual(app.status, RentalApplication.Status.APPROVED)
        self.assertEqual(app.admin_notes, 'Verified references and approved.')
