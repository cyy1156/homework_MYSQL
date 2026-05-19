"""数据库备份（导出 SQL）。"""
from __future__ import annotations

import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

import pymysql

from config import BASE_DIR
from config import DevelopmentConfig

BACKUP_DIR = BASE_DIR / "backups"


class BackupError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def _ensure_backup_dir() -> Path:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    return BACKUP_DIR


def list_backups() -> list[Path]:
    _ensure_backup_dir()
    files = sorted(BACKUP_DIR.glob("library_db_*.sql"), reverse=True)
    return files


def create_backup() -> Tuple[Path, str]:
    """生成备份文件，返回 (路径, 方式说明)。"""
    _ensure_backup_dir()
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = BACKUP_DIR / f"library_db_{stamp}.sql"
    cfg = DevelopmentConfig()

    mysqldump = shutil.which("mysqldump")
    if mysqldump:
        cmd = [
            mysqldump,
            f"-h{cfg.DB_HOST}",
            f"-P{cfg.DB_PORT}",
            f"-u{cfg.DB_USER}",
            "--default-character-set=utf8mb4",
            "--single-transaction",
            "--routines",
            "--triggers",
            cfg.DB_NAME,
        ]
        env = None
        if cfg.DB_PASSWORD:
            env = {"MYSQL_PWD": cfg.DB_PASSWORD}
        try:
            with open(out_path, "w", encoding="utf-8") as fh:
                subprocess.run(
                    cmd,
                    stdout=fh,
                    stderr=subprocess.PIPE,
                    check=True,
                    env=env,
                    text=True,
                )
            return out_path, "mysqldump"
        except (subprocess.CalledProcessError, OSError):
            if out_path.exists():
                out_path.unlink()

    _export_via_python(cfg, out_path)
    return out_path, "python"


def _export_via_python(cfg: DevelopmentConfig, out_path: Path) -> None:
    conn = pymysql.connect(
        host=cfg.DB_HOST,
        port=int(cfg.DB_PORT),
        user=cfg.DB_USER,
        password=cfg.DB_PASSWORD or None,
        database=cfg.DB_NAME,
        charset="utf8mb4",
    )
    lines = [
        "-- Library DB backup (Python export)",
        f"-- Generated at {datetime.now().isoformat(timespec='seconds')}",
        "SET NAMES utf8mb4;",
        "SET FOREIGN_KEY_CHECKS=0;",
    ]
    try:
        with conn.cursor() as cur:
            cur.execute("SHOW TABLES")
            tables = [row[0] for row in cur.fetchall()]
            for table in tables:
                cur.execute(f"SHOW CREATE TABLE `{table}`")
                create_sql = cur.fetchone()[1]
                lines.append(f"\nDROP TABLE IF EXISTS `{table}`;")
                lines.append(f"{create_sql};")
                cur.execute(f"SELECT * FROM `{table}`")
                rows = cur.fetchall()
                if not rows:
                    continue
                cur.execute(f"SHOW COLUMNS FROM `{table}`")
                cols = [c[0] for c in cur.fetchall()]
                col_list = ", ".join(f"`{c}`" for c in cols)
                for row in rows:
                    vals = []
                    for v in row:
                        if v is None:
                            vals.append("NULL")
                        elif isinstance(v, (int, float)):
                            vals.append(str(v))
                        elif hasattr(v, "strftime"):
                            vals.append(f"'{v.strftime('%Y-%m-%d %H:%M:%S')}'")
                        else:
                            s = str(v).replace("\\", "\\\\").replace("'", "\\'")
                            vals.append(f"'{s}'")
                    lines.append(
                        f"INSERT INTO `{table}` ({col_list}) VALUES ({', '.join(vals)});"
                    )
        lines.append("SET FOREIGN_KEY_CHECKS=1;")
        out_path.write_text("\n".join(lines), encoding="utf-8")
    finally:
        conn.close()


def get_backup_path(filename: str) -> Optional[Path]:
    """安全获取备份文件路径（防目录穿越）。"""
    safe = Path(filename).name
    path = BACKUP_DIR / safe
    if path.exists() and path.suffix == ".sql":
        return path
    return None
