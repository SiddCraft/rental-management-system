from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.utils import timezone
from .models import RentPayment
from .forms import RentPaymentForm, MarkPaidForm
from rentals.models import RentalAgreement
from accounts.decorators import admin_required

@admin_required
def payment_list_view(request):
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()
    month_filter = request.GET.get('month', '').strip()

    # Automatically check and mark overdue for pending payments past due date
    today = timezone.localdate()
    RentPayment.objects.filter(
        status=RentPayment.Status.PENDING,
        due_date__lt=today
    ).update(status=RentPayment.Status.OVERDUE)

    payments = RentPayment.objects.select_related('tenant', 'property', 'agreement').order_by('-due_date')

    if query:
        payments = payments.filter(
            Q(payment_code__icontains=query) |
            Q(tenant__first_name__icontains=query) |
            Q(tenant__last_name__icontains=query) |
            Q(tenant__email__icontains=query) |
            Q(property__title__icontains=query) |
            Q(transaction_reference__icontains=query)
        )

    if status_filter:
        payments = payments.filter(status=status_filter)

    if month_filter:
        payments = payments.filter(billing_month__icontains=month_filter)

    # Aggregations
    total_collected = RentPayment.objects.filter(status=RentPayment.Status.PAID).aggregate(Sum('amount'))['amount__sum'] or 0
    total_pending = RentPayment.objects.filter(status=RentPayment.Status.PENDING).aggregate(Sum('amount'))['amount__sum'] or 0
    total_overdue = RentPayment.objects.filter(status=RentPayment.Status.OVERDUE).aggregate(Sum('amount'))['amount__sum'] or 0

    paginator = Paginator(payments, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'payments': page_obj,
        'page_obj': page_obj,
        'query': query,
        'status_filter': status_filter,
        'month_filter': month_filter,
        'statuses': RentPayment.Status.choices,
        'total_count': payments.count(),
        'total_collected': total_collected,
        'total_pending': total_pending,
        'total_overdue': total_overdue,
    }
    return render(request, 'payments/payment_list.html', context)


@admin_required
def payment_create_view(request):
    initial = {}
    agreement_id = request.GET.get('agreement_id')
    if agreement_id:
        try:
            agreement = RentalAgreement.objects.get(pk=agreement_id, status=RentalAgreement.Status.ACTIVE)
            initial['agreement'] = agreement
            initial['amount'] = agreement.monthly_rent
            today = timezone.localdate()
            initial['billing_month'] = today.strftime('%B %Y')
            initial['due_date'] = today.replace(day=1)
        except RentalAgreement.DoesNotExist:
            pass

    if request.method == 'POST':
        form = RentPaymentForm(request.POST)
        if form.is_valid():
            payment = form.save()
            messages.success(request, f"Rent payment invoice #{payment.payment_code} for {payment.billing_month} generated successfully.")
            return redirect('payments:detail', pk=payment.pk)
        else:
            messages.error(request, "Failed to create payment invoice. A payment for this agreement and billing month might already exist.")
    else:
        form = RentPaymentForm(initial=initial)

    return render(request, 'payments/payment_form.html', {'form': form, 'title': 'Create Rent Payment Record'})


@login_required
def payment_detail_view(request, pk):
    payment = get_object_or_404(
        RentPayment.objects.select_related('tenant', 'property', 'agreement'),
        pk=pk
    )

    # Permission check: tenants can only view their own payment receipts
    if not request.user.is_admin_user and payment.tenant != request.user:
        messages.error(request, "You do not have permission to view this payment receipt.")
        return redirect('payments:my_payments')

    mark_form = MarkPaidForm() if request.user.is_admin_user else None

    context = {
        'payment': payment,
        'mark_form': mark_form,
    }
    return render(request, 'payments/payment_detail.html', context)


@admin_required
def mark_paid_view(request, pk):
    payment = get_object_or_404(RentPayment, pk=pk)
    if request.method == 'POST':
        form = MarkPaidForm(request.POST)
        if form.is_valid():
            payment.mark_as_paid(
                method=form.cleaned_data['payment_method'],
                reference=form.cleaned_data.get('transaction_reference', ''),
                paid_date=form.cleaned_data.get('payment_date')
            )
            if form.cleaned_data.get('notes'):
                payment.notes = f"{payment.notes}\n{form.cleaned_data['notes']}".strip()
                payment.save(update_fields=['notes'])
            messages.success(request, f"Payment #{payment.payment_code} marked as PAID.")
        else:
            messages.error(request, "Failed to record payment.")
    return redirect('payments:detail', pk=pk)


@login_required
def my_payments_view(request):
    if request.user.is_admin_user:
        return redirect('payments:list')

    # Update overdue status for tenant view
    today = timezone.localdate()
    RentPayment.objects.filter(
        tenant=request.user,
        status=RentPayment.Status.PENDING,
        due_date__lt=today
    ).update(status=RentPayment.Status.OVERDUE)

    payments = RentPayment.objects.filter(tenant=request.user).select_related('property', 'agreement').order_by('-due_date')

    total_paid = payments.filter(status=RentPayment.Status.PAID).aggregate(Sum('amount'))['amount__sum'] or 0
    total_due = payments.filter(status__in=[RentPayment.Status.PENDING, RentPayment.Status.OVERDUE]).aggregate(Sum('amount'))['amount__sum'] or 0

    paginator = Paginator(payments, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'payments': page_obj,
        'page_obj': page_obj,
        'total_paid': total_paid,
        'total_due': total_due,
        'total_count': payments.count(),
    }
    return render(request, 'payments/my_payments.html', context)
