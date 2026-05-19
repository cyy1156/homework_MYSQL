"""功能冒烟：登录与各角色首页可达。"""
from __future__ import annotations

from tests.conftest import login


def test_reader_books_page(client):
    login(client, "R2024001", user_type="reader")
    rv = client.get("/reader/books")
    assert rv.status_code == 200
    assert "图书".encode("utf-8") in rv.data or b"book" in rv.data.lower()


def test_reader_borrows_page(client):
    login(client, "R2024001", user_type="reader")
    rv = client.get("/reader/borrows")
    assert rv.status_code == 200


def test_admin_dashboard(client):
    login(client, "librarian", user_type="admin")
    rv = client.get("/admin/")
    assert rv.status_code == 200


def test_login_fail(client):
    rv = client.post(
        "/auth/login",
        data={"account": "R2024001", "password": "wrong", "user_type": "reader"},
    )
    assert rv.status_code == 200
    assert "错误".encode("utf-8") in rv.data or b"danger" in rv.data
