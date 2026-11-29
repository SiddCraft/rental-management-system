from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_index_view, name='index'),
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('tenant-dashboard/', views.tenant_dashboard_view, name='tenant_dashboard'),
]
