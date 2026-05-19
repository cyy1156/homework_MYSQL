"""读者端路由。"""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from services import book_service, borrow_service, reader_service
from services.borrow_service import BorrowError
from services.reader_service import ReaderServiceError
from utils.decorators import login_required_role

reader_bp = Blueprint("reader", __name__, url_prefix="/reader")


@reader_bp.route("/")
@login_required
@login_required_role("reader")
def dashboard():
    books = book_service.search_books(status="在馆", page=1, per_page=8).items
    active = borrow_service.list_reader_borrows(
        current_user.entity_id, active_only=True
    )
    return render_template(
        "reader/dashboard.html", books=books, active_count=len(active)
    )


@reader_bp.route("/books")
@login_required
@login_required_role("reader")
def books():
    title = request.args.get("title", "")
    author = request.args.get("author", "")
    category_id = request.args.get("category_id", type=int)
    page = request.args.get("page", 1, type=int)

    pagination = book_service.search_books(
        title=title or None,
        author=author or None,
        category_id=category_id,
        page=page,
        per_page=10,
    )
    categories = book_service.list_categories()
    return render_template(
        "reader/books.html",
        pagination=pagination,
        categories=categories,
        title=title,
        author=author,
        category_id=category_id,
    )


@reader_bp.route("/borrows")
@login_required
@login_required_role("reader")
def borrows():
    records = borrow_service.list_reader_borrows(current_user.entity_id)
    return render_template("reader/borrows.html", records=records)


@reader_bp.route("/borrow/<int:book_id>", methods=["POST"])
@login_required
@login_required_role("reader")
def borrow_book(book_id):
    try:
        borrow_service.borrow_book(current_user.entity_id, book_id)
        flash("借阅成功！", "success")
    except BorrowError as exc:
        flash(exc.message, "danger")
    return redirect(request.referrer or url_for("reader.books"))


@reader_bp.route("/return/<int:book_id>", methods=["POST"])
@login_required
@login_required_role("reader")
def return_book(book_id):
    try:
        result = borrow_service.return_book(current_user.entity_id, book_id)
        if result["overdue_days"] > 0:
            flash(
                f"归还成功。逾期 {result['overdue_days']} 天，"
                f"应缴费用 {result['amount']:.2f} 元。",
                "warning",
            )
        else:
            flash("归还成功！", "success")
    except BorrowError as exc:
        flash(exc.message, "danger")
    return redirect(request.referrer or url_for("reader.borrows"))


@reader_bp.route("/profile", methods=["GET", "POST"])
@login_required
@login_required_role("reader")
def profile():
    reader = reader_service.get_reader(current_user.entity_id)
    if request.method == "POST":
        try:
            reader_service.update_reader_profile(
                current_user.entity_id,
                {
                    "phone": request.form.get("phone"),
                    "email": request.form.get("email"),
                    "password": request.form.get("password"),
                },
            )
            flash("个人信息已更新。", "success")
            return redirect(url_for("reader.profile"))
        except ReaderServiceError as exc:
            flash(exc.message, "danger")
    return render_template("reader/profile.html", reader=reader)


@reader_bp.route("/renew/<int:borrow_id>", methods=["POST"])
@login_required
@login_required_role("reader")
def renew_book(borrow_id):
    try:
        borrow_service.renew_book(borrow_id, current_user.entity_id)
        flash("续借成功，应还日期已延长。", "success")
    except BorrowError as exc:
        flash(exc.message, "danger")
    return redirect(url_for("reader.borrows"))
