# MySQL 配置指南（图书馆管理系统）

> 适用于本项目 `library_system`，阶段 0～2 使用。

---

## 一、安装并启动 MySQL

### 方式 A：已安装 MySQL 8.0

1. 按 `Win + R`，输入 `services.msc`，回车  
2. 找到 **MySQL80**（或类似名称）  
3. 右键 → **启动**，并可将「启动类型」设为 **自动**

### 方式 B：尚未安装

- 下载 [MySQL Community Server 8.0](https://dev.mysql.com/downloads/mysql/)  
- 安装时记住 **root 密码**（后面要写到 `.env`）  
- 端口保持默认 **3306**

### 验证 MySQL 是否在运行

PowerShell：

```powershell
mysql --version
mysql -u root -p
```

能进入 `mysql>` 提示符即表示服务正常。

---

## 二、创建项目数据库

登录 MySQL 后执行（或在 MySQL Workbench、Navicat 中执行）：

```sql
CREATE DATABASE IF NOT EXISTS library_db
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- 查看是否创建成功
SHOW DATABASES LIKE 'library_db';
```

> 阶段 2 会执行 `database/init.sql` 建表；当前阶段只需 **先建好空库** 即可测试连接。

---

## 三、配置项目 `.env` 文件

在 `library_system` 目录下：

```powershell
cd "d:\360MoveData\Users\ckgxnn\Desktop\数据库实验\大作业\library_system"
copy .env.example .env
```

用记事本或 VS Code 打开 **`.env`**，按你的 MySQL 实际情况修改：

```ini
FLASK_ENV=development
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
SECRET_KEY=随便写一串长字符

DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=你的MySQL的root密码
DB_NAME=library_db

SQLALCHEMY_ECHO=false
```

| 配置项 | 说明 | 常见值 |
|--------|------|--------|
| DB_HOST | 数据库地址 | 本机填 `127.0.0.1` |
| DB_PORT | 端口 | `3306` |
| DB_USER | 用户名 | `root` 或老师给的账号 |
| DB_PASSWORD | 密码 | 安装 MySQL 时设置的密码 |
| DB_NAME | 库名 | `library_db`（与上面 CREATE 一致） |

**注意**：

- 密码里若有 `#`、`@` 等特殊字符，一般可直接写，不要加引号  
- 修改 `.env` 后需 **重启** `python app.py` 才会生效  
- `.env` 不要提交到 Git（已在 `.gitignore` 中）

---

## 四、测试连接是否成功

1. 启动 Flask：

```powershell
.\venv\Scripts\Activate.ps1
python app.py
```

2. 浏览器打开：

- <http://127.0.0.1:5000/health/db>

**成功示例**：

```json
{"status":"ok","database":"connected"}
```

**失败示例**（503）：

```json
{
  "status":"error",
  "database":"disconnected",
  "detail":"具体错误信息..."
}
```

根据 `detail` 对照下方「常见错误」排查。

---

## 五、连接字符串说明（了解即可）

项目通过 `config.py` 自动拼出 SQLAlchemy 连接地址，等价于：

```text
mysql+pymysql://root:你的密码@127.0.0.1:3306/library_db?charset=utf8mb4
```

驱动为 **PyMySQL**（已在 `requirements.txt` 中安装）。

---

## 六、常见错误与处理

| 现象 / detail 关键词 | 原因 | 处理 |
|----------------------|------|------|
| `Access denied for user 'root'` | 密码错误 | 检查 `.env` 中 `DB_PASSWORD` |
| `Can't connect to MySQL server` | 服务未启动 | 启动 MySQL 服务 |
| `Unknown database 'library_db'` | 库未创建 | 执行第二节的 `CREATE DATABASE` |
| `1045` / 拒绝访问 | 用户无权限 | 用 root 或授权用户 |
| 修改 `.env` 仍连不上 | 未重启 Flask | `Ctrl+C` 后重新 `python app.py` |

### 为项目单独建用户（可选，更安全）

```sql
CREATE USER 'library'@'localhost' IDENTIFIED BY 'Library@123';
GRANT ALL PRIVILEGES ON library_db.* TO 'library'@'localhost';
FLUSH PRIVILEGES;
```

`.env` 改为：

```ini
DB_USER=library
DB_PASSWORD=Library@123
```

---

## 七、使用图形化工具（可选）

| 工具 | 用途 |
|------|------|
| MySQL Workbench | 官方，执行 SQL、看表 |
| Navicat | 常用可视化工具 |
| phpMyAdmin | 若装了 XAMPP/WAMP |

连接参数与 `.env` 一致：主机 `127.0.0.1`，端口 `3306`，用户/密码同 `.env`。

---

## 八、阶段 2：建表与导入测试数据

### PowerShell 注意

PowerShell **不支持** `mysql < file.sql`（会报 `"<" 运算符是为将来使用而保留的`）。

**推荐：一键脚本（PowerShell）**

```powershell
cd library_system
# 先配置 .env 中的 DB_PASSWORD
.\scripts\init-db.ps1
```

内部调用 `python scripts/init_db.py`，**不依赖 mysql 命令行**，避免：

- 项目路径含中文（`数据库实验\大作业`）时 `mysql source` 路径乱码；
- PowerShell 管道导致中文数据变成 `????`。

也可直接：

```powershell
.\venv\Scripts\python.exe scripts\init_db.py
```

**或在 MySQL Workbench** 中依次执行 `database/init.sql`、`database/test_data.sql`，再运行 `python scripts\seed_test_data.py`。

---

**当前阶段**：完成本文第三～四节即可通过阶段 0「能连接 MySQL」验收。
