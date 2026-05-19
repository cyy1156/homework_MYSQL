"""pytest 公共配置（需 MySQL 已初始化且可连接）。"""
from __future__ import annotations

import pytest

from app import create_app
from extensions import db


@pytest.fixture(scope="session")
def app():
    application = create_app()
    application.config["TESTING"] = True
    application.config["LOGIN_DISABLED"] = False
    with application.app_context():
        try:
            db.session.execute(db.text("SELECT 1"))
        except Exception as exc:  # noqa: BLE001
            pytest.skip(f"MySQL 不可用，跳过集成测试: {exc}")
    yield application


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def app_ctx(app):
    with app.app_context():
        yield app


def login(client, account: str, password: str = "123456", user_type: str = "reader"):
    """登录并返回响应。"""
    return client.post(
        "/auth/login",
        data={"account": account, "password": password, "user_type": user_type},
        follow_redirects=False,
    )
