from extensions import db


class Log(db.Model):
    __tablename__ = "log"

    log_id = db.Column(db.BigInteger, primary_key=True)
    operator_id = db.Column(db.Integer, nullable=False)
    operator_type = db.Column(db.String(16), nullable=False)
    action = db.Column(db.String(64), nullable=False)
    detail = db.Column(db.Text)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    @classmethod
    def write(cls, operator_id, operator_type, action, detail=None):
        entry = cls(
            operator_id=operator_id,
            operator_type=operator_type,
            action=action,
            detail=detail,
        )
        db.session.add(entry)
        return entry
