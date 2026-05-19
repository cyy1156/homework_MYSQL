"""认证路由：登录、登出。"""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from services import auth_service

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(_home_for_role(current_user.role))

    if request.method == "POST":
        account = request.form.get("account", "").strip()
        password = request.form.get("password", "")
        user_type = request.form.get("user_type", "reader")

        user = None
        if user_type == "reader":
            user = auth_service.authenticate_reader(account, password)
        else:
            user = auth_service.authenticate_admin(account, password)

        if user:
            remember = request.form.get("remember") == "on"
            auth_service.login_portal_user(user, remember=remember)
            flash(f"欢迎，{user.display_name}！", "success")
            next_url = request.args.get("next")
            if next_url:
                return redirect(next_url)
            return redirect(_home_for_role(user.role))

        flash("账号或密码错误，或账号已冻结。", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
@login_required
def logout():
    auth_service.logout_portal_user()
    flash("您已安全退出。", "info")
    return redirect(url_for("auth.login"))


def _home_for_role(role: str):
    if role == "reader":
        return url_for("reader.dashboard")
    return url_for("admin.dashboard")
