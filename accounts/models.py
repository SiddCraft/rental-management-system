from django.db import models
from django.contrib.auth.models import AbstractUser
from django.templatetags.static import static

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrator'
        TENANT = 'TENANT', 'Tenant'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.TENANT,
        help_text="Designates the system role for this user."
    )
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='avatars/', null=True, blank=True)
    is_active_tenant = models.BooleanField(
        default=True,
        help_text="Designates whether this tenant account is currently active."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_joined']
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    @property
    def is_admin_user(self):
        return self.role == self.Role.ADMIN or self.is_superuser or self.is_staff

    @property
    def is_tenant_user(self):
        return self.role == self.Role.TENANT

    @property
    def avatar_url(self):
        if self.profile_picture:
            try:
                return self.profile_picture.url
            except Exception:
                pass
        if self.is_admin_user:
            return static('images/avatars/admin-avatar.jpg')
        return static('images/avatars/tenant-avatar.jpg')

    def __str__(self):
        full_name = self.get_full_name()
        return full_name if full_name else self.username
