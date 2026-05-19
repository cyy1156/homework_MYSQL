"""
阶段 4 数据库迁移：为 borrow 表增加 notice_remark 列。
若库由最新 init.sql 初始化则无需执行。

用法: python scripts/migrate_phase4.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pymysql

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config import DevelopmentConfig  # noqa: E402

SQL = """
ALTER TABLE borrow
  ADD COLUMN notice_remark VARCHAR(255) NULL COMMENT '逾期催还备注' AFTER status
"""


def main() -> None:
    cfg = DevelopmentConfig()
    conn = pymysql.connect(
        host=cfg.DB_HOST,
        port=int(cfg.DB_PORT),
        user=cfg.DB_USER,
        password=cfg.DB_PASSWORD,
        database=cfg.DB_NAME,
        charset="utf8mb4",
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA=%s AND TABLE_NAME='borrow' AND COLUMN_NAME='notice_remark'",
                (cfg.DB_NAME,),
            )
            exists = cur.fetchone()[0] > 0
            if exists:
                print("notice_remark 列已存在，跳过迁移。")
                return
            cur.execute(SQL)
        conn.commit()
        print("阶段 4 迁移完成：已添加 borrow.notice_remark。")
    except pymysql.Error as exc:
        print(f"迁移失败: {exc}")
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
