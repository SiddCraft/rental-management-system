from django.contrib import admin
from .models import RentalAgreement

@admin.register(RentalAgreement)
class RentalAgreementAdmin(admin.ModelAdmin):
    list_display = ('agreement_code', 'tenant', 'property', 'start_date', 'end_date', 'monthly_rent', 'status', 'created_at')
    list_filter = ('status', 'start_date', 'end_date')
    search_fields = ('agreement_code', 'tenant__first_name', 'tenant__last_name', 'property__title')
    list_editable = ('status',)
