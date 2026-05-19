"""图书分类管理。"""
from __future__ import annotations

from extensions import db
from models.book import Book
from models.category import Category
from models.logs import Log


class CategoryServiceError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def list_all():
    return Category.query.order_by(Category.category_id).all()


def get_category(category_id: int):
    return Category.query.get(category_id)


def create_category(data: dict, operator_id: int = 0) -> Category:
    if Category.query.filter_by(name=data["name"].strip()).first():
        raise CategoryServiceError("分类名称已存在。")
    cat = Category(
        name=data["name"].strip(),
        description=data.get("description", "").strip() or None,
    )
    db.session.add(cat)
    Log.write(operator_id, "admin", "category_create", f"新增分类 {cat.name}")
    db.session.commit()
    return cat


def update_category(category_id: int, data: dict, operator_id: int = 0) -> Category:
    cat = Category.query.get(category_id)
    if not cat:
        raise CategoryServiceError("分类不存在。")
    exists = Category.query.filter(
        Category.name == data["name"].strip(),
        Category.category_id != category_id,
    ).first()
    if exists:
        raise CategoryServiceError("分类名称已存在。")
    cat.name = data["name"].strip()
    cat.description = data.get("description", "").strip() or None
    Log.write(operator_id, "admin", "category_update", f"修改分类 id={category_id}")
    db.session.commit()
    return cat


def delete_category(category_id: int, operator_id: int = 0) -> None:
    cat = Category.query.get(category_id)
    if not cat:
        raise CategoryServiceError("分类不存在。")
    if Book.query.filter_by(category_id=category_id).count() > 0:
        raise CategoryServiceError("该分类下仍有图书，无法删除。")
    name = cat.name
    db.session.delete(cat)
    Log.write(operator_id, "admin", "category_delete", f"删除分类 {name}")
    db.session.commit()
