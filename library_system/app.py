"""图书馆管理系统 - 应用入口。"""
from __future__ import annotations

import os
from typing import Optional

from flask import Flask, jsonify, redirect, render_template, url_for
from flask_login import current_user

from config import get_config
from extensions import db, login_manager


def create_app(config_name: Optional[str] = None) -> Flask:
    """应用工厂。"""
    app = Flask(__name__)
    cfg = get_config(config_name)()
    app.config.from_object(cfg)
    app.config["SQLALCHEMY_DATABASE_URI"] = cfg.SQLALCHEMY_DATABASE_URI

    db.init_app(app)
    import models  # noqa: F401  # 注册 ORM 模型

    login_manager.init_app(app)
    register_login_manager()
    register_blueprints(app)
    register_routes(app)

    return app


def register_login_manager() -> None:
    """Flask-Login 用户加载。"""

    @login_manager.user_loader
    def load_user(user_id: str):
        from services.auth_service import load_portal_user

        return load_portal_user(user_id)


def register_blueprints(app: Flask) -> None:
    """注册蓝图。"""
    from routes.admin_routes import admin_bp
    from routes.auth_routes import auth_bp
    from routes.book_routes import book_bp
    from routes.borrow_routes import borrow_bp
    from routes.reader_routes import reader_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(borrow_bp)
    app.register_blueprint(reader_bp)
    app.register_blueprint(admin_bp)


def register_routes(app: Flask) -> None:
    """全局路由。"""

    @app.route("/")
    def index():
        if current_user.is_authenticated:
            if current_user.role == "reader":
                return redirect(url_for("reader.dashboard"))
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("auth.login"))

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "message": "图书馆管理系统运行中"})

    @app.route("/health/db")
    def health_db():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify({"status": "ok", "database": "connected"})
        except Exception as exc:  # noqa: BLE001
            return (
                jsonify(
                    {
                        "status": "error",
                        "database": "disconnected",
                        "detail": str(exc),
                    }
                ),
                503,
            )


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.environ.get("FLASK_HOST", "0.0.0.0"),
        port=int(os.environ.get("FLASK_PORT", "5000")),
        debug=app.debug,
    )
