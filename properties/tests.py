import json
from pathlib import Path
import tempfile

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, Client, override_settings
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
        self.assertContains(response, '₹2,500')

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

    @override_settings(DEBUG=False)
    def test_image_url_uses_static_for_demo_images_when_debug_false(self):
        self.property1.image = 'properties/villa1.jpg'
        self.assertEqual(self.property1.image_url, '/static/images/properties/villa1.jpg')

    @override_settings(DEBUG=True)
    def test_image_url_preserves_media_url_when_debug_true(self):
        self.property1.image = 'properties/custom_uploaded_photo.jpg'
        self.assertEqual(self.property1.image_url, '/media/properties/custom_uploaded_photo.jpg')

    def _sample_export_record(self, **overrides):
        record = {
            'title': 'Sample Import Property',
            'description': 'Clean apartment.',
            'property_type': 'APARTMENT',
            'address': '10 MG Road, Bengaluru',
            'city': 'Bengaluru',
            'state': 'Karnataka',
            'postal_code': '560001',
            'monthly_rent': '25000.00',
            'security_deposit': '50000.00',
            'bedrooms': 2,
            'bathrooms': 2,
            'area_sqft': 1100,
            'image': 'properties/apartment1.jpg',
            'status': 'AVAILABLE',
        }
        record.update(overrides)
        return record

    def test_import_properties_blocks_intra_json_duplicates(self):
        initial_count = Property.objects.count()
        with tempfile.TemporaryDirectory() as tmpdir:
            # Duplicate on title + city (case-insensitive)
            dup_city_file = Path(tmpdir) / 'dup_city.json'
            dup_city_file.write_text(
                json.dumps({
                    'properties': [
                        self._sample_export_record(),
                        self._sample_export_record(
                            title=' sample import property ',
                            address='99 Different Address',
                            city='bengaluru',
                        ),
                    ]
                }),
                encoding='utf-8',
            )
            with self.assertRaisesMessage(CommandError, 'title/city'):
                call_command('import_properties', file=str(dup_city_file))
            self.assertEqual(Property.objects.count(), initial_count)

            # Duplicate on title + address (case-insensitive)
            dup_addr_file = Path(tmpdir) / 'dup_addr.json'
            dup_addr_file.write_text(
                json.dumps({
                    'properties': [
                        self._sample_export_record(),
                        self._sample_export_record(
                            title='SAMPLE IMPORT PROPERTY',
                            city='Mysuru',
                            address='10 mg road, bengaluru',
                        ),
                    ]
                }),
                encoding='utf-8',
            )
            with self.assertRaisesMessage(CommandError, 'title/address'):
                call_command('import_properties', file=str(dup_addr_file))
            self.assertEqual(Property.objects.count(), initial_count)

    def test_import_properties_blocks_missing_image_before_writes(self):
        initial_count = Property.objects.count()
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_img_file = Path(tmpdir) / 'missing_img.json'
            missing_img_file.write_text(
                json.dumps({
                    'properties': [
                        self._sample_export_record(title='Valid First Record'),
                        self._sample_export_record(
                            title='Broken Image Record',
                            image='properties/non_existent_file.jpg',
                        ),
                    ]
                }),
                encoding='utf-8',
            )
            with self.assertRaisesMessage(CommandError, 'Missing referenced property image file(s)'):
                call_command('import_properties', file=str(missing_img_file))
            self.assertEqual(Property.objects.count(), initial_count)
