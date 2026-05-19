from extensions import db


class OverdueFee(db.Model):
    __tablename__ = "overdue_fee"

    fee_id = db.Column(db.Integer, primary_key=True)
    borrow_id = db.Column(
        db.Integer, db.ForeignKey("borrow.borrow_id"), unique=True, nullable=False
    )
    overdue_days = db.Column(db.Integer, nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    paid = db.Column(db.Boolean, nullable=False, default=False)
    pay_time = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    borrow = db.relationship("Borrow", back_populates="overdue_fee")
