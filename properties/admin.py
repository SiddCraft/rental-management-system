from django.contrib import admin
from .models import Property

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('title', 'property_type', 'city', 'monthly_rent', 'bedrooms', 'bathrooms', 'status', 'created_at')
    list_filter = ('status', 'property_type', 'city')
    search_fields = ('title', 'address', 'city', 'description')
    list_editable = ('status', 'monthly_rent')
