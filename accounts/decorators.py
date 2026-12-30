from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


# Restrict view access to specified user roles
def role_required(*allowed_roles):

    if not allowed_roles:
        raise ValueError("At least one role must be specified.")

    def decorator(view_func):

        @login_required
        @wraps(view_func)
        def wrapped_view(request, *args, **kwargs):

            # Check the authenticated user's role
            if request.user.role not in allowed_roles:
                raise PermissionDenied

            # Execute the protected view
            return view_func(request, *args, **kwargs)

        return wrapped_view

    return decorator