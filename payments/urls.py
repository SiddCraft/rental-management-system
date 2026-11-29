from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('', views.payment_list_view, name='list'),
    path('create/', views.payment_create_view, name='create'),
    path('<int:pk>/', views.payment_detail_view, name='detail'),
    path('<int:pk>/mark-paid/', views.mark_paid_view, name='mark_paid'),
    path('my-payments/', views.my_payments_view, name='my_payments'),
]
