from extensions import db


class Borrow(db.Model):
    __tablename__ = "borrow"

    borrow_id = db.Column(db.Integer, primary_key=True)
    reader_id = db.Column(db.Integer, db.ForeignKey("reader.reader_id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("book.book_id"), nullable=False)
    borrow_date = db.Column(db.DateTime, nullable=False)
    due_date = db.Column(db.DateTime, nullable=False)
    return_date = db.Column(db.DateTime)
    renew_count = db.Column(db.Integer, nullable=False, default=0)
    status = db.Column(db.String(16), nullable=False, default="借阅中")
    notice_remark = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    reader = db.relationship("Reader", back_populates="borrows")
    book = db.relationship("Book", back_populates="borrows")
    overdue_fee = db.relationship(
        "OverdueFee", back_populates="borrow", uselist=False
    )
