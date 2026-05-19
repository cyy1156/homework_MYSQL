"""读者管理业务。"""
from __future__ import annotations

from datetime import date
from typing import Optional

from extensions import db
from models.borrow import Borrow
from models.logs import Log
from models.reader import Reader
from utils.password import hash_password


class ReaderServiceError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def list_readers(keyword: Optional[str] = None, page: int = 1, per_page: int = 10):
    query = Reader.query
    if keyword:
        kw = f"%{keyword.strip()}%"
        query = query.filter(
            db.or_(Reader.name.like(kw), Reader.card_no.like(kw))
        )
    return query.order_by(Reader.reader_id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )


def get_reader(reader_id: int) -> Optional[Reader]:
    return Reader.query.get(reader_id)


def create_reader(data: dict, operator_id: int = 0) -> Reader:
    if Reader.query.filter_by(card_no=data["card_no"].strip()).first():
        raise ReaderServiceError("借书证号已存在。")
    pwd = data.get("password") or "123456"
    reader = Reader(
        card_no=data["card_no"].strip(),
        name=data["name"].strip(),
        password_hash=hash_password(pwd),
        phone=data.get("phone", "").strip() or None,
        email=data.get("email", "").strip() or None,
        register_date=date.today(),
        status=data.get("status", "正常"),
    )
    db.session.add(reader)
    Log.write(operator_id, "admin", "reader_create", f"新增读者 {reader.name}")
    db.session.commit()
    return reader


def update_reader(reader_id: int, data: dict, operator_id: int = 0) -> Reader:
    reader = Reader.query.get(reader_id)
    if not reader:
        raise ReaderServiceError("读者不存在。")
    exists = Reader.query.filter(
        Reader.card_no == data["card_no"].strip(),
        Reader.reader_id != reader_id,
    ).first()
    if exists:
        raise ReaderServiceError("借书证号已被使用。")
    reader.card_no = data["card_no"].strip()
    reader.name = data["name"].strip()
    reader.phone = data.get("phone", "").strip() or None
    reader.email = data.get("email", "").strip() or None
    reader.status = data.get("status", reader.status)
    if data.get("password"):
        reader.password_hash = hash_password(data["password"])
    Log.write(operator_id, "admin", "reader_update", f"修改读者 id={reader_id}")
    db.session.commit()
    return reader


def update_reader_profile(reader_id: int, data: dict) -> Reader:
    """读者自助修改个人信息（不含证号、状态）。"""
    reader = Reader.query.get(reader_id)
    if not reader:
        raise ReaderServiceError("读者不存在。")
    reader.phone = data.get("phone", "").strip() or None
    reader.email = data.get("email", "").strip() or None
    if data.get("password"):
        reader.password_hash = hash_password(data["password"])
    db.session.commit()
    return reader


def delete_reader(reader_id: int, operator_id: int = 0) -> None:
    reader = Reader.query.get(reader_id)
    if not reader:
        raise ReaderServiceError("读者不存在。")
    active = Borrow.query.filter(
        Borrow.reader_id == reader_id,
        Borrow.status.in_(["借阅中", "逾期"]),
    ).count()
    if active > 0:
        raise ReaderServiceError("该读者有未还图书，无法删除。")
    name = reader.name
    db.session.delete(reader)
    Log.write(operator_id, "admin", "reader_delete", f"删除读者 {name}")
    db.session.commit()
