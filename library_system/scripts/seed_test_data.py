"""插入测试用户（读者、管理员），默认密码 123456。"""
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app import create_app
from extensions import db
from models.admin import Admin
from models.reader import Reader
from utils.password import hash_password


def main():
    app = create_app()
    with app.app_context():
        if Reader.query.filter_by(card_no="R2024001").first():
            print("Test users already exist. Skip.")
            return

        pwd = hash_password("123456")

        readers = [
            Reader(
                card_no="R2024001",
                name="张三",
                password_hash=pwd,
                phone="13800000001",
                email="zhangsan@example.com",
                register_date=date(2024, 9, 1),
                status="正常",
            ),
            Reader(
                card_no="R2024002",
                name="李四",
                password_hash=pwd,
                phone="13800000002",
                email="lisi@example.com",
                register_date=date(2024, 9, 1),
                status="正常",
            ),
        ]
        admins = [
            Admin(
                username="librarian",
                password_hash=pwd,
                real_name="王馆员",
                role="librarian",
                status="正常",
            ),
            Admin(
                username="admin",
                password_hash=pwd,
                real_name="系统管理员",
                role="sysadmin",
                status="正常",
            ),
        ]

        db.session.add_all(readers + admins)
        db.session.commit()
        print("Seed OK. Test accounts (password: 123456):")
        print("  Reader:  R2024001 / R2024002")
        print("  Admin:   librarian (图书管理员)")
        print("  Admin:   admin (系统管理员)")


if __name__ == "__main__":
    main()
