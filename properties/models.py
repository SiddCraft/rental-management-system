from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.db import models
from django.urls import reverse
from django.templatetags.static import static

class Property(models.Model):
    class PropertyType(models.TextChoices):
        APARTMENT = 'APARTMENT', 'Apartment'
        HOUSE = 'HOUSE', 'House'
        VILLA = 'VILLA', 'Villa'
        ROOM = 'ROOM', 'Room'
        STUDIO = 'STUDIO', 'Studio'
        COMMERCIAL = 'COMMERCIAL', 'Commercial'
        OTHER = 'OTHER', 'Other'

    class Status(models.TextChoices):
        AVAILABLE = 'AVAILABLE', 'Available'
        OCCUPIED = 'OCCUPIED', 'Occupied'
        MAINTENANCE = 'MAINTENANCE', 'Maintenance'

    title = models.CharField(max_length=200)
    description = models.TextField()
    property_type = models.CharField(
        max_length=20,
        choices=PropertyType.choices,
        default=PropertyType.APARTMENT
    )
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)

    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    security_deposit = models.DecimalField(max_digits=10, decimal_places=2)
    bedrooms = models.PositiveIntegerField(default=1)
    bathrooms = models.PositiveIntegerField(default=1)
    area_sqft = models.PositiveIntegerField(help_text="Area in square feet")

    image = models.ImageField(upload_to='properties/', null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.AVAILABLE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Property'
        verbose_name_plural = 'Properties'
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['property_type']),
            models.Index(fields=['city']),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_property_type_display()}) - {self.city}"

    def get_absolute_url(self):
        return reverse('properties:detail', kwargs={'pk': self.pk})

    @property
    def image_url(self):
        if self.image:
            image_name = getattr(self.image, 'name', '') or ''
            if not settings.DEBUG and image_name:
                filename = Path(image_name).name
                static_rel_path = f'images/properties/{filename}'
                static_root = getattr(settings, 'STATIC_ROOT', None)
                in_static_root = bool(
                    static_root and (Path(static_root) / static_rel_path).is_file()
                )
                if in_static_root or finders.find(static_rel_path):
                    return static(static_rel_path)
            try:
                return self.image.url
            except Exception:
                pass
        # Fallback to local default property image
        return static('images/properties/apartment1.jpg')

    @property
    def is_available(self):
        return self.status == self.Status.AVAILABLE
