"""借还处理路由（管理员代借代还）。"""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import login_required

from services import borrow_service
from services.borrow_service import BorrowError
from utils.decorators import admin_required

borrow_bp = Blueprint("borrow", __name__, url_prefix="/admin/borrow")


@borrow_bp.route("/", methods=["GET", "POST"])
@login_required
@admin_required
def index():
    result = None
    if request.method == "POST":
        action = request.form.get("action")
        card_no = request.form.get("card_no", "").strip()
        book_id = request.form.get("book_id", type=int)
        mark_paid = request.form.get("mark_paid") == "on"

        reader = borrow_service.get_reader_by_card(card_no)
        if not reader:
            flash("借书证号不存在。", "danger")
            return redirect(url_for("borrow.index"))

        if reader.status != "正常":
            flash("该读者账号已冻结。", "danger")
            return redirect(url_for("borrow.index"))

        try:
            if action == "borrow":
                borrow_service.borrow_book(
                    reader.reader_id, book_id, operator_type="admin"
                )
                flash(f"已为读者 {reader.name} 办理借阅。", "success")
            elif action == "return":
                result = borrow_service.return_book(
                    reader.reader_id,
                    book_id,
                    mark_paid=mark_paid,
                    operator_type="admin",
                )
                if result["overdue_days"] > 0:
                    flash(
                        f"归还成功。逾期 {result['overdue_days']} 天，"
                        f"费用 {result['amount']:.2f} 元"
                        f"{'（已收取）' if mark_paid else '（未收取）'}。",
                        "warning",
                    )
                else:
                    flash(f"已为读者 {reader.name} 办理归还。", "success")
            else:
                flash("未知操作。", "danger")
        except BorrowError as exc:
            flash(exc.message, "danger")

        return redirect(url_for("borrow.index"))

    return render_template("admin/borrow.html", result=result)
