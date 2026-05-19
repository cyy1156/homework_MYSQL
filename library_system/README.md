# 图书馆管理系统（Flask）

基于 Python Flask + MySQL 的图书馆管理系统，课程设计工程骨架。

## 环境要求

| 软件 | 版本建议 |
|------|----------|
| Python | 3.9+（推荐 3.10～3.12） |
| MySQL | 8.0 |
| Git | 可选 |

## 快速开始

### 1. 创建虚拟环境并安装依赖

```powershell
cd library_system
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

若 PowerShell 禁止脚本执行，可先运行：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 2. 配置数据库

1. 启动 MySQL 服务  
2. 创建数据库：

```sql
CREATE DATABASE library_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

3. 复制环境变量文件并修改密码：

```powershell
copy .env.example .env
# 编辑 .env 中的 DB_PASSWORD 等项
```

### 3. 初始化数据库（阶段 2）

**PowerShell 不支持 `mysql < file.sql`**，请用下面任一方式：

**方式 A：一键脚本（推荐，PowerShell 执行）**

```powershell
# 先确保 .env 里 DB_PASSWORD 已填写
.\scripts\init-db.ps1
```

脚本内部用 **Python 读 SQL 文件**，避免中文路径 `数据库实验\大作业` 导致 `mysql source` 乱码失败。

**方式 B：mysql source（避免中文乱码）**

```powershell
$init = (Resolve-Path .\database\init.sql).Path.Replace('\','/')
$test = (Resolve-Path .\database\test_data.sql).Path.Replace('\','/')
mysql -u root -p --default-character-set=utf8mb4 -e "source $init"
mysql -u root -p --default-character-set=utf8mb4 -D library_db -e "source $test"
.\venv\Scripts\python scripts\seed_test_data.py
```

> 不要用 `Get-Content ... | mysql`，中文可能变成 `????` 导致重复键错误。

**方式 C：CMD 重定向**

```cmd
cmd /c "mysql -u root -p < database\init.sql"
cmd /c "mysql -u root -p library_db < database\test_data.sql"
```

### 4. 启动应用

```powershell
python app.py
```

浏览器访问：<http://127.0.0.1:5000>（自动跳转登录页）

### 5. 测试账号（密码 `123456`）

| 角色 | 账号 | 登录后首页 |
|------|------|------------|
| 读者 | 借书证号 `R2024001` | `/reader/` |
| 图书管理员 | 用户名 `librarian` | `/admin/` |
| 系统管理员 | 用户名 `admin` | `/admin/`（侧栏含系统管理项） |

### 6. 阶段 3 功能（借阅）

| 功能 | 读者端 | 管理员 |
|------|--------|--------|
| 图书查询/借阅 | `/reader/books` | — |
| 我的借阅/归还/续借 | `/reader/borrows` | — |
| 代借代还 | — | `/admin/borrow` |

### 7. 阶段 4 功能（管理端）

若数据库在阶段 4 之前已初始化，请先执行迁移（**须用虚拟环境 Python**，勿直接用系统 `python`）：

```powershell
.\scripts\migrate-phase4.ps1
```

或：

```powershell
.\venv\Scripts\Activate.ps1
python scripts/migrate_phase4.py
```

若提示 `No module named 'pymysql'`，说明未在 venv 中安装依赖，请先执行 `pip install -r requirements.txt`（或 `.\scripts\install-deps.ps1`）。

| 功能 | 路由 | 权限 |
|------|------|------|
| 图书管理 | `/admin/books` | 图书管理员+ |
| 读者管理 | `/admin/readers` | 图书管理员+ |
| 逾期催还 | `/admin/overdue` | 图书管理员+ |
| 图书分类 | `/admin/categories` | 系统管理员 |
| 借阅规则 | `/admin/rules` | 系统管理员 |
| 个人信息 | `/reader/profile` | 读者 |

### 8. 阶段 5 功能（系统管理员）

