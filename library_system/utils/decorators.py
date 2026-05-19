"""权限装饰器。"""
from functools import wraps
from typing import Callable

from flask import abort
from flask_login import current_user


def login_required_role(*roles: str) -> Callable:
    """要求已登录且角色在 roles 内。roles: reader, librarian, sysadmin"""

    def decorator(view_func: Callable) -> Callable:
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(401)
            if current_user.role not in roles:
                abort(403)
            return view_func(*args, **kwargs)

        return wrapper

    return decorator


def admin_required(view_func: Callable) -> Callable:
    """图书管理员或系统管理员。"""
    return login_required_role("librarian", "sysadmin")(view_func)


def sysadmin_required(view_func: Callable) -> Callable:
    """仅系统管理员。"""
    return login_required_role("sysadmin")(view_func)
