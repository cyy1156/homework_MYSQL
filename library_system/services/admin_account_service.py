"""管理员账号与角色管理（系统管理员）。"""
from __future__ import annotations

from typing import Optional

from extensions import db
from models.admin import Admin
from models.logs import Log
from utils.password import hash_password


class AdminAccountError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def list_admins():
    return Admin.query.order_by(Admin.admin_id.asc()).all()


def get_admin(admin_id: int) -> Optional[Admin]:
    return Admin.query.get(admin_id)


def create_admin(data: dict, operator_id: int = 0) -> Admin:
    username = data["username"].strip()
    if Admin.query.filter_by(username=username).first():
        raise AdminAccountError("用户名已存在。")
    role = data.get("role", "librarian")
    if role not in ("librarian", "sysadmin"):
        raise AdminAccountError("角色无效。")
    pwd = data.get("password") or "123456"
    admin = Admin(
        username=username,
        password_hash=hash_password(pwd),
        real_name=data["real_name"].strip(),
        role=role,
        status=data.get("status", "正常"),
    )
    db.session.add(admin)
    Log.write(
        operator_id,
        "admin",
        "admin_create",
        f"新增管理员 {username} 角色={role}",
    )
    db.session.commit()
    return admin


def update_admin(admin_id: int, data: dict, operator_id: int = 0) -> Admin:
    admin = Admin.query.get(admin_id)
    if not admin:
        raise AdminAccountError("管理员不存在。")
    username = data["username"].strip()
    exists = Admin.query.filter(
        Admin.username == username, Admin.admin_id != admin_id
    ).first()
    if exists:
        raise AdminAccountError("用户名已被使用。")
    new_role = data.get("role", admin.role)
    if new_role not in ("librarian", "sysadmin"):
        raise AdminAccountError("角色无效。")
    if admin.role == "sysadmin" and new_role != "sysadmin":
        _ensure_sysadmin_remains(admin_id)
    admin.username = username
    admin.real_name = data["real_name"].strip()
    admin.role = new_role
    admin.status = data.get("status", admin.status)
    if data.get("password"):
        admin.password_hash = hash_password(data["password"])
    Log.write(
        operator_id,
        "admin",
        "admin_update",
        f"修改管理员 id={admin_id} 角色={new_role}",
    )
    db.session.commit()
    return admin


def delete_admin(admin_id: int, operator_id: int = 0) -> None:
    if admin_id == operator_id:
        raise AdminAccountError("不能删除当前登录账号。")
    admin = Admin.query.get(admin_id)
    if not admin:
        raise AdminAccountError("管理员不存在。")
    if admin.role == "sysadmin":
        _ensure_sysadmin_remains(admin_id)
    name = admin.username
    db.session.delete(admin)
    Log.write(operator_id, "admin", "admin_delete", f"删除管理员 {name}")
    db.session.commit()


def _ensure_sysadmin_remains(exclude_id: int) -> None:
    count = Admin.query.filter(
        Admin.role == "sysadmin",
        Admin.status == "正常",
        Admin.admin_id != exclude_id,
    ).count()
    if count < 1:
        raise AdminAccountError("至少保留一名正常状态的系统管理员。")
