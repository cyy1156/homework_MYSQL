"""图书查询（预留公共 API，阶段 3 由读者端页面承载）。"""
from flask import Blueprint

book_bp = Blueprint("book", __name__, url_prefix="/books")
