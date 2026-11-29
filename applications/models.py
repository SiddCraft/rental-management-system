from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError

class RentalApplication(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        UNDER_REVIEW = 'UNDER_REVIEW', 'Under Review'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'
        WITHDRAWN = 'WITHDRAWN', 'Withdrawn'

    tenant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rental_applications'
    )
    property = models.ForeignKey(
        'properties.Property',
        on_delete=models.CASCADE,
        related_name='applications'
    )
    requested_move_in_date = models.DateField()
    message = models.TextField(
        blank=True,
        help_text="Provide any relevant details, employer info, or notes for the landlord."
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    admin_notes = models.TextField(
        blank=True,
        help_text="Internal notes for administrators regarding this application."
    )
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-applied_at']
        verbose_name = 'Rental Application'
        verbose_name_plural = 'Rental Applications'

    def clean(self):
        super().clean()
        # Prevent applications if property is not available (for new applications)
        if hasattr(self, 'property') and self.property_id:
            if not self.property.is_available and not self.pk:
                raise ValidationError("This property is currently not available for rental applications.")
            if hasattr(self, 'tenant') and self.tenant_id and not self.pk:
                active_statuses = [self.Status.PENDING, self.Status.UNDER_REVIEW, self.Status.APPROVED]
                existing = RentalApplication.objects.filter(
                    tenant=self.tenant,
                    property=self.property,
                    status__in=active_statuses
                ).exists()
                if existing:
                    raise ValidationError("You already have an active application pending for this property.")

    def __str__(self):
        return f"App #{self.id} - {self.tenant} for {self.property.title} ({self.get_status_display()})"
