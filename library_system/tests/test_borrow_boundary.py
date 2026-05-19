"""边界测试：续借次数、逾期费计算。"""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from extensions import db
from models.book import Book
from models.borrow_rule import BorrowRule
from models.reader import Reader
from services import borrow_service
from services.borrow_service import BorrowError


def _reader_and_book():
    reader = Reader.query.filter_by(card_no="R2024001", status="正常").first()
    book = Book.query.filter_by(status="在馆").first()
    assert reader and book, "需要测试读者与在馆图书，请先执行 init-db"
    return reader, book


def test_second_renew_rejected(app_ctx):
    reader, book = _reader_and_book()
    record = borrow_service.borrow_book(reader.reader_id, book.book_id)
    try:
        borrow_service.renew_book(record.borrow_id, reader.reader_id)
        with pytest.raises(BorrowError) as exc:
            borrow_service.renew_book(record.borrow_id, reader.reader_id)
        assert "仅可续借一次" in exc.value.message
    finally:
        borrow_service.return_book(reader.reader_id, book.book_id)


def test_overdue_one_day_fine(app_ctx):
    reader, book = _reader_and_book()
    rule = BorrowRule.get_active()
    record = borrow_service.borrow_book(reader.reader_id, book.book_id)
    try:
        record.due_date = datetime.now() - timedelta(days=1)
        db.session.commit()
        result = borrow_service.return_book(reader.reader_id, book.book_id)
        assert result["overdue_days"] == 1
        expected = float(rule.fine_per_day) * 1
        assert abs(result["amount"] - expected) < 0.01
    finally:
        if book.status != "在馆":
            borrow_service.return_book(reader.reader_id, book.book_id)


def test_return_before_due_no_fine(app_ctx):
    reader, book = _reader_and_book()
    record = borrow_service.borrow_book(reader.reader_id, book.book_id)
    try:
        record.due_date = datetime.now() + timedelta(days=5)
        db.session.commit()
        result = borrow_service.return_book(reader.reader_id, book.book_id)
        assert result["overdue_days"] == 0
        assert result["amount"] == 0.0
    finally:
        if book.status != "在馆":
            borrow_service.return_book(reader.reader_id, book.book_id)
