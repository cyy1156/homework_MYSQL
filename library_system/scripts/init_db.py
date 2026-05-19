"""
通过 Python 执行 SQL 文件（避免 PowerShell 管道乱码、中文路径 source 失败）。
用法: python scripts/init_db.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pymysql

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config import DevelopmentConfig  # noqa: E402


def split_sql(content: str) -> list[str]:
    """按分号拆分 SQL，去掉空语句与行注释。"""
    statements = []
    buffer: list[str] = []
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        buffer.append(line)
        if stripped.endswith(";"):
            stmt = "\n".join(buffer).strip().rstrip(";").strip()
            if stmt:
                statements.append(stmt)
            buffer = []
    if buffer:
        stmt = "\n".join(buffer).strip().rstrip(";").strip()
        if stmt:
            statements.append(stmt)
    return statements


def run_sql_file(conn: pymysql.Connection, path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    cursor = conn.cursor()
    for stmt in split_sql(text):
        cursor.execute(stmt)
    cursor.close()


def get_connection(with_db: bool = True) -> pymysql.Connection:
    cfg = DevelopmentConfig()
    kwargs = {
        "host": cfg.DB_HOST,
        "port": int(cfg.DB_PORT),
        "user": cfg.DB_USER,
        "password": cfg.DB_PASSWORD,
        "charset": "utf8mb4",
        "autocommit": True,
    }
    if with_db:
        kwargs["database"] = cfg.DB_NAME
    return pymysql.connect(**kwargs)


def main() -> None:
    init_file = ROOT / "database" / "init.sql"
    test_file = ROOT / "database" / "test_data.sql"

    if not init_file.exists():
        raise FileNotFoundError(init_file)

    print(">>> Step 1/3: init.sql (create database & tables)...")
    conn = get_connection(with_db=False)
    try:
        run_sql_file(conn, init_file)
    finally:
        conn.close()

    print(">>> Step 2/3: test_data.sql ...")
    conn = get_connection(with_db=True)
    try:
        run_sql_file(conn, test_file)
    finally:
        conn.close()

    print(">>> Step 3/3: seed test users...")
    subprocess.check_call(
        [sys.executable, str(ROOT / "scripts" / "seed_test_data.py")],
        cwd=str(ROOT),
    )

    print()
    print(">>> Database ready. Start: python app.py")
    print("    Reader:    R2024001 / 123456")
    print("    Librarian: librarian / 123456")
    print("    Sysadmin:  admin / 123456")


if __name__ == "__main__":
    try:
        main()
    except pymysql.Error as exc:
        print(f"MySQL error: {exc}")
        sys.exit(1)
