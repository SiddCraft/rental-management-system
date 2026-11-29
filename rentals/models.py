from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone

class RentalAgreement(models.Model):
    class Status(models.TextChoices):
        UPCOMING = 'UPCOMING', 'Upcoming'
        ACTIVE = 'ACTIVE', 'Active'
        EXPIRED = 'EXPIRED', 'Expired'
        TERMINATED = 'TERMINATED', 'Terminated'

    agreement_code = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        help_text="Unique rental agreement reference code"
    )
    tenant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='rental_agreements'
    )
    property = models.ForeignKey(
        'properties.Property',
        on_delete=models.PROTECT,
        related_name='agreements'
    )
    application = models.ForeignKey(
        'applications.RentalApplication',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='agreement'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    monthly_rent = models.DecimalField(max_digits=10, decimal_places=2)
    security_deposit = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE
    )
    terms_and_conditions = models.TextField(
        blank=True,
        help_text="Standard lease terms, guidelines, or custom covenants."
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Rental Agreement'
        verbose_name_plural = 'Rental Agreements'

    def clean(self):
        super().clean()
        if self.start_date and self.end_date:
            if self.end_date <= self.start_date:
                raise ValidationError({"end_date": "Agreement end date must be after start date."})

        # Ensure no overlapping ACTIVE agreement for the same property
        if self.status == self.Status.ACTIVE:
            conflicting = RentalAgreement.objects.filter(
                property=self.property,
                status=self.Status.ACTIVE
            ).exclude(pk=self.pk)
            if conflicting.exists():
                raise ValidationError({
                    "property": f"Property '{self.property.title}' already has an active lease agreement with another tenant."
                })

    def save(self, *args, **kwargs):
        is_new = not self.pk
        if not self.agreement_code:
            import uuid
            self.agreement_code = f"AGR-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

        # Synchronize property status
        if self.status == self.Status.ACTIVE:
            if self.property.status != self.property.Status.OCCUPIED:
                self.property.status = self.property.Status.OCCUPIED
                self.property.save(update_fields=['status'])
        elif self.status in [self.Status.TERMINATED, self.Status.EXPIRED]:
            # If no other active lease exists, set property back to AVAILABLE
            other_active = RentalAgreement.objects.filter(
                property=self.property,
                status=self.Status.ACTIVE
            ).exclude(pk=self.pk).exists()
            if not other_active:
                self.property.status = self.property.Status.AVAILABLE
                self.property.save(update_fields=['status'])

    def __str__(self):
        return f"{self.agreement_code} - {self.tenant} ({self.property.title})"
