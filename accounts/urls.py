from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),

    # Admin tenant management endpoints
    path('tenants/', views.tenant_list_view, name='tenant_list'),
    path('tenants/<int:pk>/', views.tenant_detail_view, name='tenant_detail'),
    path('tenants/<int:pk>/toggle-status/', views.tenant_toggle_status_view, name='tenant_toggle_status'),
]
