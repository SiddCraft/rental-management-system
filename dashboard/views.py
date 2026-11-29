from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.utils import timezone
from datetime import timedelta
import json

from properties.models import Property
from accounts.models import User
from applications.models import RentalApplication
from rentals.models import RentalAgreement
from payments.models import RentPayment
from accounts.decorators import admin_required

@login_required
def dashboard_index_view(request):
    if request.user.is_admin_user:
        return redirect('dashboard:admin_dashboard')
    return redirect('dashboard:tenant_dashboard')


@admin_required
def admin_dashboard_view(request):
    today = timezone.localdate()

    # Update any overdue payments
    RentPayment.objects.filter(
        status=RentPayment.Status.PENDING,
        due_date__lt=today
    ).update(status=RentPayment.Status.OVERDUE)

    # Property stats
    total_properties = Property.objects.count()
    available_properties = Property.objects.filter(status=Property.Status.AVAILABLE).count()
    occupied_properties = Property.objects.filter(status=Property.Status.OCCUPIED).count()
    maintenance_properties = Property.objects.filter(status=Property.Status.MAINTENANCE).count()

    # Tenant & Rental stats
    total_tenants = User.objects.filter(role=User.Role.TENANT, is_active_tenant=True).count()
    active_rentals = RentalAgreement.objects.filter(status=RentalAgreement.Status.ACTIVE).count()

    # Financial stats
    current_month_str = today.strftime('%B %Y')
    monthly_collected = RentPayment.objects.filter(
        status=RentPayment.Status.PAID,
        billing_month__icontains=today.strftime('%b')
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    if not monthly_collected:
        monthly_collected = RentPayment.objects.filter(
            status=RentPayment.Status.PAID,
            payment_date__year=today.year,
            payment_date__month=today.month
        ).aggregate(Sum('amount'))['amount__sum'] or 0

    pending_payments_total = RentPayment.objects.filter(status=RentPayment.Status.PENDING).aggregate(Sum('amount'))['amount__sum'] or 0
    pending_payments_count = RentPayment.objects.filter(status=RentPayment.Status.PENDING).count()

    overdue_payments_total = RentPayment.objects.filter(status=RentPayment.Status.OVERDUE).aggregate(Sum('amount'))['amount__sum'] or 0
    overdue_payments_count = RentPayment.objects.filter(status=RentPayment.Status.OVERDUE).count()

    # Recent lists
    recent_applications = RentalApplication.objects.select_related('tenant', 'property').order_by('-applied_at')[:5]
    recent_payments = RentPayment.objects.select_related('tenant', 'property').order_by('-created_at')[:5]
    recent_properties = Property.objects.order_by('-created_at')[:4]

    # Upcoming lease expirations within 60 days
    sixty_days_ahead = today + timedelta(days=60)
    upcoming_expirations = RentalAgreement.objects.filter(
        status=RentalAgreement.Status.ACTIVE,
        end_date__gte=today,
        end_date__lte=sixty_days_ahead
    ).select_related('tenant', 'property').order_by('end_date')[:5]

    # Chart 1: Monthly income for the past 6 months
    monthly_labels = []
    monthly_income_data = []
    for i in range(5, -1, -1):
        # Calculate month
        month_target = today.replace(day=1) - timedelta(days=i * 28)
        m_name = month_target.strftime('%b %Y')
        monthly_labels.append(m_name)
        # Sum paid payments in that month/year
        paid_sum = RentPayment.objects.filter(
            status=RentPayment.Status.PAID,
            payment_date__year=month_target.year,
            payment_date__month=month_target.month
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        monthly_income_data.append(float(paid_sum))

    # Chart 2: Payment status distribution
    paid_count = RentPayment.objects.filter(status=RentPayment.Status.PAID).count()
    payment_status_data = [paid_count, pending_payments_count, overdue_payments_count]

    # Chart 3: Property status distribution
    property_occupancy_data = [occupied_properties, available_properties, maintenance_properties]

    context = {
        'total_properties': total_properties,
        'available_properties': available_properties,
        'occupied_properties': occupied_properties,
        'maintenance_properties': maintenance_properties,
        'total_tenants': total_tenants,
        'active_rentals': active_rentals,
        'monthly_collected': monthly_collected,
        'pending_payments_total': pending_payments_total,
        'pending_payments_count': pending_payments_count,
        'overdue_payments_total': overdue_payments_total,
        'overdue_payments_count': overdue_payments_count,
        'recent_applications': recent_applications,
        'recent_payments': recent_payments,
        'recent_properties': recent_properties,
        'upcoming_expirations': upcoming_expirations,
        # Chart JSON strings
        'chart_income_labels': json.dumps(monthly_labels),
        'chart_income_values': json.dumps(monthly_income_data),
        'chart_payment_status': json.dumps(payment_status_data),
        'chart_property_occupancy': json.dumps(property_occupancy_data),
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@login_required
def tenant_dashboard_view(request):
    if request.user.is_admin_user:
        return redirect('dashboard:admin_dashboard')

    today = timezone.localdate()

    # Active lease agreement
    active_lease = RentalAgreement.objects.filter(
        tenant=request.user,
        status=RentalAgreement.Status.ACTIVE
    ).select_related('property').first()

    # Pending or overdue rent
    next_due_payment = RentPayment.objects.filter(
        tenant=request.user,
        status__in=[RentPayment.Status.PENDING, RentPayment.Status.OVERDUE]
    ).order_by('due_date').first()

    # Recent applications
    applications = RentalApplication.objects.filter(
        tenant=request.user
    ).select_related('property').order_by('-applied_at')[:4]

    # Recent payment history
    recent_payments = RentPayment.objects.filter(
        tenant=request.user
    ).select_related('property').order_by('-due_date')[:5]

    context = {
        'active_lease': active_lease,
        'next_due_payment': next_due_payment,
        'applications': applications,
        'recent_payments': recent_payments,
    }
    return render(request, 'dashboard/tenant_dashboard.html', context)
