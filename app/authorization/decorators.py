"""Access-control decorators."""
from collections.abc import Callable
import functools
from typing import Any 

from flask import abort
from flask_login import current_user 
from app.extensions import login_manager 

_View = Callable[..., Any]
 
def role_required(*roles: str) -> Callable[[_View], _View]: 
    """ Logged out visitors go to the login page. If logged in users have the wrong role, raises 403.
    
    Args: 
        *roles: Valid role name 

    Returns: 
        Decorator for view functionality. 
    """
    def decorator(view: _View) -> _View: 
        @functools.wraps(view)
        def wrapped(*args: Any, **kwargs: Any) -> Any: 
            if not current_user.is_authenticated: 
                return login_manager.unauthorized()
            if current_user.role not in roles: 
                abort(403)
            return view(*args, **kwargs)
        return wrapped 
    return decorator 

            