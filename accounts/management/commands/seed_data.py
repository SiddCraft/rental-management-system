import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from properties.models import Property
from applications.models import RentalApplication
from rentals.models import RentalAgreement
from payments.models import RentPayment

class Command(BaseCommand):
    help = 'Seeds database with realistic properties, tenants, leases, applications, and payments.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING("Starting Rental Management System seed process..."))

        # 1. Create Superuser / Administrator
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@rental.com',
                'first_name': 'Alex',
                'last_name': 'Mercer',
                'role': User.Role.ADMIN,
                'phone': '+91 9876543210',
                'address': 'Corporate HQ, Suite 400, Bengaluru, Karnataka, 560001',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123password')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS("Created Administrator: admin (password: admin123password)"))
        else:
            self.stdout.write("Admin user already exists.")

        # 2. Create Tenant Accounts
        tenants_data = [
            {
                'username': 'sarah@tenant.com',
                'email': 'sarah@tenant.com',
                'first_name': 'Sarah',
                'last_name': 'Jenkins',
                'phone': '+91 9988776655',
                'address': '123, Gachibowli Premium, Hyderabad, Telangana, 500032',
            },
            {
                'username': 'marcus@tenant.com',
                'email': 'marcus@tenant.com',
                'first_name': 'Marcus',
                'last_name': 'Vance',
                'phone': '+91 9876543211',
                'address': '45, Whitefield Modern Studio, Bengaluru, Karnataka, 560066',
            },
            {
                'username': 'elena@tenant.com',
                'email': 'elena@tenant.com',
                'first_name': 'Elena',
                'last_name': 'Rostova',
                'phone': '+91 9876543212',
                'address': '78, Andheri Executive Apt, Mumbai, Maharashtra, 400053',
            }
        ]

        tenants = {}
        for t in tenants_data:
            tenant, t_created = User.objects.get_or_create(
                username=t['username'],
                defaults={
                    'email': t['email'],
                    'first_name': t['first_name'],
                    'last_name': t['last_name'],
                    'phone': t['phone'],
                    'address': t['address'],
                    'role': User.Role.TENANT,
                    'is_active_tenant': True,
                }
            )
            if t_created:
                tenant.set_password('tenant123password')
                tenant.save()
                self.stdout.write(self.style.SUCCESS(f"Created Tenant: {tenant.email} (password: tenant123password)"))
            tenants[t['username']] = tenant

        # 3. Create Sample Properties
        properties_data = [
            {
                'title': 'Gachibowli Premium 2BHK Apartment',
                'description': 'Premium 2 BHK apartment with modern amenities, gated community, and close proximity to IT hubs.',
                'property_type': Property.PropertyType.APARTMENT,
                'address': 'Sector 5, Gachibowli',
                'city': 'Hyderabad',
                'state': 'Telangana',
                'postal_code': '500032',
                'monthly_rent': 15000.00,
                'security_deposit': 15000.00,
                'bedrooms': 2,
                'bathrooms': 2,
                'area_sqft': 1150,
                'status': Property.Status.AVAILABLE,
                'image': 'properties/apartment1.jpg',
            },
            {
                'title': 'Whitefield Modern Studio Apartment',
                'description': 'Compact studio perfect for young professionals, with high-speed internet and gym access.',
                'property_type': Property.PropertyType.STUDIO,
                'address': 'Whitefield Satellite Town',
                'city': 'Bengaluru',
                'state': 'Karnataka',
                'postal_code': '560066',
                'monthly_rent': 12000.00,
                'security_deposit': 12000.00,
                'bedrooms': 1,
                'bathrooms': 1,
                'area_sqft': 600,
                'status': Property.Status.AVAILABLE,
                'image': 'properties/studio1.jpg',
            },
            {
                'title': 'OMR Luxury Villa',
                'description': 'Spacious luxury villa near OMR corridor, with private pool and garden.',
                'property_type': Property.PropertyType.VILLA,
                'address': 'OMR Street 21',
                'city': 'Chennai',
                'state': 'Tamil Nadu',
                'postal_code': '600119',
                'monthly_rent': 25000.00,
                'security_deposit': 30000.00,
                'bedrooms': 4,
                'bathrooms': 3,
                'area_sqft': 3200,
                'status': Property.Status.AVAILABLE,
                'image': 'properties/villa1.jpg',
            },
            {
                'title': 'Hinjewadi Furnished Apartment',
                'description': 'Fully furnished 3 BHK apartment in Shinawad area, close to tech parks.',
                'property_type': Property.PropertyType.HOUSE,
                'address': 'Sector 18, Hinjewadi',
                'city': 'Pune',
                'state': 'Maharashtra',
                'postal_code': '411057',
                'monthly_rent': 20000.00,
                'security_deposit': 20000.00,
                'bedrooms': 3,
                'bathrooms': 2,
                'area_sqft': 2100,
                'status': Property.Status.AVAILABLE,
                'image': 'properties/house1.jpg',
            },
            {
                'title': 'Andheri Executive Apartment',
                'description': 'Executive apartment with 2 BHK, high-speed elevators, and city view.',
                'property_type': Property.PropertyType.APARTMENT,
                'address': 'Andheri East, Mumbai',
                'city': 'Mumbai',
                'state': 'Maharashtra',
                'postal_code': '400053',
                'monthly_rent': 18000.00,
                'security_deposit': 18000.00,
                'bedrooms': 2,
                'bathrooms': 2,
                'area_sqft': 1300,
                'status': Property.Status.AVAILABLE,
                'image': 'properties/apartment2.jpg',
            },
            {
                'title': 'Delhi Central Family House',
                'description': 'Spacious family house in central Delhi with garden and parking.',
                'property_type': Property.PropertyType.HOUSE,
                'address': 'Connaught Place, Block B',
                'city': 'Delhi',
                'state': 'Delhi',
                'postal_code': '110001',
                'monthly_rent': 30000.00,
                'security_deposit': 30000.00,
                'bedrooms': 3,
                'bathrooms': 2,
                'area_sqft': 1800,
                'status': Property.Status.AVAILABLE,
                'image': 'properties/house2.jpg',
            },
            {
                'title': 'University District Private Room',
                'description': 'Quiet, fully furnished private room in a shared house, utilities included.',
                'property_type': Property.PropertyType.ROOM,
                'address': 'University Campus, Room 3',
                'city': 'Bengaluru',
                'state': 'Karnataka',
                'postal_code': '560001',
                'monthly_rent': 8000.00,
                'security_deposit': 8000.00,
                'bedrooms': 1,
                'bathrooms': 1,
                'area_sqft': 320,
                'status': Property.Status.AVAILABLE,
                'image': 'properties/room1.jpg',
            }
        ]

        properties = {}
        for p in properties_data:
            prop, p_created = Property.objects.get_or_create(
                title=p['title'],
                defaults=p
            )
            properties[p['title']] = prop
            if p_created:
                self.stdout.write(f"Created Property: {prop.title} ({prop.status})")

        # 4. Create Rental Applications (use same logic as before, referencing first few properties)
        prop1 = properties['Gachibowli Premium 2BHK Apartment']
        prop2 = properties['Whitefield Modern Studio Apartment']
        prop3 = properties['OMR Luxury Villa']
        prop4 = properties['Hinjewadi Furnished Apartment']

        sarah = tenants['sarah@tenant.com']
        marcus = tenants['marcus@tenant.com']
        elena = tenants['elena@tenant.com']

        app1, _ = RentalApplication.objects.get_or_create(
            tenant=sarah,
            property=prop1,
            defaults={
                'requested_move_in_date': datetime.date(2026, 1, 1),
                'message': 'Software engineer looking for a comfortable home.',
                'status': RentalApplication.Status.APPROVED,
                'admin_notes': 'Approved after credit check.',
            }
        )

        app2, _ = RentalApplication.objects.get_or_create(
            tenant=marcus,
            property=prop3,
            defaults={
                'requested_move_in_date': datetime.date(2026, 3, 1),
                'message': 'Executive moving with family.',
                'status': RentalApplication.Status.APPROVED,
                'admin_notes': 'All documents verified.',
            }
        )

        app3, _ = RentalApplication.objects.get_or_create(
            tenant=elena,
            property=prop2,
            defaults={
                'requested_move_in_date': datetime.date(2026, 12, 1),
                'message': 'Researcher needing a quiet studio.',
                'status': RentalApplication.Status.PENDING,
                'admin_notes': 'Awaiting employer verification.',
            }
        )

        app4, _ = RentalApplication.objects.get_or_create(
            tenant=elena,
            property=prop4,
            defaults={
                'requested_move_in_date': datetime.date(2027, 1, 15),
                'message': 'Backup application for family stay.',
                'status': RentalApplication.Status.UNDER_REVIEW,
                'admin_notes': 'Under review.',
            }
        )
        self.stdout.write(self.style.SUCCESS("Created sample Rental Applications."))

        # 5. Create Rental Agreements
        agr1, _ = RentalAgreement.objects.get_or_create(
            agreement_code='AGR-HYD-2026-01',
            defaults={
                'tenant': sarah,
                'property': prop1,
                'application': app1,
                'start_date': datetime.date(2026, 1, 1),
                'end_date': datetime.date(2027, 1, 1),
                'monthly_rent': prop1.monthly_rent,
                'security_deposit': prop1.security_deposit,
                'status': RentalAgreement.Status.ACTIVE,
                'terms_and_conditions': 'Standard 12-month residential tenancy agreement.',
                'notes': '',
            }
        )

        agr2, _ = RentalAgreement.objects.get_or_create(
            agreement_code='AGR-CHN-2026-02',
            defaults={
                'tenant': marcus,
                'property': prop3,
                'application': app2,
                'start_date': datetime.date(2026, 3, 1),
                'end_date': datetime.date(2027, 3, 1),
                'monthly_rent': prop3.monthly_rent,
                'security_deposit': prop3.security_deposit,
                'status': RentalAgreement.Status.ACTIVE,
                'terms_and_conditions': 'Luxury villa lease agreement.',
                'notes': '',
            }
        )
        self.stdout.write(self.style.SUCCESS("Created active Rental Agreements."))

        # 6. Create Rent Payment Records (sample payments adjusted to INR)
        payments_data = [
            {
                'payment_code': 'PAY-2026-10-01',
                'agreement': agr1,
                'tenant': sarah,
                'property': prop1,
                'billing_month': 'October 2026',
                'amount': prop1.monthly_rent,
                'due_date': datetime.date(2026, 10, 1),
                'payment_date': datetime.date(2026, 10, 1),
                'payment_method': RentPayment.PaymentMethod.BANK_TRANSFER,
                'transaction_reference': 'INR-TRX-001',
                'status': RentPayment.Status.PAID,
                'notes': 'Paid on time.',
            },
            {
                'payment_code': 'PAY-2026-11-01',
                'agreement': agr1,
                'tenant': sarah,
                'property': prop1,
                'billing_month': 'November 2026',
                'amount': prop1.monthly_rent,
                'due_date': datetime.date(2026, 11, 1),
                'payment_date': datetime.date(2026, 11, 2),
                'payment_method': RentPayment.PaymentMethod.CREDIT_CARD,
                'transaction_reference': 'INR-TRX-002',
                'status': RentPayment.Status.PAID,
                'notes': 'Late by 1 day.',
            },
            {
                'payment_code': 'PAY-2026-12-01',
                'agreement': agr1,
                'tenant': sarah,
                'property': prop1,
                'billing_month': 'December 2026',
                'amount': prop1.monthly_rent,
                'due_date': datetime.date(2026, 12, 1),
                'payment_date': None,
                'payment_method': RentPayment.PaymentMethod.BANK_TRANSFER,
                'transaction_reference': '',
                'status': RentPayment.Status.PENDING,
                'notes': 'Upcoming payment.',
            },
            {
                'payment_code': 'PAY-2026-10-02',
                'agreement': agr2,
                'tenant': marcus,
                'property': prop3,
                'billing_month': 'October 2026',
                'amount': prop3.monthly_rent,
                'due_date': datetime.date(2026, 10, 1),
                'payment_date': datetime.date(2026, 10, 3),
                'payment_method': RentPayment.PaymentMethod.BANK_TRANSFER,
                'transaction_reference': 'INR-TRX-003',
                'status': RentPayment.Status.PAID,
                'notes': 'Paid.',
            },
            {
                'payment_code': 'PAY-2026-11-02',
                'agreement': agr2,
                'tenant': marcus,
                'property': prop3,
                'billing_month': 'November 2026',
                'amount': prop3.monthly_rent,
                'due_date': datetime.date(2026, 11, 1),
                'payment_date': None,
                'payment_method': RentPayment.PaymentMethod.BANK_TRANSFER,
                'transaction_reference': '',
                'status': RentPayment.Status.OVERDUE,
                'notes': 'Overdue.',
            }
        ]

        for p_info in payments_data:
            payment, _ = RentPayment.objects.get_or_create(
                payment_code=p_info['payment_code'],
                defaults=p_info
            )
        self.stdout.write(self.style.SUCCESS("Created sample Rent Payments."))
        self.stdout.write(self.style.SUCCESS("All seed data successfully generated!"))
