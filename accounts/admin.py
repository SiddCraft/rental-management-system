from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'phone', 'is_active_tenant', 'is_staff')
    list_filter = ('role', 'is_active_tenant', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Rental System Profile', {
            'fields': ('role', 'phone', 'address', 'profile_picture', 'is_active_tenant')
        }),
    )
    search_fields = ('username', 'email', 'first_name', 'last_name', 'phone')
