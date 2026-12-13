from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def role_required(role):
    def decorate(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if getattr(current_user, "role", None) != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorate
