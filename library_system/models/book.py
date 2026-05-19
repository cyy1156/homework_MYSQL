from extensions import db


class Book(db.Model):
    __tablename__ = "book"

    book_id = db.Column(db.Integer, primary_key=True)
    isbn = db.Column(db.String(32), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=False)
    publisher = db.Column(db.String(100))
    publish_date = db.Column(db.Date)
    location = db.Column(db.String(64))
    status = db.Column(db.String(16), nullable=False, default="在馆")
    category_id = db.Column(db.Integer, db.ForeignKey("category.category_id"), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(
        db.DateTime, server_default=db.func.now(), onupdate=db.func.now()
    )

    category = db.relationship("Category", back_populates="books")
    borrows = db.relationship("Borrow", back_populates="book", lazy="dynamic")

    def __repr__(self):
        return f"<Book {self.title}>"
