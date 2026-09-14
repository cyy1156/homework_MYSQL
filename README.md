# 图书馆管理系统 — 数据库课程设计

> Python Flask + MySQL 图书馆管理系统：**需求 → 设计 → ER 建模 → 实现 → 测试** 全流程交付物齐全。

## 这是什么

数据库课程设计大作业。以图书借阅服务为核心，面向**读者 / 图书管理员 / 系统管理员**三类角色，实现图书与读者管理、借阅处理、逾期费用计算、统计报表与系统安全维护。

项目价值在于「**标准化设计文档 + 可运行实现 + 自动化测试**」三件套齐全，可直接作为课程设计/毕业设计的参考范式。

| 数据库 ER 图 | 实体关系图 |
|---|---|
| ![数据库 ER 图](ER_picture.jpg) | ![实体关系图](relationship_picture.jpg) |

## 技术栈

Python 3.9+（推荐 3.10–3.12）· Flask · MySQL 8.0 · SQLAlchemy · Flask-Login · Bootstrap 5 · pytest

## 目录结构

```
docs/                        设计文档（4 篇，Mermaid 图表可直接导出）
├── 01-需求规格说明书.md         功能需求 / 业务规则 / 非功能需求 / 验收标准
├── 02-系统设计说明书.md         架构图、用例图、时序图、权限设计、页面线框
├── 03-数据库设计说明书.md       ER 图、关系模式、范式分析
└── 04-测试报告.md              功能 / 边界 / 并发 / 权限测试用例与结果
library_system/              可运行实现
├── app.py                    Flask 应用入口
├── config.py                配置（数据库、密钥等）
├── models/ routes/ services/ 数据模型 / 路由 / 业务服务
├── templates/ static/        页面模板与静态资源
├── tests/                    自动化测试
├── scripts/                  初始化 / 备份 / 迁移 / 测试一键脚本
└── docs/                     MySQL 配置指南、部署指南
项目开发计划.md                工期拆解与任务清单
ER_picture.jpg                 ER 图
relationship_picture.jpg       关系模式图
```

## 快速开始

```powershell
cd library_system
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

copy .env.example .env        # 修改 DB_PASSWORD 等配置
.\scripts\init-db.ps1         # 初始化数据库（PowerShell 下推荐脚本方式，避免中文路径乱码）
python app.py
```

详细步骤见 [`library_system/README.md`](library_system/README.md) 与 [`library_system/docs/部署指南.md`](library_system/docs/部署指南.md)。

## 运行测试

```powershell
.\scripts\run-tests.ps1
```

## 关于图表

设计文档中的 Mermaid 代码块可粘贴到 [mermaid.live](https://mermaid.live) 导出 PNG/SVG，插入课程设计报告。

## 许可

本项目以 **MIT** 授权（见 [LICENSE](LICENSE)）。
