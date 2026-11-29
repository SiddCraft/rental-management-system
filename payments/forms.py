from django import forms
from django.utils import timezone
from .models import RentPayment
from rentals.models import RentalAgreement

class RentPaymentForm(forms.ModelForm):
    class Meta:
        model = RentPayment
        fields = ['agreement', 'billing_month', 'amount', 'due_date', 'status', 'notes']
        widgets = {
            'agreement': forms.Select(attrs={'class': 'form-select'}),
            'billing_month': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. November 2026'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Optional invoice notes.'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Show active agreements
        self.fields['agreement'].queryset = RentalAgreement.objects.filter(
            status=RentalAgreement.Status.ACTIVE
        ).select_related('tenant', 'property')


class MarkPaidForm(forms.Form):
    payment_method = forms.ChoiceField(
        choices=RentPayment.PaymentMethod.choices,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    transaction_reference = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. TXN-984210 / Wire Ref'})
    )
    payment_date = forms.DateField(
        initial=timezone.localdate,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Receipt or verification notes'})
    )
