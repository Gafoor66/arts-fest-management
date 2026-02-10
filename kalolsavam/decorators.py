"""
Custom decorators for the Kalolsavam management system.
"""

from functools import wraps
from django.http import HttpResponseForbidden
from django.shortcuts import redirect


def admin_required(view_func):
    """
    Decorator to protect admin views.
    Ensures only authenticated users with ADMIN role can access the view.
    
    Args:
        view_func: The view function to protect
        
    Returns:
        Wrapped view function with admin access control
    """
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return redirect('login')
        
        # Check if user has admin role
        if not hasattr(request.user, 'role') or request.user.role != 'ADMIN':
            return HttpResponseForbidden(
                "Access denied. Administrator privileges required."
            )
        
        return view_func(request, *args, **kwargs)
    
    return wrapper


def login_required_with_role(allowed_roles=None):
    """
    Decorator to require login and optionally check user role.
    
    Args:
        allowed_roles: List of allowed roles (e.g., ['ADMIN', 'USER'])
        
    Returns:
        Decorator function
    """
    if allowed_roles is None:
        allowed_roles = ['USER', 'ADMIN']
    
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Check if user is authenticated
            if not request.user.is_authenticated:
                return redirect('login')
            
            # Check if user has allowed role
            if hasattr(request.user, 'role') and request.user.role in allowed_roles:
                return view_func(request, *args, **kwargs)
            else:
                return HttpResponseForbidden(
                    f"Access denied. Required roles: {', '.join(allowed_roles)}"
                )
        
        return wrapper
    
    return decorator