from django.shortcuts import redirect
from django.urls import reverse


class StaffLoginRedirectMiddleware:
    """
    Middleware to redirect staff users to admin dashboard after login
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        
        # Check if user just logged in and is being redirected to explore
        if (request.user.is_authenticated and 
            (request.user.is_staff or request.user.is_superuser) and
            request.path == '/explore/' and
            request.method == 'GET'):
            # Redirect staff users to admin dashboard instead
            return redirect('/dashboard/')
        
        return response
