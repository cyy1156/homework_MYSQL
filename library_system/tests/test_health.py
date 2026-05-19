"""健康检查与基础路由。"""
from __future__ import annotations


def test_health(client):
    rv = client.get("/health")
    assert rv.status_code == 200
    assert rv.get_json()["status"] == "ok"


def test_health_db(app, client):
    rv = client.get("/health/db")
    if rv.status_code == 200:
        assert rv.get_json()["database"] == "connected"
