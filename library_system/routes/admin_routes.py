"""管理端路由。"""
import json
import subprocess
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required

from extensions import db
from models.book import Book
from models.borrow_rule import BorrowRule
from models.logs import Log
from models.reader import Reader
from services import (
    admin_account_service,
    backup_service,
    book_service,
    borrow_service,
    category_service,
    log_service,
    reader_service,
    rule_service,
    statistic_service,
)
from services.admin_account_service import AdminAccountError
from services.backup_service import BackupError
from services.book_service import BookServiceError
from services.borrow_service import BorrowError
from services.category_service import CategoryServiceError
from services.reader_service import ReaderServiceError
from services.rule_service import RuleServiceError
from utils.decorators import admin_required, sysadmin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _op_id():
    return current_user.entity_id


@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    stats = {
        "book_count": Book.query.count(),
        "reader_count": Reader.query.count(),
        "available_books": Book.query.filter_by(status="在馆").count(),
    }
    rule = BorrowRule.get_active()
    return render_template("admin/dashboard.html", stats=stats, rule=rule)


# ---------- 图书管理 ----------
@admin_bp.route("/books")
@login_required
@admin_required
def books():
    pagination = book_service.search_books(
        title=request.args.get("title") or None,
        author=request.args.get("author") or None,
        category_id=request.args.get("category_id", type=int),
        page=request.args.get("page", 1, type=int),
        per_page=10,
    )
    return render_template(
        "admin/books.html",
        pagination=pagination,
        categories=book_service.list_categories(),
        title=request.args.get("title", ""),
        author=request.args.get("author", ""),
        category_id=request.args.get("category_id", type=int),
    )


@admin_bp.route("/books/add", methods=["GET", "POST"])
@login_required
@admin_required
def book_add():
    if request.method == "POST":
        try:
            publish_date = request.form.get("publish_date") or None
            book_service.create_book(
                {
                    "isbn": request.form["isbn"],
                    "title": request.form["title"],
                    "author": request.form["author"],
                    "publisher": request.form.get("publisher"),
                    "publish_date": datetime.strptime(publish_date, "%Y-%m-%d").date()
                    if publish_date
                    else None,
                    "location": request.form.get("location"),
                    "category_id": request.form["category_id"],
                    "status": request.form.get("status", "在馆"),
                },
                _op_id(),
            )
            flash("图书添加成功。", "success")
            return redirect(url_for("admin.books"))
        except BookServiceError as exc:
            flash(exc.message, "danger")
    return render_template(
        "admin/book_form.html", book=None, categories=book_service.list_categories()
    )


