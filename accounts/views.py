from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import User
from .forms import TenantRegistrationForm, LoginForm, UserProfileForm, AdminTenantEditForm
from .decorators import admin_required, tenant_required

def register_view(request):
    if request.user.is_authenticated:
        if request.user.is_admin_user:
            return redirect('dashboard:admin_dashboard')
        return redirect('dashboard:tenant_dashboard')

    if request.method == 'POST':
        form = TenantRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Rental Management System, {user.first_name}! Your tenant account was created successfully.")
            return redirect('dashboard:tenant_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = TenantRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_admin_user:
            return redirect('dashboard:admin_dashboard')
        return redirect('dashboard:tenant_dashboard')

    next_url = request.GET.get('next')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.user
            login(request, user)
            if not form.cleaned_data.get('remember_me'):
                request.session.set_expiry(0)
            else:
                request.session.set_expiry(1209600)  # 2 weeks

            messages.success(request, f"Welcome back, {user.get_full_name() or user.username}!")
            if next_url:
                return redirect(next_url)
            if user.is_admin_user:
                return redirect('dashboard:admin_dashboard')
            return redirect('dashboard:tenant_dashboard')
        else:
            messages.error(request, "Invalid credentials. Please verify your details.")
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "You have been successfully logged out.")
    return redirect('accounts:login')


@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile details have been updated successfully.")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Please correct the errors in the profile form.")
    else:
        form = UserProfileForm(instance=user)

    context = {
        'form': form,
        'user_obj': user,
    }
    return render(request, 'accounts/profile.html', context)


# ==========================================
# ADMINISTRATOR: TENANT MANAGEMENT
# ==========================================

@admin_required
def tenant_list_view(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    tenants = User.objects.filter(role=User.Role.TENANT).order_by('-date_joined')

    if query:
        tenants = tenants.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query)
        )

    if status_filter == 'active':
        tenants = tenants.filter(is_active_tenant=True)
    elif status_filter == 'inactive':
        tenants = tenants.filter(is_active_tenant=False)

    paginator = Paginator(tenants, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'tenants': page_obj,
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'total_tenants_count': tenants.count(),
    }
    return render(request, 'tenants/tenant_list.html', context)


@admin_required
def tenant_detail_view(request, pk):
    tenant = get_object_or_404(User, pk=pk, role=User.Role.TENANT)

    # Active lease agreement if any
    active_lease = tenant.rental_agreements.filter(status='ACTIVE').select_related('property').first()
    agreements = tenant.rental_agreements.select_related('property').order_by('-created_at')
    applications = tenant.rental_applications.select_related('property').order_by('-applied_at')
    payments = tenant.rent_payments.select_related('property', 'agreement').order_by('-due_date')

    if request.method == 'POST' and 'edit_tenant' in request.POST:
        form = AdminTenantEditForm(request.POST, instance=tenant)
        if form.is_valid():
            form.save()
            messages.success(request, f"Tenant profile for {tenant.get_full_name()} updated successfully.")
            return redirect('accounts:tenant_detail', pk=tenant.pk)
        else:
            messages.error(request, "Failed to update tenant profile. Check the errors.")
    else:
        form = AdminTenantEditForm(instance=tenant)

    context = {
        'tenant': tenant,
        'form': form,
        'active_lease': active_lease,
        'agreements': agreements,
        'applications': applications,
        'payments': payments,
    }
    return render(request, 'tenants/tenant_detail.html', context)


@admin_required
def tenant_toggle_status_view(request, pk):
    if request.method == 'POST':
        tenant = get_object_or_404(User, pk=pk, role=User.Role.TENANT)
        tenant.is_active_tenant = not tenant.is_active_tenant
        tenant.save(update_fields=['is_active_tenant'])
        status_str = "activated" if tenant.is_active_tenant else "deactivated"
        messages.success(request, f"Tenant {tenant.get_full_name()} has been {status_str}.")
    return redirect('accounts:tenant_detail', pk=pk)
