from django.contrib import admin
from .models import RentalApplication

@admin.register(RentalApplication)
class RentalApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'tenant', 'property', 'requested_move_in_date', 'status', 'applied_at')
    list_filter = ('status', 'applied_at')
    search_fields = ('tenant__username', 'tenant__email', 'property__title')
    list_editable = ('status',)