使用账号 `admin` / `123456` 登录后，侧栏「系统管理」区域可见：

| 功能 | 路由 |
|------|------|
| 统计报表（ECharts） | `/admin/statistics` |
| 权限管理 | `/admin/admins` |
| 操作日志 | `/admin/logs` |
| 数据备份 | `/admin/backup` |

命令行备份（使用 venv）：

```powershell
.\scripts\backup-db.ps1
```

### 9. 阶段 6：测试与部署

**自动化测试**（需 MySQL 已初始化）：

```powershell
.\scripts\run-tests.ps1
```

**局域网部署**：见 [docs/部署指南.md](./docs/部署指南.md)  
**测试报告**：见上级目录 [docs/04-测试报告.md](../docs/04-测试报告.md)

### 10. 验收检查（阶段 0～2）

| 检查项 | 地址 | 预期 |
|--------|------|------|
| 服务运行 | http://127.0.0.1:5000/ | 显示首页 |
| 健康检查 | http://127.0.0.1:5000/health | `{"status":"ok"}` |
| 数据库连接 | http://127.0.0.1:5000/health/db | MySQL 正常时 `connected` |
| 读者登录 | 登录页选「读者」| 进入读者首页，可见图书列表 |
| 管理员登录 | 登录页选「管理员」| 进入管理后台工作台 |

## 项目结构

```
library_system/
├── app.py              # 入口
├── config.py           # 配置
├── extensions.py       # db、login_manager
├── models/             # ORM（阶段 2）
├── services/           # 业务层
├── routes/             # 路由蓝图
├── templates/          # 页面模板
├── static/             # 静态资源
└── database/           # SQL 脚本
```

## 常见问题

### pip 报错：`no such option: -i`（PowerShell 脚本）

**原因**：PowerShell 把数组里的 `-i` 当成了 `python.exe` 的参数，没有传给 pip。

**处理**：使用最新版 `.\scripts\install-deps.ps1`（已改为 `--index-url` 写法）。

### pip 报错：`check_hostname requires server_hostname`

**原因**：系统或 VPN 配置了 **HTTP/HTTPS 代理**，旧版 pip 在走代理访问 PyPI 时 SSL 握手失败（与项目代码无关）。

**推荐解决**（在项目目录执行）：

```powershell
cd library_system
.\scripts\install-deps.ps1
```

或手动执行：

```powershell
$env:HTTP_PROXY = $null
$env:HTTPS_PROXY = $null
.\venv\Scripts\python -m pip install -r requirements.txt `
  -i https://pypi.tuna.tsinghua.edu.cn/simple `
  --trusted-host pypi.tuna.tsinghua.edu.cn
```

### 乱码 / `UnicodeDecodeError: gbk`

**原因**：`requirements.txt` 含中文注释时，pip 在中文 Windows 可能用 GBK 读取失败。

**处理**：本项目 `requirements.txt` 已改为英文注释；安装前可设 `$env:PYTHONUTF8 = "1"`。

### `Failed building wheel for greenlet` / 需要 Visual Studio

**原因**：`SQLAlchemy` 依赖 `greenlet`。pip 下载了源码包并尝试本地编译，但本机未安装 **Visual Studio C++ 生成工具**。

**处理**（已写入安装脚本）：

```powershell
.\scripts\install-deps.ps1
```

脚本会强制安装带 **预编译 wheel** 的 `greenlet==3.1.1`。请勿在开 VPN 系统代理的终端里安装；若刚关 VPN，建议**新开一个 PowerShell 窗口**再执行。

### VPN 说明

- **开 VPN**：易出现 `check_hostname requires server_hostname`（代理 + SSL）  
- **关 VPN 后**：请新开终端，或执行 `.\scripts\install-deps.ps1`（脚本会清除代理环境变量）

## 文档

设计文档见上级目录 `docs/`。

## 团队分工

见 [TEAM.md](./TEAM.md)。
