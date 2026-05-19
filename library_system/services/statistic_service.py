"""统计报表业务。"""
from __future__ import annotations

from sqlalchemy import func

from extensions import db
from models.book import Book
from models.borrow import Borrow
from models.category import Category
from models.reader import Reader


def top_books(limit: int = 10) -> list[dict]:
    """热门图书 TOP N（按借阅次数）。"""
    rows = (
        db.session.query(Book.title, func.count(Borrow.borrow_id).label("cnt"))
        .join(Borrow, Borrow.book_id == Book.book_id)
        .group_by(Book.book_id, Book.title)
        .order_by(func.count(Borrow.borrow_id).desc())
        .limit(limit)
        .all()
    )
    return [{"name": title, "value": int(cnt)} for title, cnt in rows]


def top_readers(limit: int = 10) -> list[dict]:
    """活跃读者 TOP N（按借阅次数）。"""
    rows = (
        db.session.query(Reader.name, func.count(Borrow.borrow_id).label("cnt"))
        .join(Borrow, Borrow.reader_id == Reader.reader_id)
        .group_by(Reader.reader_id, Reader.name)
        .order_by(func.count(Borrow.borrow_id).desc())
        .limit(limit)
        .all()
    )
    return [{"name": name, "value": int(cnt)} for name, cnt in rows]


def borrows_by_month(months: int = 12) -> dict:
    """近 N 个月借阅量（折线图）。"""
    month_expr = func.date_format(Borrow.borrow_date, "%Y-%m")
    rows = (
        db.session.query(month_expr.label("month"), func.count(Borrow.borrow_id))
        .group_by(month_expr)
        .order_by(month_expr.desc())
        .limit(months)
        .all()
    )
    rows = list(reversed(rows))
    return {
        "labels": [m for m, _ in rows],
        "values": [int(c) for _, c in rows],
    }


def category_share() -> list[dict]:
    """分类借阅占比（饼图，按借阅记录统计）。"""
    rows = (
        db.session.query(Category.name, func.count(Borrow.borrow_id).label("cnt"))
        .join(Book, Book.category_id == Category.category_id)
        .join(Borrow, Borrow.book_id == Book.book_id)
        .group_by(Category.category_id, Category.name)
        .order_by(func.count(Borrow.borrow_id).desc())
        .all()
    )
    return [{"name": name, "value": int(cnt)} for name, cnt in rows]


def dashboard_summary() -> dict:
    """统计页摘要数字。"""
    return {
        "total_borrows": Borrow.query.count(),
        "active_borrows": Borrow.query.filter(
            Borrow.status.in_(["借阅中", "逾期"])
        ).count(),
        "total_readers": Reader.query.count(),
        "total_books": Book.query.count(),
    }
