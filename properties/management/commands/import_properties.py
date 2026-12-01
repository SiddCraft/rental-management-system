"""Safely import Property records from JSON export without overwriting existing data."""

from decimal import Decimal
import json
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q

from properties.models import Property

DEFAULT_EXPORT_FILE = (
    Path(settings.BASE_DIR) / "properties" / "data" / "properties_export.json"
)

REQUIRED_FIELDS = (
    "title",
    "description",
    "property_type",
    "address",
    "city",
    "state",
    "postal_code",
    "monthly_rent",
    "security_deposit",
    "bedrooms",
    "bathrooms",
    "area_sqft",
    "status",
)


class Command(BaseCommand):
    help = (
        "Import Property records from a JSON export safely without overwriting "
        "existing records, forcing primary keys, or modifying user accounts."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            default=str(DEFAULT_EXPORT_FILE),
            help="Path to the exported properties JSON file.",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Simulate the import and report duplicates/inserts without writing to the database.",
        )

    def _load_records(self, file_path):
        path = Path(file_path)
        if not path.is_file():
            raise CommandError(f"Export file not found: {path}")

        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise CommandError(f"Invalid JSON in {path}: {exc}") from exc

        records = payload.get("properties")
        if not isinstance(records, list):
            raise CommandError("Invalid export format: expected a 'properties' list.")
        return records

    def _validate_records(self, records):
        valid_types = {choice[0] for choice in Property.PropertyType.choices}
        valid_statuses = {choice[0] for choice in Property.Status.choices}
        media_root = Path(settings.MEDIA_ROOT)
        verified_images = 0
        missing_images = []
        seen_title_city = {}
        seen_title_address = {}

        for idx, item in enumerate(records, start=1):
            missing_keys = [key for key in REQUIRED_FIELDS if key not in item]
            if missing_keys:
                raise CommandError(
                    f"Record #{idx} is missing required fields: {', '.join(missing_keys)}"
                )
            if item["property_type"] not in valid_types:
                raise CommandError(
                    f"Record #{idx} ({item['title']}) has invalid property_type: {item['property_type']}"
                )
            if item["status"] not in valid_statuses:
                raise CommandError(
                    f"Record #{idx} ({item['title']}) has invalid status: {item['status']}"
                )

            title_norm = item["title"].strip().casefold()
            city_norm = item["city"].strip().casefold()
            address_norm = item["address"].strip().casefold()

            title_city_key = (title_norm, city_norm)
            if title_city_key in seen_title_city:
                prev_idx = seen_title_city[title_city_key]
                raise CommandError(
                    f"Duplicate entry in export file at record #{idx} "
                    f"('{item['title']}' in '{item['city']}'): "
                    f"matches record #{prev_idx} on title/city."
                )

            title_address_key = (title_norm, address_norm)
            if title_address_key in seen_title_address:
                prev_idx = seen_title_address[title_address_key]
                raise CommandError(
                    f"Duplicate entry in export file at record #{idx} "
                    f"('{item['title']}' at '{item['address']}'): "
                    f"matches record #{prev_idx} on title/address."
                )

            seen_title_city[title_city_key] = idx
            seen_title_address[title_address_key] = idx

            image_rel = (item.get("image") or "").strip()
            if image_rel:
                if (media_root / image_rel).is_file():
                    verified_images += 1
                else:
                    missing_images.append((idx, item["title"], image_rel))

        if missing_images:
            missing_desc = "; ".join(
                f"#{idx} '{title}' -> '{image_rel}'"
                for idx, title, image_rel in missing_images
            )
            raise CommandError(
                f"Missing referenced property image file(s) under {media_root}: {missing_desc}"
            )

        return verified_images

    def _find_duplicate(self, item):
        title = item["title"].strip()
        city = item["city"].strip()
        address = item["address"].strip()
        return (
            Property.objects.filter(
                (Q(title__iexact=title) & Q(city__iexact=city))
                | (Q(title__iexact=title) & Q(address__iexact=address))
            )
            .order_by("id")
            .first()
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        export_file = options["file"]

        records = self._load_records(export_file)
        verified_images = self._validate_records(records)

        if dry_run:
            self.stdout.write(
                self.style.WARNING("[DRY-RUN] No database changes will be committed.")
            )

        self.stdout.write(f"Loaded {len(records)} property record(s) from {export_file}")
        self.stdout.write(f"Image verification: {verified_images} file(s) found under MEDIA_ROOT")

        created_count = 0
        skipped_count = 0

        with transaction.atomic():
            for item in records:
                existing = self._find_duplicate(item)
                if existing is not None:
                    skipped_count += 1
                    self.stdout.write(
                        f"  [SKIP] Duplicate exists (ID {existing.id}): "
                        f"{existing.title} ({existing.city})"
                    )
                    continue

                if dry_run:
                    created_count += 1
                    self.stdout.write(
                        f"  [WOULD CREATE] {item['title']} | {item['city']} | {item['status']}"
                    )
                    continue

                prop = Property.objects.create(
                    title=item["title"],
                    description=item["description"],
                    property_type=item["property_type"],
                    address=item["address"],
                    city=item["city"],
                    state=item["state"],
                    postal_code=item["postal_code"],
                    monthly_rent=Decimal(str(item["monthly_rent"])),
                    security_deposit=Decimal(str(item["security_deposit"])),
                    bedrooms=int(item["bedrooms"]),
                    bathrooms=int(item["bathrooms"]),
                    area_sqft=int(item["area_sqft"]),
                    image=item.get("image") or None,
                    status=item["status"],
                )
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f"  [CREATED ID {prop.id}] {prop.title} | {prop.city} | {prop.status}"
                    )
                )

        action_label = "Would create" if dry_run else "Created"
        skip_label = "Would skip" if dry_run else "Skipped duplicates"
        self.stdout.write("\n--- Import Summary ---")
        self.stdout.write(f"Total records in export: {len(records)}")
        self.stdout.write(f"{action_label}: {created_count}")
        self.stdout.write(f"{skip_label}: {skipped_count}")
        self.stdout.write(f"Verified images: {verified_images}/{len(records)}")
