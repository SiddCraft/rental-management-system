from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from .models import RentalApplication
from .forms import TenantApplicationForm, AdminApplicationReviewForm
from properties.models import Property
from accounts.decorators import admin_required, tenant_required

@login_required
def application_submit_view(request, property_pk):
    property_obj = get_object_or_404(Property, pk=property_pk)

    if not property_obj.is_available:
        messages.error(request, f"Property '{property_obj.title}' is not currently available for applications.")
        return redirect('properties:detail', pk=property_pk)

    if request.user.is_admin_user:
        messages.warning(request, "Administrators cannot apply for rentals. Switch to a tenant account to test application submission.")
        return redirect('properties:detail', pk=property_pk)

    # Check for existing active application
    active_statuses = [RentalApplication.Status.PENDING, RentalApplication.Status.UNDER_REVIEW, RentalApplication.Status.APPROVED]
    existing = RentalApplication.objects.filter(
        tenant=request.user,
        property=property_obj,
        status__in=active_statuses
    ).first()

    if existing:
        messages.warning(request, f"You already have an active application ({existing.get_status_display()}) for this property.")
        return redirect('applications:my_applications')

    if request.method == 'POST':
        form = TenantApplicationForm(request.POST)
        form.instance.tenant = request.user
        form.instance.property = property_obj
        if form.is_valid():
            application = form.save(commit=False)
            application.tenant = request.user
            application.property = property_obj
            application.status = RentalApplication.Status.PENDING
            application.save()
            messages.success(request, f"Your application for '{property_obj.title}' has been submitted successfully! The property manager will review it shortly.")
            return redirect('applications:my_applications')
        else:
            messages.error(request, "Please fix the errors in your application form.")
    else:
        form = TenantApplicationForm()

    context = {
        'form': form,
        'property': property_obj,
    }
    return render(request, 'applications/application_form.html', context)


@login_required
def my_applications_view(request):
    if request.user.is_admin_user:
        return redirect('applications:list')

    applications = RentalApplication.objects.filter(tenant=request.user).select_related('property').order_by('-applied_at')

    paginator = Paginator(applications, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'applications/my_applications.html', {
        'applications': page_obj,
        'page_obj': page_obj,
        'total_count': applications.count(),
    })


@login_required
def application_withdraw_view(request, pk):
    application = get_object_or_404(RentalApplication, pk=pk, tenant=request.user)

    if application.status in [RentalApplication.Status.PENDING, RentalApplication.Status.UNDER_REVIEW]:
        application.status = RentalApplication.Status.WITHDRAWN
        application.save(update_fields=['status'])
        messages.success(request, "Your application has been withdrawn.")
    else:
        messages.error(request, "This application cannot be withdrawn at its current stage.")

    return redirect('applications:my_applications')


# ==========================================
# ADMINISTRATOR APPLICATION MANAGEMENT
# ==========================================

@admin_required
def application_list_view(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    property_id = request.GET.get('property_id', '').strip()

    applications = RentalApplication.objects.select_related('tenant', 'property').order_by('-applied_at')

    if query:
        applications = applications.filter(
            Q(tenant__first_name__icontains=query) |
            Q(tenant__last_name__icontains=query) |
            Q(tenant__email__icontains=query) |
            Q(property__title__icontains=query)
        )

    if status_filter:
        applications = applications.filter(status=status_filter)

    if property_id:
        applications = applications.filter(property_id=property_id)

    properties = Property.objects.all().order_by('title')
    paginator = Paginator(applications, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'applications': page_obj,
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'property_id': property_id,
        'properties': properties,
        'statuses': RentalApplication.Status.choices,
        'total_count': applications.count(),
    }
    return render(request, 'applications/application_list.html', context)


@admin_required
def application_detail_view(request, pk):
    application = get_object_or_404(RentalApplication.objects.select_related('tenant', 'property'), pk=pk)

    if request.method == 'POST':
        form = AdminApplicationReviewForm(request.POST, instance=application)
        if form.is_valid():
            new_app = form.save()
            messages.success(request, f"Application #{new_app.id} status updated to '{new_app.get_status_display()}'.")
            return redirect('applications:detail', pk=pk)
        else:
            messages.error(request, "Failed to update application.")
    else:
        form = AdminApplicationReviewForm(instance=application)

    context = {
        'application': application,
        'form': form,
    }
    return render(request, 'applications/application_detail.html', context)
