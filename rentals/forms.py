from django import forms
from django.core.exceptions import ValidationError
from .models import RentalAgreement
from properties.models import Property
from accounts.models import User
from applications.models import RentalApplication

class RentalAgreementForm(forms.ModelForm):
    class Meta:
        model = RentalAgreement
        fields = [
            'tenant', 'property', 'application', 'start_date', 'end_date',
            'monthly_rent', 'security_deposit', 'status', 'terms_and_conditions', 'notes'
        ]
        widgets = {
            'tenant': forms.Select(attrs={'class': 'form-select'}),
            'property': forms.Select(attrs={'class': 'form-select'}),
            'application': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'monthly_rent': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'security_deposit': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'terms_and_conditions': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Standard lease terms and obligations.'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Internal notes.'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Limit tenant choices to users with TENANT role
        self.fields['tenant'].queryset = User.objects.filter(role=User.Role.TENANT).order_by('first_name', 'last_name')
        # Applications query
        self.fields['application'].queryset = RentalApplication.objects.filter(status=RentalApplication.Status.APPROVED).order_by('-applied_at')
        self.fields['application'].required = False

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        prop = cleaned_data.get('property')
        status = cleaned_data.get('status')

        if start_date and end_date and end_date <= start_date:
            self.add_error('end_date', "Agreement end date must be strictly after the start date.")

        if prop and status == RentalAgreement.Status.ACTIVE:
            qs = RentalAgreement.objects.filter(property=prop, status=RentalAgreement.Status.ACTIVE)
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('property', f"Property '{prop.title}' already has an active lease agreement.")

        return cleaned_data
