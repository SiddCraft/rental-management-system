from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Property
from .forms import PropertyForm
from accounts.decorators import admin_required

def property_list_view(request):
    """
    Administrator property management table.
    """
    if not request.user.is_authenticated or not request.user.is_admin_user:
        return redirect('properties:browse')

    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    type_filter = request.GET.get('type', '').strip()
    sort_by = request.GET.get('sort', '-created_at')

    properties = Property.objects.all()

    if query:
        properties = properties.filter(
            Q(title__icontains=query) |
            Q(address__icontains=query) |
            Q(city__icontains=query) |
            Q(state__icontains=query)
        )

    if status_filter:
        properties = properties.filter(status=status_filter)

    if type_filter:
        properties = properties.filter(property_type=type_filter)

    allowed_sorts = ['monthly_rent', '-monthly_rent', 'created_at', '-created_at', 'title', '-title']
    if sort_by in allowed_sorts:
        properties = properties.order_by(sort_by)

    paginator = Paginator(properties, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'properties': page_obj,
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'sort_by': sort_by,
        'property_types': Property.PropertyType.choices,
        'property_statuses': Property.Status.choices,
        'total_count': properties.count(),
    }
    return render(request, 'properties/property_list.html', context)


def tenant_browse_view(request):
    """
    Tenant & Visitor property browsing catalog. Only displays AVAILABLE properties.
    """
    query = request.GET.get('q', '').strip()
    type_filter = request.GET.get('type', '').strip()
    city_filter = request.GET.get('city', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    bedrooms = request.GET.get('bedrooms', '').strip()
    sort_by = request.GET.get('sort', '-created_at')

    properties = Property.objects.filter(status=Property.Status.AVAILABLE)

    if query:
        properties = properties.filter(
            Q(title__icontains=query) |
            Q(address__icontains=query) |
            Q(city__icontains=query) |
            Q(description__icontains=query)
        )

    if type_filter:
        properties = properties.filter(property_type=type_filter)

    if city_filter:
        properties = properties.filter(city__iexact=city_filter)

    if min_price:
        try:
            properties = properties.filter(monthly_rent__gte=float(min_price))
        except ValueError:
            pass

    if max_price:
        try:
            properties = properties.filter(monthly_rent__lte=float(max_price))
        except ValueError:
            pass

    if bedrooms:
        try:
            properties = properties.filter(bedrooms__gte=int(bedrooms))
        except ValueError:
            pass

    allowed_sorts = ['monthly_rent', '-monthly_rent', 'created_at', '-created_at']
    if sort_by in allowed_sorts:
        properties = properties.order_by(sort_by)

    # Distinct cities for quick filtering
    cities = Property.objects.filter(status=Property.Status.AVAILABLE).values_list('city', flat=True).distinct()

    paginator = Paginator(properties, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'properties': page_obj,
        'page_obj': page_obj,
        'query': query,
        'type_filter': type_filter,
        'city_filter': city_filter,
        'min_price': min_price,
        'max_price': max_price,
        'bedrooms': bedrooms,
        'sort_by': sort_by,
        'cities': cities,
        'property_types': Property.PropertyType.choices,
        'total_count': properties.count(),
    }
    return render(request, 'properties/tenant_browse.html', context)


def property_detail_view(request, pk):
    property_obj = get_object_or_404(Property, pk=pk)

    # Check if current logged-in tenant already has an active application
    user_application = None
    if request.user.is_authenticated and request.user.is_tenant_user:
        user_application = property_obj.applications.filter(
            tenant=request.user,
            status__in=['PENDING', 'UNDER_REVIEW', 'APPROVED']
        ).first()

    # Active lease agreement for admin view
    active_lease = None
    if request.user.is_authenticated and request.user.is_admin_user:
        active_lease = property_obj.agreements.filter(status='ACTIVE').select_related('tenant').first()

    context = {
        'property': property_obj,
        'user_application': user_application,
        'active_lease': active_lease,
    }
    return render(request, 'properties/property_detail.html', context)


@admin_required
def property_create_view(request):
    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES)
        if form.is_valid():
            prop = form.save()
            messages.success(request, f"Property '{prop.title}' has been listed successfully.")
            return redirect('properties:detail', pk=prop.pk)
        else:
            messages.error(request, "Please check the form for errors.")
    else:
        form = PropertyForm()

    return render(request, 'properties/property_form.html', {'form': form, 'title': 'Add New Property'})


@admin_required
def property_update_view(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    if request.method == 'POST':
        form = PropertyForm(request.POST, request.FILES, instance=prop)
        if form.is_valid():
            prop = form.save()
            messages.success(request, f"Property '{prop.title}' updated successfully.")
            return redirect('properties:detail', pk=prop.pk)
        else:
            messages.error(request, "Please check the form for errors.")
    else:
        form = PropertyForm(instance=prop)

    return render(request, 'properties/property_form.html', {'form': form, 'property': prop, 'title': 'Edit Property'})


@admin_required
def property_delete_view(request, pk):
    prop = get_object_or_404(Property, pk=pk)
    if request.method == 'POST':
        title = prop.title
        prop.delete()
        messages.success(request, f"Property '{title}' was permanently deleted.")
        return redirect('properties:list')

    return render(request, 'properties/property_confirm_delete.html', {'property': prop})
