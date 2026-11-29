from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied

def admin_required(view_func):
    """
    Decorator for views that checks that the user is logged in and has an ADMIN role.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('accounts:login')
        if not request.user.is_admin_user:
            messages.error(request, "Access denied. Administrator privileges are required.")
            return redirect('dashboard:tenant_dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

def tenant_required(view_func):
    """
    Decorator for views that checks that the user is logged in and has a TENANT role.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, "Please log in to access this page.")
            return redirect('accounts:login')
        if request.user.is_admin_user:
            # Admins have full oversight, but if a tenant-specific page is accessed, redirect to admin dashboard
            messages.info(request, "Redirected to Administrator Dashboard.")
            return redirect('dashboard:admin_dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view
