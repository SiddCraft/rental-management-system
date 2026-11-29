"""
URL configuration for Rental Management System project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

def root_redirect(request):
    if request.user.is_authenticated:
        if request.user.is_admin_user:
            return redirect('dashboard:admin_dashboard')
        return redirect('dashboard:tenant_dashboard')
    return redirect('properties:browse')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', root_redirect, name='root'),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('properties/', include('properties.urls', namespace='properties')),
    path('applications/', include('applications.urls', namespace='applications')),
    path('rentals/', include('rentals.urls', namespace='rentals')),
    path('payments/', include('payments.urls', namespace='payments')),
    path('reports/', include('reports.urls', namespace='reports')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
