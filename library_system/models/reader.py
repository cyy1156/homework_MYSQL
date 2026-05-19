from extensions import db


class Reader(db.Model):
    __tablename__ = "reader"

    reader_id = db.Column(db.Integer, primary_key=True)
    card_no = db.Column(db.String(32), unique=True, nullable=False)
    name = db.Column(db.String(64), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    register_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(16), nullable=False, default="正常")
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    borrows = db.relationship("Borrow", back_populates="reader", lazy="dynamic")

    def __repr__(self):
        return f"<Reader {self.card_no}>"
