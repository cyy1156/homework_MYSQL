from extensions import db


class BorrowRule(db.Model):
    __tablename__ = "borrow_rule"

    rule_id = db.Column(db.Integer, primary_key=True)
    max_books = db.Column(db.Integer, nullable=False, default=5)
    borrow_days = db.Column(db.Integer, nullable=False, default=30)
    fine_per_day = db.Column(db.Numeric(10, 2), nullable=False, default=0.50)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    updated_at = db.Column(
        db.DateTime, server_default=db.func.now(), onupdate=db.func.now()
    )

    @classmethod
    def get_active(cls):
        return cls.query.filter_by(is_active=True).order_by(cls.rule_id.desc()).first()
