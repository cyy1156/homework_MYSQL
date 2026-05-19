"""借阅规则配置。"""
from __future__ import annotations

from extensions import db
from models.borrow_rule import BorrowRule
from models.logs import Log


class RuleServiceError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def get_active_rule():
    return BorrowRule.get_active()


def update_rule(data: dict, operator_id: int = 0) -> BorrowRule:
    rule = BorrowRule.get_active()
    if not rule:
        rule = BorrowRule()
        db.session.add(rule)
    rule.max_books = int(data["max_books"])
    rule.borrow_days = int(data["borrow_days"])
    rule.fine_per_day = data["fine_per_day"]
    rule.is_active = True
    Log.write(
        operator_id,
        "admin",
        "rule_update",
        f"规则 max={rule.max_books} days={rule.borrow_days}",
    )
    db.session.commit()
    return rule
