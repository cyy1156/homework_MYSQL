"""并发测试：同书双用户借阅、压力借还。"""
from __future__ import annotations

import threading
import time

from sqlalchemy.exc import OperationalError

from extensions import db
from models.book import Book
from models.reader import Reader
from services import borrow_service
from services.borrow_service import BorrowError


def _two_readers_and_book():
    r1 = Reader.query.filter_by(card_no="R2024001").first()
    r2 = Reader.query.filter_by(card_no="R2024002").first()
    book = Book.query.filter_by(status="在馆").first()
    assert r1 and r2 and book
    return r1, r2, book


def test_concurrent_borrow_same_book(app):
    r1, r2, book = None, None, None
    with app.app_context():
        r1, r2, book = _two_readers_and_book()

    book_id = book.book_id
    results: list = [None, None]

    def worker(reader_id: int, idx: int):
        with app.app_context():
            for attempt in range(5):
                try:
                    borrow_service.borrow_book(reader_id, book_id)
                    results[idx] = "ok"
                    return
                except BorrowError as exc:
                    results[idx] = exc.message
                    return
                except OperationalError:
                    db.session.rollback()
                    if attempt < 4:
                        time.sleep(0.05 * (attempt + 1))
                        continue
                    results[idx] = "deadlock"
                    return

    t1 = threading.Thread(target=worker, args=(r1.reader_id, 0))
    t2 = threading.Thread(target=worker, args=(r2.reader_id, 1))
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    assert results.count("ok") <= 1, results
    assert results.count("ok") >= 1 or any(
        r and ("不可借" in r or "已借出" in r) for r in results
    ), results

    with app.app_context():
        book = Book.query.get(book_id)
        if book.status == "借出":
            for rid in (r1.reader_id, r2.reader_id):
                try:
                    borrow_service.return_book(rid, book_id)
                except BorrowError:
                    pass
            db.session.refresh(book)
        assert book.status == "在馆"


def test_stress_borrow_return_20_times(app_ctx):
    reader = Reader.query.filter_by(card_no="R2024001").first()
    book = Book.query.filter_by(status="在馆").first()
    assert reader and book

    for i in range(20):
        borrow_service.borrow_book(reader.reader_id, book.book_id)
        result = borrow_service.return_book(reader.reader_id, book.book_id)
        assert result["overdue_days"] >= 0

    assert book.status == "在馆"
