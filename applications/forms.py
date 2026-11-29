from django import forms
from .models import RentalApplication

class TenantApplicationForm(forms.ModelForm):
    class Meta:
        model = RentalApplication
        fields = ['requested_move_in_date', 'message']
        widgets = {
            'requested_move_in_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Tell the property manager about your background, occupation, preferred move-in window, and any co-occupants.'}),
        }


class AdminApplicationReviewForm(forms.ModelForm):
    class Meta:
        model = RentalApplication
        fields = ['status', 'admin_notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'admin_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Internal notes on credit score, reference checks, or approval conditions.'}),
        }
