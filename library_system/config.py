"""全局配置：开发 / 测试环境数据库连接等。"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional, Type

from dotenv import load_dotenv

# 项目根目录 library_system/
BASE_DIR = Path(__file__).resolve().parent
# 加载 .env（若存在）
load_dotenv(BASE_DIR / ".env")


class Config:
    """基础配置。"""

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = os.environ.get("SQLALCHEMY_ECHO", "false").lower() == "true"

    # MySQL 连接（PyMySQL 驱动）
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
    DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
    DB_PORT = os.environ.get("DB_PORT", "3306")
    DB_NAME = os.environ.get("DB_NAME", "library_db")

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        pwd = self.DB_PASSWORD
        auth = f"{self.DB_USER}:{pwd}" if pwd else self.DB_USER
        return (
            f"mysql+pymysql://{auth}@{self.DB_HOST}:{self.DB_PORT}"
            f"/{self.DB_NAME}?charset=utf8mb4"
        )


class DevelopmentConfig(Config):
    """开发环境。"""

    DEBUG = True
    ENV = "development"


class TestingConfig(Config):
    """测试环境（可指向独立测试库）。"""

    TESTING = True
    DEBUG = True
    DB_NAME = os.environ.get("TEST_DB_NAME", "library_db_test")

    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        pwd = self.DB_PASSWORD
        auth = f"{self.DB_USER}:{pwd}" if pwd else self.DB_USER
        return (
            f"mysql+pymysql://{auth}@{self.DB_HOST}:{self.DB_PORT}"
            f"/{self.DB_NAME}?charset=utf8mb4"
        )


class ProductionConfig(Config):
    """生产环境。"""

    DEBUG = False
    ENV = "production"


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(name: Optional[str] = None) -> Type[Config]:
    """根据 FLASK_ENV 或参数获取配置类。"""
    env = name or os.environ.get("FLASK_ENV", "development")
    return config_by_name.get(env, DevelopmentConfig)