@admin_bp.route("/books/<int:book_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def book_edit(book_id):
    book = book_service.get_book(book_id)
    if not book:
        flash("图书不存在。", "danger")
        return redirect(url_for("admin.books"))
    if request.method == "POST":
        try:
            publish_date = request.form.get("publish_date") or None
            book_service.update_book(
                book_id,
                {
                    "isbn": request.form["isbn"],
                    "title": request.form["title"],
                    "author": request.form["author"],
                    "publisher": request.form.get("publisher"),
                    "publish_date": datetime.strptime(publish_date, "%Y-%m-%d").date()
                    if publish_date
                    else None,
                    "location": request.form.get("location"),
                    "category_id": request.form["category_id"],
                    "status": request.form.get("status"),
                },
                _op_id(),
            )
            flash("图书更新成功。", "success")
            return redirect(url_for("admin.books"))
        except BookServiceError as exc:
            flash(exc.message, "danger")
    return render_template(
        "admin/book_form.html", book=book, categories=book_service.list_categories()
    )


@admin_bp.route("/books/<int:book_id>/delete", methods=["POST"])
@login_required
@admin_required
def book_delete(book_id):
    try:
        book_service.delete_book(book_id, _op_id())
        flash("图书已删除。", "success")
    except BookServiceError as exc:
        flash(exc.message, "danger")
    return redirect(url_for("admin.books"))


# ---------- 读者管理 ----------
@admin_bp.route("/readers")
@login_required
@admin_required
def readers():
    pagination = reader_service.list_readers(
        keyword=request.args.get("keyword") or None,
        page=request.args.get("page", 1, type=int),
    )
    return render_template(
        "admin/readers.html",
        pagination=pagination,
        keyword=request.args.get("keyword", ""),
    )


@admin_bp.route("/readers/add", methods=["GET", "POST"])
@login_required
@admin_required
def reader_add():
    if request.method == "POST":
        try:
            reader_service.create_reader(
                {
                    "card_no": request.form["card_no"],
                    "name": request.form["name"],
                    "password": request.form.get("password"),
                    "phone": request.form.get("phone"),
                    "email": request.form.get("email"),
                    "status": request.form.get("status", "正常"),
                },
                _op_id(),
            )
            flash("读者添加成功。", "success")
            return redirect(url_for("admin.readers"))
        except ReaderServiceError as exc:
            flash(exc.message, "danger")
    return render_template("admin/reader_form.html", reader=None)


@admin_bp.route("/readers/<int:reader_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def reader_edit(reader_id):
    reader = reader_service.get_reader(reader_id)
    if not reader:
        flash("读者不存在。", "danger")
        return redirect(url_for("admin.readers"))
    if request.method == "POST":
        try:
            reader_service.update_reader(
                reader_id,
                {
                    "card_no": request.form["card_no"],
                    "name": request.form["name"],
                    "password": request.form.get("password"),
                    "phone": request.form.get("phone"),
                    "email": request.form.get("email"),
                    "status": request.form.get("status"),
                },
                _op_id(),
            )
            flash("读者信息已更新。", "success")
            return redirect(url_for("admin.readers"))
        except ReaderServiceError as exc:
            flash(exc.message, "danger")
    return render_template("admin/reader_form.html", reader=reader)


@admin_bp.route("/readers/<int:reader_id>/delete", methods=["POST"])
@login_required
@admin_required
def reader_delete(reader_id):
    try:
        reader_service.delete_reader(reader_id, _op_id())
        flash("读者已删除。", "success")
    except ReaderServiceError as exc:
        flash(exc.message, "danger")
    return redirect(url_for("admin.readers"))


# ---------- 分类管理（系统管理员） ----------
@admin_bp.route("/categories")
@login_required
@sysadmin_required
def categories():
    return render_template(
        "admin/categories.html", categories=category_service.list_all()
    )


@admin_bp.route("/categories/add", methods=["POST"])
@login_required
@sysadmin_required
def category_add():
    try:
        category_service.create_category(
            {
                "name": request.form["name"],
                "description": request.form.get("description"),
            },
            _op_id(),
        )
        flash("分类添加成功。", "success")
    except CategoryServiceError as exc:
        flash(exc.message, "danger")
    return redirect(url_for("admin.categories"))


@admin_bp.route("/categories/<int:category_id>/edit", methods=["POST"])
@login_required
@sysadmin_required
def category_edit(category_id):
    try:
        category_service.update_category(
            category_id,
            {
                "name": request.form["name"],
                "description": request.form.get("description"),
            },
            _op_id(),
        )
        flash("分类已更新。", "success")
    except CategoryServiceError as exc:
        flash(exc.message, "danger")
    return redirect(url_for("admin.categories"))


@admin_bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@login_required
@sysadmin_required
def category_delete(category_id):
    try:
        category_service.delete_category(category_id, _op_id())
        flash("分类已删除。", "success")
    except CategoryServiceError as exc:
        flash(exc.message, "danger")
    return redirect(url_for("admin.categories"))


# ---------- 借阅规则（系统管理员） ----------
@admin_bp.route("/rules", methods=["GET", "POST"])
@login_required
@sysadmin_required
def rules():
    rule = rule_service.get_active_rule()
    if request.method == "POST":
        try:
            rule_service.update_rule(
                {
                    "max_books": request.form["max_books"],
                    "borrow_days": request.form["borrow_days"],
                    "fine_per_day": request.form["fine_per_day"],
                },
                _op_id(),
            )
            flash("借阅规则已保存。", "success")
            return redirect(url_for("admin.rules"))
        except (RuleServiceError, ValueError) as exc:
            flash(getattr(exc, "message", str(exc)), "danger")
    return render_template("admin/rules.html", rule=rule)


# ---------- 逾期催还 ----------
@admin_bp.route("/overdue")
@login_required
@admin_required
def overdue():
    records = borrow_service.list_overdue_borrows()
    return render_template("admin/overdue.html", records=records)


@admin_bp.route("/overdue/<int:borrow_id>/notice", methods=["POST"])
@login_required
@admin_required
def overdue_notice(borrow_id):
    try:
        borrow_service.set_notice_remark(
            borrow_id, request.form.get("remark", ""), _op_id()
        )
        flash("催还备注已保存。", "success")
    except BorrowError as exc:
        flash(exc.message, "danger")
    return redirect(url_for("admin.overdue"))


# ---------- 统计报表（系统管理员） ----------
@admin_bp.route("/statistics")
@login_required
@sysadmin_required
def statistics():
    chart_data = {
        "top_books": statistic_service.top_books(10),
        "top_readers": statistic_service.top_readers(10),
        "by_month": statistic_service.borrows_by_month(12),
        "categories": statistic_service.category_share(),
    }
    summary = statistic_service.dashboard_summary()
    return render_template(
        "admin/statistics.html",
        summary=summary,
        chart_json=json.dumps(chart_data, ensure_ascii=False),
    )


# ---------- 权限管理（系统管理员） ----------
@admin_bp.route("/admins")
@login_required
@sysadmin_required
def admins():
    return render_template(
        "admin/admins.html", admins=admin_account_service.list_admins()
    )


@admin_bp.route("/admins/add", methods=["GET", "POST"])
@login_required
@sysadmin_required
def admin_add():
    if request.method == "POST":
        try:
            admin_account_service.create_admin(
                {
                    "username": request.form["username"],
                    "real_name": request.form["real_name"],
                    "password": request.form.get("password"),
                    "role": request.form.get("role", "librarian"),
                    "status": request.form.get("status", "正常"),
                },
                _op_id(),
            )
            flash("管理员账号已创建。", "success")
            return redirect(url_for("admin.admins"))
        except AdminAccountError as exc:
            flash(exc.message, "danger")
    return render_template("admin/admin_form.html", admin=None)


@admin_bp.route("/admins/<int:admin_id>/edit", methods=["GET", "POST"])
@login_required
@sysadmin_required
def admin_edit(admin_id):
    admin = admin_account_service.get_admin(admin_id)
    if not admin:
        flash("管理员不存在。", "danger")
        return redirect(url_for("admin.admins"))
    if request.method == "POST":
        try:
            admin_account_service.update_admin(
                admin_id,
                {
                    "username": request.form["username"],
                    "real_name": request.form["real_name"],
                    "password": request.form.get("password"),
                    "role": request.form.get("role"),
                    "status": request.form.get("status"),
                },
                _op_id(),
            )
            flash("管理员信息已更新。", "success")
            return redirect(url_for("admin.admins"))
        except AdminAccountError as exc:
            flash(exc.message, "danger")
    return render_template("admin/admin_form.html", admin=admin)


@admin_bp.route("/admins/<int:admin_id>/delete", methods=["POST"])
@login_required
@sysadmin_required
def admin_delete(admin_id):
    try:
        admin_account_service.delete_admin(admin_id, _op_id())
        flash("管理员已删除。", "success")
    except AdminAccountError as exc:
        flash(exc.message, "danger")
    return redirect(url_for("admin.admins"))


# ---------- 操作日志（系统管理员） ----------
@admin_bp.route("/logs")
@login_required
@sysadmin_required
def logs():
    pagination = log_service.list_logs(
        page=request.args.get("page", 1, type=int),
        action=request.args.get("action") or None,
        operator_type=request.args.get("operator_type") or None,
    )
    return render_template(
        "admin/logs.html",
        pagination=pagination,
        actions=log_service.distinct_actions(),
        action_filter=request.args.get("action", ""),
        operator_type_filter=request.args.get("operator_type", ""),
    )


# ---------- 数据备份（系统管理员） ----------
@admin_bp.route("/backup", methods=["GET", "POST"])
@login_required
@sysadmin_required
def backup():
    if request.method == "POST":
        try:
            path, method = backup_service.create_backup()
            Log.write(
                _op_id(),
                "admin",
                "backup",
                f"数据库备份 {path.name} ({method})",
            )
            db.session.commit()
            flash(f"备份成功：{path.name}（{method}）", "success")
        except (BackupError, OSError, subprocess.CalledProcessError) as exc:
            flash(f"备份失败：{exc}", "danger")
        return redirect(url_for("admin.backup"))

    return render_template(
        "admin/backup.html", backups=backup_service.list_backups()
    )


@admin_bp.route("/backup/download/<filename>")
@login_required
@sysadmin_required
def backup_download(filename):
    path = backup_service.get_backup_path(filename)
    if not path:
        flash("备份文件不存在。", "danger")
        return redirect(url_for("admin.backup"))
    return send_file(path, as_attachment=True, download_name=path.name)
