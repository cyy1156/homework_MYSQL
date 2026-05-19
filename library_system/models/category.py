from extensions import db


class Category(db.Model):
    __tablename__ = "category"

    category_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    books = db.relationship("Book", back_populates="category", lazy="dynamic")

    def __repr__(self):
        return f"<Category {self.name}>"
