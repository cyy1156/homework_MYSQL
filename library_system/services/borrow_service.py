"""借阅核心业务：借书、还书、续借、逾期费。"""
from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Optional

from extensions import db
from models.book import Book
from models.borrow import Borrow
from models.borrow_rule import BorrowRule
from models.logs import Log
from models.overdue_fee import OverdueFee
from models.reader import Reader


class BorrowError(Exception):
    """业务校验失败。"""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def _now() -> datetime:
    return datetime.now()


def _rule() -> BorrowRule:
    rule = BorrowRule.get_active()
    if not rule:
        raise BorrowError("系统未配置借阅规则，请联系管理员。")
    return rule


def _active_borrow_count(reader_id: int) -> int:
    return Borrow.query.filter(
        Borrow.reader_id == reader_id,
        Borrow.status.in_(["借阅中", "逾期"]),
    ).count()


def _has_overdue_unreturned(reader_id: int) -> bool:
    return (
        Borrow.query.filter(
            Borrow.reader_id == reader_id,
            Borrow.status.in_(["借阅中", "逾期"]),
            Borrow.due_date < _now(),
        ).count()
        > 0
    )


def _sync_overdue_status(reader_id: int) -> None:
    """将已过应还日且未还的记录标记为逾期。"""
    Borrow.query.filter(
        Borrow.reader_id == reader_id,
        Borrow.status == "借阅中",
        Borrow.due_date < _now(),
    ).update({"status": "逾期"}, synchronize_session=False)


def borrow_book(reader_id: int, book_id: int, operator_type: str = "reader") -> Borrow:
    """借阅图书（事务 + 行级锁）。"""
    rule = _rule()
    _sync_overdue_status(reader_id)

    if _has_overdue_unreturned(reader_id):
        raise BorrowError("存在逾期未还图书，请先归还后再借阅。")

    if _active_borrow_count(reader_id) >= rule.max_books:
        raise BorrowError(f"已达最大借阅数量（{rule.max_books} 本）。")

    try:
        book = (
            db.session.query(Book)
            .filter_by(book_id=book_id)
            .with_for_update()
            .first()
        )
        if not book:
            raise BorrowError("图书不存在。")
        if book.status != "在馆":
            raise BorrowError("该图书当前不可借（已借出）。")

        now = _now()
        due = now + timedelta(days=int(rule.borrow_days))
        record = Borrow(
            reader_id=reader_id,
            book_id=book_id,
            borrow_date=now,
            due_date=due,
            renew_count=0,
            status="借阅中",
        )
        book.status = "借出"
        db.session.add(record)
        Log.write(reader_id, operator_type, "borrow", f"借阅图书 book_id={book_id}")
        db.session.commit()
        return record
    except BorrowError:
        db.session.rollback()
        raise
    except Exception:
        db.session.rollback()
        raise


def return_book(
    reader_id: int,
    book_id: int,
    mark_paid: bool = True,
    operator_type: str = "reader",
) -> dict:
    """归还图书，自动计算逾期费。"""
    try:
        borrow = (
            db.session.query(Borrow)
            .filter(
                Borrow.reader_id == reader_id,
                Borrow.book_id == book_id,
                Borrow.status.in_(["借阅中", "逾期"]),
            )
            .with_for_update()
            .first()
        )
        if not borrow:
            raise BorrowError("未找到该图书的在借记录。")

        book = (
            db.session.query(Book)
            .filter_by(book_id=book_id)
            .with_for_update()
            .first()
        )
        if not book:
            raise BorrowError("图书不存在。")

        rule = _rule()
        now = _now()
        overdue_days = 0
        amount = Decimal("0.00")

        if now > borrow.due_date:
            overdue_days = (now.date() - borrow.due_date.date()).days
            if overdue_days < 0:
                overdue_days = 0
            amount = Decimal(str(overdue_days)) * Decimal(str(rule.fine_per_day))

        borrow.return_date = now
        borrow.status = "已归还"
        book.status = "在馆"

        fee_record = None
        if overdue_days > 0:
            fee_record = OverdueFee(
                borrow_id=borrow.borrow_id,
                overdue_days=overdue_days,
                amount=amount,
                paid=mark_paid,
                pay_time=now if mark_paid else None,
            )
            db.session.add(fee_record)

        Log.write(
            reader_id,
            operator_type,
            "return",
            f"归还 book_id={book_id} 逾期{overdue_days}天 费用{amount}",
        )
        db.session.commit()

        return {
            "borrow": borrow,
            "overdue_days": overdue_days,
            "amount": float(amount),
            "paid": mark_paid,
        }
    except BorrowError:
        db.session.rollback()
        raise
    except Exception:
        db.session.rollback()
        raise


def renew_book(borrow_id: int, reader_id: int) -> Borrow:
    """续借（每本最多一次）。"""
    rule = _rule()
    _sync_overdue_status(reader_id)

    try:
        borrow = (
            db.session.query(Borrow)
            .filter_by(borrow_id=borrow_id, reader_id=reader_id)
            .with_for_update()
            .first()
        )
        if not borrow:
            raise BorrowError("借阅记录不存在。")
        if borrow.status not in ("借阅中", "逾期"):
            raise BorrowError("该记录已归还，无法续借。")
        if borrow.renew_count >= 1:
            raise BorrowError("每本书仅可续借一次。")
        if borrow.due_date < _now():
            raise BorrowError("已逾期，请先归还再借阅。")

        borrow.due_date = _now() + timedelta(days=int(rule.borrow_days))
        borrow.renew_count += 1
        borrow.status = "借阅中"
        Log.write(reader_id, "reader", "renew", f"续借 borrow_id={borrow_id}")
        db.session.commit()
        return borrow
    except BorrowError:
        db.session.rollback()
        raise
    except Exception:
        db.session.rollback()
        raise


def list_reader_borrows(reader_id: int, active_only: bool = False):
    """读者借阅记录。"""
    _sync_overdue_status(reader_id)
    query = Borrow.query.filter_by(reader_id=reader_id)
    if active_only:
        query = query.filter(Borrow.status.in_(["借阅中", "逾期"]))
    return query.order_by(Borrow.borrow_date.desc()).all()


def get_reader_by_card(card_no: str) -> Optional[Reader]:
    return Reader.query.filter_by(card_no=card_no.strip()).first()


def list_overdue_borrows():
    """逾期未还列表（管理端催还）。"""
    now = _now()
    records = (
        Borrow.query.filter(
            Borrow.status.in_(["借阅中", "逾期"]),
            Borrow.return_date.is_(None),
            Borrow.due_date < now,
        )
        .order_by(Borrow.due_date.asc())
        .all()
    )
    for r in records:
        if r.status == "借阅中":
            r.status = "逾期"
        r.overdue_days = max(0, (now - r.due_date).days)
    db.session.commit()
    return records


def set_notice_remark(borrow_id: int, remark: str, operator_id: int = 0) -> Borrow:
    borrow = Borrow.query.get(borrow_id)
    if not borrow:
        raise BorrowError("借阅记录不存在。")
    borrow.notice_remark = remark.strip() or None
    Log.write(
        operator_id,
        "admin",
        "overdue_notice",
        f"催还 borrow_id={borrow_id} 备注={remark}",
    )
    db.session.commit()
    return borrow
