"""认证与权限业务。"""
from __future__ import annotations

from typing import Optional

from flask_login import login_user, logout_user

from extensions import db
from models.admin import Admin
from models.logs import Log
from models.portal_user import PortalUser
from models.reader import Reader
from utils.password import verify_password


def load_portal_user(user_id: str) -> Optional[PortalUser]:
    try:
        kind, entity_id = PortalUser.parse_id(user_id)
    except (ValueError, TypeError):
        return None

    if kind == "reader":
        reader = Reader.query.get(entity_id)
        if not reader or reader.status != "正常":
            return None
        return PortalUser("reader", reader.reader_id, reader.name, "reader", reader.status)

    if kind == "admin":
        admin = Admin.query.get(entity_id)
        if not admin or admin.status != "正常":
            return None
        return PortalUser(
            "admin", admin.admin_id, admin.real_name, admin.role, admin.status
        )

    return None


def authenticate_reader(card_no: str, password: str) -> Optional[PortalUser]:
    reader = Reader.query.filter_by(card_no=card_no.strip()).first()
    if not reader or reader.status != "正常":
        return None
    if not verify_password(password, reader.password_hash):
        return None
    return PortalUser("reader", reader.reader_id, reader.name, "reader", reader.status)


def authenticate_admin(username: str, password: str) -> Optional[PortalUser]:
    admin = Admin.query.filter_by(username=username.strip()).first()
    if not admin or admin.status != "正常":
        return None
    if not verify_password(password, admin.password_hash):
        return None
    return PortalUser("admin", admin.admin_id, admin.real_name, admin.role, admin.status)


def login_portal_user(user: PortalUser, remember: bool = False) -> None:
    login_user(user, remember=remember)
    Log.write(
        user.entity_id,
        "reader" if user.is_reader else "admin",
        "login",
        f"{user.display_name} 登录系统",
    )
    db.session.commit()


def logout_portal_user() -> None:
    from flask_login import current_user

    if current_user.is_authenticated:
        Log.write(
            current_user.entity_id,
            "reader" if current_user.is_reader else "admin",
            "logout",
            f"{current_user.display_name} 退出系统",
        )
        db.session.commit()
    logout_user()
