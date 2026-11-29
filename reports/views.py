import csv
from django.shortcuts import render
from django.http import HttpResponse
from django.utils import timezone
from django.db.models import Sum, Count
from properties.models import Property
from accounts.models import User
from rentals.models import RentalAgreement
from payments.models import RentPayment
from accounts.decorators import admin_required

@admin_required
def reports_index_view(request):
    """
    Overview report dashboard with summary metrics and quick links to deep-dive reports.
    """
    total_properties = Property.objects.count()
    occupied = Property.objects.filter(status=Property.Status.OCCUPIED).count()
    occupancy_rate = round((occupied / total_properties * 100), 1) if total_properties > 0 else 0

    total_revenue = RentPayment.objects.filter(status=RentPayment.Status.PAID).aggregate(Sum('amount'))['amount__sum'] or 0
    total_overdue = RentPayment.objects.filter(status=RentPayment.Status.OVERDUE).aggregate(Sum('amount'))['amount__sum'] or 0
    active_leases_count = RentalAgreement.objects.filter(status=RentalAgreement.Status.ACTIVE).count()
    active_tenants_count = User.objects.filter(role=User.Role.TENANT, is_active_tenant=True).count()

    context = {
        'total_properties': total_properties,
        'occupancy_rate': occupancy_rate,
        'occupied_properties': occupied,
        'total_revenue': total_revenue,
        'total_overdue': total_overdue,
        'active_leases_count': active_leases_count,
        'active_tenants_count': active_tenants_count,
    }
    return render(request, 'reports/index.html', context)


@admin_required
def occupancy_report_view(request):
    properties = Property.objects.all().order_by('status', 'title')

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="occupancy_report_{timezone.localdate()}.csv"'
        writer = csv.writer(response)
        writer.writerow(['ID', 'Property Title', 'Type', 'City', 'Rent ($)', 'Bedrooms', 'Status'])
        for p in properties:
            writer.writerow([p.id, p.title, p.get_property_type_display(), p.city, p.monthly_rent, p.bedrooms, p.get_status_display()])
        return response

    return render(request, 'reports/occupancy.html', {'properties': properties})


@admin_required
def income_report_view(request):
    payments = RentPayment.objects.filter(status=RentPayment.Status.PAID).select_related('property', 'tenant').order_by('-payment_date')

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if start_date:
        payments = payments.filter(payment_date__gte=start_date)
    if end_date:
        payments = payments.filter(payment_date__lte=end_date)

    total_income = payments.aggregate(Sum('amount'))['amount__sum'] or 0

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="rental_income_report_{timezone.localdate()}.csv"'
        writer = csv.writer(response)
        writer.writerow(['Payment Code', 'Tenant', 'Property', 'Billing Month', 'Amount ($)', 'Payment Date', 'Payment Method', 'Transaction Ref'])
        for p in payments:
            writer.writerow([
                p.payment_code,
                p.tenant.get_full_name(),
                p.property.title,
                p.billing_month,
                p.amount,
                p.payment_date,
                p.get_payment_method_display(),
                p.transaction_reference
            ])
        return response

    context = {
        'payments': payments,
        'total_income': total_income,
        'start_date': start_date,
        'end_date': end_date,
    }
    return render(request, 'reports/income.html', context)


@admin_required
def overdue_report_view(request):
    today = timezone.localdate()
    RentPayment.objects.filter(status=RentPayment.Status.PENDING, due_date__lt=today).update(status=RentPayment.Status.OVERDUE)

    overdue_payments = RentPayment.objects.filter(status=RentPayment.Status.OVERDUE).select_related('property', 'tenant').order_by('due_date')
    total_overdue = overdue_payments.aggregate(Sum('amount'))['amount__sum'] or 0

    if request.GET.get('export') == 'csv':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="overdue_rent_report_{timezone.localdate()}.csv"'
        writer = csv.writer(response)
        writer.writerow(['Payment Code', 'Tenant', 'Email', 'Phone', 'Property', 'Billing Month', 'Amount ($)', 'Due Date'])
        for p in overdue_payments:
            writer.writerow([
                p.payment_code,
                p.tenant.get_full_name(),
                p.tenant.email,
                p.tenant.phone,
                p.property.title,
                p.billing_month,
                p.amount,
                p.due_date
            ])
        return response

    context = {
        'overdue_payments': overdue_payments,
        'total_overdue': total_overdue,
    }
    return render(request, 'reports/overdue.html', context)
