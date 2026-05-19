"""权限测试：读者不得访问管理端。"""
from __future__ import annotations

from tests.conftest import login

ADMIN_URLS = [
    "/admin/",
    "/admin/books",
    "/admin/readers",
    "/admin/borrow/",
    "/admin/overdue",
]

SYSADMIN_URLS = [
    "/admin/statistics",
    "/admin/categories",
    "/admin/rules",
    "/admin/admins",
    "/admin/logs",
    "/admin/backup",
]


def test_reader_forbidden_admin_pages(client):
    login(client, "R2024001", user_type="reader")
    for url in ADMIN_URLS + SYSADMIN_URLS:
        rv = client.get(url)
        assert rv.status_code == 403, f"{url} should be 403 for reader"


def test_librarian_can_access_books(client):
    login(client, "librarian", user_type="admin")
    rv = client.get("/admin/books")
    assert rv.status_code == 200


def test_librarian_forbidden_sysadmin_pages(client):
    login(client, "librarian", user_type="admin")
    for url in SYSADMIN_URLS:
        rv = client.get(url)
        assert rv.status_code == 403, f"{url} should be 403 for librarian"


def test_sysadmin_can_access_statistics(client):
    login(client, "admin", user_type="admin")
    rv = client.get("/admin/statistics")
    assert rv.status_code == 200
