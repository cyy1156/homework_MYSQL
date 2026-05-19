"""操作日志查询。"""
from __future__ import annotations

from typing import Optional

from models.logs import Log


def list_logs(
    page: int = 1,
    per_page: int = 20,
    action: Optional[str] = None,
    operator_type: Optional[str] = None,
):
    query = Log.query
    if action:
        query = query.filter(Log.action == action.strip())
    if operator_type:
        query = query.filter(Log.operator_type == operator_type.strip())
    return query.order_by(Log.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )


def distinct_actions():
    rows = Log.query.with_entities(Log.action).distinct().order_by(Log.action).all()
    return [r[0] for r in rows]
