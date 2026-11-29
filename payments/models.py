from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
import uuid
import builtins

class RentPayment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PAID = 'PAID', 'Paid'
        OVERDUE = 'OVERDUE', 'Overdue'

    class PaymentMethod(models.TextChoices):
        BANK_TRANSFER = 'BANK_TRANSFER', 'Bank Transfer'
        CREDIT_CARD = 'CREDIT_CARD', 'Credit Card'
        CASH = 'CASH', 'Cash'
        CHECK = 'CHECK', 'Check'
        ONLINE_PORTAL = 'ONLINE_PORTAL', 'Online Portal'
        OTHER = 'OTHER', 'Other'

    payment_code = models.CharField(
        max_length=50,
        unique=True,
        blank=True,
        help_text="Unique transaction or payment voucher code"
    )
    agreement = models.ForeignKey(
        'rentals.RentalAgreement',
        on_delete=models.CASCADE,
        related_name='payments'
    )
    tenant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='rent_payments'
    )
    property = models.ForeignKey(
        'properties.Property',
        on_delete=models.CASCADE,
        related_name='payments'
    )
    billing_month = models.CharField(
        max_length=20,
        help_text="Billing period (e.g. 'Nov 2026' or '2026-11')"
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    due_date = models.DateField()
    payment_date = models.DateField(null=True, blank=True)
    payment_method = models.CharField(
        max_length=30,
        choices=PaymentMethod.choices,
        default=PaymentMethod.BANK_TRANSFER,
        blank=True
    )
    transaction_reference = models.CharField(max_length=100, blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-due_date', '-created_at']
        verbose_name = 'Rent Payment'
        verbose_name_plural = 'Rent Payments'
        constraints = [
            models.UniqueConstraint(
                fields=['agreement', 'billing_month'],
                name='unique_rent_payment_per_agreement_month'
            )
        ]

    def clean(self):
        super().clean()
        if self.amount is not None and self.amount <= 0:
            raise ValidationError({'amount': "Rent payment amount must be greater than zero."})

    def save(self, *args, **kwargs):
        if not self.payment_code:
            self.payment_code = f"PAY-{uuid.uuid4().hex[:8].upper()}"

        # Populate tenant and property from agreement if not assigned
        if self.agreement:
            if not self.tenant_id:
                self.tenant = self.agreement.tenant
            if not self.property_id:
                self.property = self.agreement.property

        # Auto-update status to OVERDUE if pending and past due date
        today = timezone.localdate()
        if self.status == self.Status.PENDING and self.due_date and self.due_date < today:
            self.status = self.Status.OVERDUE

        super().save(*args, **kwargs)

    @builtins.property
    def is_paid(self):
        return self.status == self.Status.PAID

    def mark_as_paid(self, method=PaymentMethod.BANK_TRANSFER, reference='', paid_date=None):
        self.status = self.Status.PAID
        self.payment_method = method
        self.transaction_reference = reference
        self.payment_date = paid_date or timezone.localdate()
        self.save()

    def __str__(self):
        return f"{self.payment_code} - {self.tenant} (${self.amount}) [{self.get_status_display()}]"
