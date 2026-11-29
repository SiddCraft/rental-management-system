import datetime
from django.test import TestCase, Client
from django.urls import reverse
from django.core.exceptions import ValidationError
from properties.models import Property
from accounts.models import User
from rentals.models import RentalAgreement

class RentalAgreementTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(
            username='admin_rent',
            email='admin_rent@test.com',
            password='Password123!',
            role=User.Role.ADMIN,
            is_staff=True
        )
        self.tenant = User.objects.create_user(
            username='tenant_rent',
            email='tenant_rent@test.com',
            password='Password123!',
            role=User.Role.TENANT
        )
        self.property = Property.objects.create(
            title='Hillside Haven',
            description='Charming bungalow.',
            property_type=Property.PropertyType.HOUSE,
            address='88 Hill St',
            city='Seattle',
            state='WA',
            postal_code='98101',
            monthly_rent=2800.00,
            security_deposit=2800.00,
            bedrooms=3,
            bathrooms=2,
            area_sqft=1600,
            status=Property.Status.AVAILABLE
        )

    def test_agreement_creation_sets_property_occupied(self):
        self.assertEqual(self.property.status, Property.Status.AVAILABLE)
        agreement = RentalAgreement.objects.create(
            tenant=self.tenant,
            property=self.property,
            start_date=datetime.date(2026, 1, 1),
            end_date=datetime.date(2027, 1, 1),
            monthly_rent=2800.00,
            security_deposit=2800.00,
            status=RentalAgreement.Status.ACTIVE
        )
        self.property.refresh_from_db()
        self.assertEqual(self.property.status, Property.Status.OCCUPIED)

    def test_agreement_termination_resets_property_available(self):
        agreement = RentalAgreement.objects.create(
            tenant=self.tenant,
            property=self.property,
            start_date=datetime.date(2026, 1, 1),
            end_date=datetime.date(2027, 1, 1),
            monthly_rent=2800.00,
            security_deposit=2800.00,
            status=RentalAgreement.Status.ACTIVE
        )
        self.client.login(username='admin_rent', password='Password123!')
        response = self.client.post(reverse('rentals:terminate', kwargs={'pk': agreement.pk}))
        self.assertEqual(response.status_code, 302)
        agreement.refresh_from_db()
        self.property.refresh_from_db()
        self.assertEqual(agreement.status, RentalAgreement.Status.TERMINATED)
        self.assertEqual(self.property.status, Property.Status.AVAILABLE)

    def test_invalid_date_range_validation(self):
        # End date before start date
        agreement = RentalAgreement(
            tenant=self.tenant,
            property=self.property,
            start_date=datetime.date(2026, 5, 1),
            end_date=datetime.date(2026, 4, 1),
            monthly_rent=2800.00,
            security_deposit=2800.00,
            status=RentalAgreement.Status.ACTIVE
        )
        with self.assertRaises(ValidationError):
            agreement.clean()

    def test_tenant_can_view_own_rental(self):
        RentalAgreement.objects.create(
            agreement_code='AGR-TEST-01',
            tenant=self.tenant,
            property=self.property,
            start_date=datetime.date(2026, 1, 1),
            end_date=datetime.date(2027, 1, 1),
            monthly_rent=2800.00,
            security_deposit=2800.00,
            status=RentalAgreement.Status.ACTIVE
        )
        self.client.login(username='tenant_rent', password='Password123!')
        response = self.client.get(reverse('rentals:my_rental'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'AGR-TEST-01')
        self.assertContains(response, 'Hillside Haven')
