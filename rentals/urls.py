from django.urls import path
from . import views

app_name = 'rentals'

urlpatterns = [
    path('', views.agreement_list_view, name='list'),
    path('create/', views.agreement_create_view, name='create'),
    path('<int:pk>/', views.agreement_detail_view, name='detail'),
    path('<int:pk>/terminate/', views.agreement_terminate_view, name='terminate'),
    path('my-rental/', views.my_rental_view, name='my_rental'),
]
