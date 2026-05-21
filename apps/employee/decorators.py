from functools import wraps

from django.conf import settings
from django.shortcuts import redirect, render


def role_required(*roles):
    """Restrict a view to users whose role is in the given roles.

    Unauthenticated requests are redirected to the login page.
    Authenticated requests with the wrong role receive a 403 response.
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                login_url = getattr(settings, 'LOGIN_URL', '/login/')
                return redirect(f"{login_url}?next={request.path}")
            if request.user.role in roles:
                return view_func(request, *args, **kwargs)
            return render(request, '403.html', status=403)
        return wrapper
    return decorator
