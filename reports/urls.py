from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.reports_index_view, name='index'),
    path('occupancy/', views.occupancy_report_view, name='occupancy'),
    path('income/', views.income_report_view, name='income'),
    path('overdue/', views.overdue_report_view, name='overdue'),
]
