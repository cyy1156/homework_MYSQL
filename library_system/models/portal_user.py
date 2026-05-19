"""Flask-Login 统一用户对象（读者 / 管理员）。"""
from __future__ import annotations

from flask_login import UserMixin


class PortalUser(UserMixin):
    """跨 reader / admin 表的登录用户封装。"""

    def __init__(
        self,
        user_kind: str,
        entity_id: int,
        display_name: str,
        role: str,
        status: str = "正常",
    ):
        self.user_kind = user_kind  # reader | admin
        self.entity_id = entity_id
        self.display_name = display_name
        self.role = role  # reader | librarian | sysadmin
        self.status = status

    def get_id(self) -> str:
        return f"{self.user_kind}:{self.entity_id}"

    @property
    def is_reader(self) -> bool:
        return self.role == "reader"

    @property
    def is_librarian(self) -> bool:
        return self.role == "librarian"

    @property
    def is_sysadmin(self) -> bool:
        return self.role == "sysadmin"

    @staticmethod
    def parse_id(user_id: str) -> tuple:
        kind, _, raw = user_id.partition(":")
        return kind, int(raw)
