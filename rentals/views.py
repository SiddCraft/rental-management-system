from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from .models import RentalAgreement
from .forms import RentalAgreementForm
from properties.models import Property
from accounts.models import User
from accounts.decorators import admin_required

@admin_required
def agreement_list_view(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    property_id = request.GET.get('property_id', '').strip()

    agreements = RentalAgreement.objects.select_related('tenant', 'property').order_by('-created_at')

    if query:
        agreements = agreements.filter(
            Q(agreement_code__icontains=query) |
            Q(tenant__first_name__icontains=query) |
            Q(tenant__last_name__icontains=query) |
            Q(tenant__email__icontains=query) |
            Q(property__title__icontains=query)
        )

    if status_filter:
        agreements = agreements.filter(status=status_filter)

    if property_id:
        agreements = agreements.filter(property_id=property_id)

    paginator = Paginator(agreements, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    properties = Property.objects.all().order_by('title')

    context = {
        'agreements': page_obj,
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'property_id': property_id,
        'properties': properties,
        'statuses': RentalAgreement.Status.choices,
        'total_count': agreements.count(),
    }
    return render(request, 'rentals/agreement_list.html', context)


@admin_required
def agreement_create_view(request):
    initial = {}
    property_id = request.GET.get('property_id')
    tenant_id = request.GET.get('tenant_id')
    application_id = request.GET.get('application_id')

    if property_id:
        try:
            prop = Property.objects.get(pk=property_id)
            initial['property'] = prop
            initial['monthly_rent'] = prop.monthly_rent
            initial['security_deposit'] = prop.security_deposit
        except Property.DoesNotExist:
            pass

    if tenant_id:
        try:
            tenant = User.objects.get(pk=tenant_id, role=User.Role.TENANT)
            initial['tenant'] = tenant
        except User.DoesNotExist:
            pass

    if application_id:
        initial['application'] = application_id

    if request.method == 'POST':
        form = RentalAgreementForm(request.POST)
        if form.is_valid():
            agreement = form.save()
            messages.success(request, f"Rental Agreement {agreement.agreement_code} created successfully for {agreement.property.title}.")
            return redirect('rentals:detail', pk=agreement.pk)
        else:
            messages.error(request, "Please correct the errors in the agreement form.")
    else:
        form = RentalAgreementForm(initial=initial)

    return render(request, 'rentals/agreement_form.html', {'form': form, 'title': 'Create Rental Agreement'})


@admin_required
def agreement_detail_view(request, pk):
    agreement = get_object_or_404(RentalAgreement.objects.select_related('tenant', 'property'), pk=pk)
    payments = agreement.payments.all().order_by('-due_date')

    context = {
        'agreement': agreement,
        'payments': payments,
    }
    return render(request, 'rentals/agreement_detail.html', context)


@admin_required
def agreement_terminate_view(request, pk):
    agreement = get_object_or_404(RentalAgreement, pk=pk)
    if request.method == 'POST':
        agreement.status = RentalAgreement.Status.TERMINATED
        agreement.save()
        messages.success(request, f"Rental Agreement {agreement.agreement_code} has been terminated.")
    return redirect('rentals:detail', pk=pk)


@login_required
def my_rental_view(request):
    if request.user.is_admin_user:
        return redirect('rentals:list')

    # Get the tenant's current active lease, or recent lease
    active_agreement = RentalAgreement.objects.filter(
        tenant=request.user,
        status=RentalAgreement.Status.ACTIVE
    ).select_related('property').first()

    past_agreements = RentalAgreement.objects.filter(
        tenant=request.user
    ).exclude(status=RentalAgreement.Status.ACTIVE).select_related('property').order_by('-created_at')

    context = {
        'active_agreement': active_agreement,
        'past_agreements': past_agreements,
    }
    return render(request, 'rentals/my_agreement.html', context)
