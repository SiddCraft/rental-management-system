from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    path('', views.application_list_view, name='list'),
    path('apply/<int:property_pk>/', views.application_submit_view, name='apply'),
    path('my-applications/', views.my_applications_view, name='my_applications'),
    path('<int:pk>/', views.application_detail_view, name='detail'),
    path('<int:pk>/withdraw/', views.application_withdraw_view, name='withdraw'),
]
