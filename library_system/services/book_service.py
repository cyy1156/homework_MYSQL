"""图书业务。"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from extensions import db
from models.book import Book
from models.borrow import Borrow
from models.category import Category
from models.logs import Log


class BookServiceError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def search_books(
    title: Optional[str] = None,
    author: Optional[str] = None,
    category_id: Optional[int] = None,
    status: Optional[str] = None,
    page: int = 1,
    per_page: int = 10,
):
    query = Book.query
    if title:
        query = query.filter(Book.title.like(f"%{title.strip()}%"))
    if author:
        query = query.filter(Book.author.like(f"%{author.strip()}%"))
    if category_id:
        query = query.filter(Book.category_id == category_id)
    if status:
        query = query.filter(Book.status == status)
    return query.order_by(Book.book_id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )


def get_book(book_id: int) -> Optional[Book]:
    return Book.query.get(book_id)


def list_categories():
    return Category.query.order_by(Category.category_id).all()


def create_book(data: dict, operator_id: int = 0) -> Book:
    if Book.query.filter_by(isbn=data["isbn"].strip()).first():
        raise BookServiceError("ISBN 已存在。")
    book = Book(
        isbn=data["isbn"].strip(),
        title=data["title"].strip(),
        author=data["author"].strip(),
        publisher=data.get("publisher", "").strip() or None,
        publish_date=data.get("publish_date") or None,
        location=data.get("location", "").strip() or None,
        status=data.get("status", "在馆"),
        category_id=int(data["category_id"]),
    )
    db.session.add(book)
    Log.write(operator_id, "admin", "book_create", f"新增图书 {book.title}")
    db.session.commit()
    return book


def update_book(book_id: int, data: dict, operator_id: int = 0) -> Book:
    book = Book.query.get(book_id)
    if not book:
        raise BookServiceError("图书不存在。")
    exists = Book.query.filter(
        Book.isbn == data["isbn"].strip(), Book.book_id != book_id
    ).first()
    if exists:
        raise BookServiceError("ISBN 已被其他图书使用。")
    book.isbn = data["isbn"].strip()
    book.title = data["title"].strip()
    book.author = data["author"].strip()
    book.publisher = data.get("publisher", "").strip() or None
    book.publish_date = data.get("publish_date") or None
    book.location = data.get("location", "").strip() or None
    book.category_id = int(data["category_id"])
    if data.get("status"):
        book.status = data["status"]
    Log.write(operator_id, "admin", "book_update", f"修改图书 id={book_id}")
    db.session.commit()
    return book


def delete_book(book_id: int, operator_id: int = 0) -> None:
    book = Book.query.get(book_id)
    if not book:
        raise BookServiceError("图书不存在。")
    active = Borrow.query.filter(
        Borrow.book_id == book_id,
        Borrow.status.in_(["借阅中", "逾期"]),
    ).count()
    if active > 0:
        raise BookServiceError("该图书有在借记录，无法删除。")
    title = book.title
    db.session.delete(book)
    Log.write(operator_id, "admin", "book_delete", f"删除图书 {title}")
    db.session.commit()
