import sys
from django.core.management.base import BaseCommand
from django.db import transaction
from accounts.models import User

class Command(BaseCommand):
    help = 'Updates demo data to ensure Indian localisation (admin name, phone, address). Idempotent.'

    def handle(self, *args, **options):
        # Counters for summary
        users_updated = 0
        phones_fixed = 0
        address_fixed = 0
        with transaction.atomic():
            # Admin user (username='admin')
            try:
                admin = User.objects.get(username='admin')
            except User.DoesNotExist:
                self.stdout.write(self.style.ERROR('Admin user with username "admin" not found.'))
                sys.exit(1)

            # Desired admin name
            desired_first_name = 'RentalMS'
            desired_last_name = 'Administrator'
            fields_to_update = []
            if admin.first_name != desired_first_name:
                admin.first_name = desired_first_name
                fields_to_update.append('first_name')
            if admin.last_name != desired_last_name:
                admin.last_name = desired_last_name
                fields_to_update.append('last_name')
            # Phone – ensure it starts with +91 (no change if already correct)
            if admin.phone and not admin.phone.strip().startswith('+91'):
                # Strip any existing prefix and prepend +91
                cleaned = admin.phone.strip().lstrip('+').lstrip('1').strip()
                admin.phone = f'+91 {cleaned}'
                fields_to_update.append('phone')
                phones_fixed += 1
            # Address – ensure it contains Bengaluru, Karnataka (seed-data address is already correct)
            if admin.address and ('Bengaluru' not in admin.address or 'Karnataka' not in admin.address):
                admin.address = 'Corporate HQ, Suite 400, Bengaluru, Karnataka, 560001'
                fields_to_update.append('address')
                address_fixed += 1

            if fields_to_update:
                admin.save(update_fields=fields_to_update)
                users_updated += 1
                self.stdout.write(self.style.SUCCESS(f'Admin user updated fields: {", ".join(fields_to_update)}'))
            else:
                self.stdout.write('Admin user already correct – no changes made.')

            # Tenants – only ensure phone has +91 prefix; do not modify address if already Indian
            tenants = User.objects.filter(role=User.Role.TENANT)
            for tenant in tenants:
                if tenant.phone and not tenant.phone.strip().startswith('+91'):
                    cleaned = tenant.phone.strip().lstrip('+').lstrip('1').strip()
                    tenant.phone = f'+91 {cleaned}'
                    tenant.save(update_fields=['phone'])
                    phones_fixed += 1
                    self.stdout.write(f'Fixed phone for tenant {tenant.username}')

        # Summary output
        self.stdout.write('\n--- Update Summary ---')
        self.stdout.write(f'Admin records updated: {users_updated}')
        self.stdout.write(f'Phone numbers fixed: {phones_fixed}')
        self.stdout.write(f'Admin address corrected: {address_fixed}')
