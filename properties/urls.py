from django.urls import path
from . import views

app_name = 'properties'

urlpatterns = [
    path('', views.property_list_view, name='list'),
    path('browse/', views.tenant_browse_view, name='browse'),
    path('create/', views.property_create_view, name='create'),
    path('<int:pk>/', views.property_detail_view, name='detail'),
    path('<int:pk>/edit/', views.property_update_view, name='update'),
    path('<int:pk>/delete/', views.property_delete_view, name='delete'),
]
