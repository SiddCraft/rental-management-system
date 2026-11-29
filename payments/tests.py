import datetime
from django.test import TestCase, Client
from django.urls import reverse
from properties.models import Property
from accounts.models import User
from rentals.models import RentalAgreement
from payments.models import RentPayment

class PaymentTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(
            username='admin_pay',
            email='admin_pay@test.com',
            password='Password123!',
            role=User.Role.ADMIN,
            is_staff=True
        )
        self.tenant = User.objects.create_user(
            username='tenant_pay',
            email='tenant_pay@test.com',
            password='Password123!',
            role=User.Role.TENANT
        )
        self.other_tenant = User.objects.create_user(
            username='other_tenant_pay',
            email='other_pay@test.com',
            password='Password123!',
            role=User.Role.TENANT
        )
        self.property = Property.objects.create(
            title='Sunset Studio',
            description='Cozy studio.',
            property_type=Property.PropertyType.STUDIO,
            address='123 Studio Way',
            city='Seattle',
            state='WA',
            postal_code='98101',
            monthly_rent=1500.00,
            security_deposit=1500.00,
            bedrooms=1,
            bathrooms=1,
            area_sqft=500,
            status=Property.Status.OCCUPIED
        )
        self.agreement = RentalAgreement.objects.create(
            agreement_code='AGR-PAY-01',
            tenant=self.tenant,
            property=self.property,
            start_date=datetime.date(2026, 1, 1),
            end_date=datetime.date(2027, 1, 1),
            monthly_rent=1500.00,
            security_deposit=1500.00,
            status=RentalAgreement.Status.ACTIVE
        )

    def test_payment_creation_and_fields(self):
        payment = RentPayment.objects.create(
            agreement=self.agreement,
            tenant=self.tenant,
            property=self.property,
            billing_month='Nov 2026',
            amount=1500.00,
            due_date=datetime.date(2026, 11, 1),
            status=RentPayment.Status.PENDING
        )
        self.assertIsNotNone(payment.payment_code)
        self.assertEqual(payment.tenant, self.tenant)
        self.assertEqual(payment.property, self.property)

    def test_mark_payment_as_paid(self):
        payment = RentPayment.objects.create(
            agreement=self.agreement,
            tenant=self.tenant,
            property=self.property,
            billing_month='Nov 2026',
            amount=1500.00,
            due_date=datetime.date(2026, 11, 1),
            status=RentPayment.Status.PENDING
        )
        self.client.login(username='admin_pay', password='Password123!')
        response = self.client.post(reverse('payments:mark_paid', kwargs={'pk': payment.pk}), {
            'payment_method': 'BANK_TRANSFER',
            'transaction_reference': 'WIRE-999',
            'payment_date': '2026-11-02',
            'notes': 'Verified with bank receipt.',
        })
        self.assertEqual(response.status_code, 302)
        payment.refresh_from_db()
        self.assertEqual(payment.status, RentPayment.Status.PAID)
        self.assertEqual(payment.transaction_reference, 'WIRE-999')
        self.assertEqual(payment.payment_date, datetime.date(2026, 11, 2))

    def test_tenant_cannot_view_other_tenant_payment(self):
        payment = RentPayment.objects.create(
            agreement=self.agreement,
            tenant=self.tenant,
            property=self.property,
            billing_month='Nov 2026',
            amount=1500.00,
            due_date=datetime.date(2026, 11, 1),
            status=RentPayment.Status.PENDING
        )
        # Login as other_tenant
        self.client.login(username='other_tenant_pay', password='Password123!')
        response = self.client.get(reverse('payments:detail', kwargs={'pk': payment.pk}))
        # Redirected with access denied
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('payments:my_payments'))

    def test_auto_overdue_calculation(self):
        # Due date in past
        past_due_date = datetime.date.today() - datetime.timedelta(days=10)
        payment = RentPayment.objects.create(
            agreement=self.agreement,
            tenant=self.tenant,
            property=self.property,
            billing_month='Past Month 2026',
            amount=1500.00,
            due_date=past_due_date,
            status=RentPayment.Status.PENDING
        )
        self.assertEqual(payment.status, RentPayment.Status.OVERDUE)
