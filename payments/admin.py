from django.contrib import admin
from .models import RentPayment

@admin.register(RentPayment)
class RentPaymentAdmin(admin.ModelAdmin):
    list_display = ('payment_code', 'tenant', 'property', 'billing_month', 'amount', 'due_date', 'status', 'payment_date')
    list_filter = ('status', 'billing_month', 'payment_method')
    search_fields = ('payment_code', 'tenant__first_name', 'tenant__last_name', 'property__title', 'transaction_reference')
    list_editable = ('status',)
