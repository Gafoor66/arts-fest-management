"""
Custom middleware for the Kalolsavam management system.
"""

from django.http import HttpResponseForbidden
from django.urls import reverse
from django.shortcuts import redirect


class RoleCheckMiddleware:
    """
    Middleware to check user role for admin paths.
    Ensures only users with ADMIN role can access admin endpoints.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check if this is an admin path
        if request.path.startswith('/admin/') and not request.path.startswith('/admin/login/'):
            # Check if user is authenticated and has admin role
            if not request.user.is_authenticated:
                # Redirect to login page
                return redirect('login')
            elif not hasattr(request.user, 'role') or request.user.role != 'ADMIN':
                # User is authenticated but not an admin
                return HttpResponseForbidden(
                    "Access denied. Administrator privileges required."
                )
        
        response = self.get_response(request)
        return response