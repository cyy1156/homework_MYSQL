"""命令行备份入口（供 backup-db.ps1 调用）。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from services.backup_service import create_backup  # noqa: E402


def main() -> None:
    path, method = create_backup()
    print(f"Backup OK: {path.name} ({method})")


if __name__ == "__main__":
    main()
