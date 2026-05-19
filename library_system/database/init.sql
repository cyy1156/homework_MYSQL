-- 图书馆管理系统 - 建库建表脚本
-- 执行: mysql -u root -p < database/init.sql
-- 或在 MySQL 客户端中 source 本文件

CREATE DATABASE IF NOT EXISTS library_db
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE library_db;

SET NAMES utf8mb4;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS log;
DROP TABLE IF EXISTS overdue_fee;
DROP TABLE IF EXISTS borrow;
DROP TABLE IF EXISTS book;
DROP TABLE IF EXISTS category;
DROP TABLE IF EXISTS reader;
DROP TABLE IF EXISTS admin;
DROP TABLE IF EXISTS borrow_rule;

SET FOREIGN_KEY_CHECKS = 1;

-- 图书分类
CREATE TABLE category (
    category_id   INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(64)  NOT NULL UNIQUE,
    description   VARCHAR(255) NULL,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 图书
CREATE TABLE book (
    book_id       INT AUTO_INCREMENT PRIMARY KEY,
    isbn          VARCHAR(32)  NOT NULL UNIQUE,
    title         VARCHAR(200) NOT NULL,
    author        VARCHAR(100) NOT NULL,
    publisher     VARCHAR(100) NULL,
    publish_date  DATE         NULL,
    location      VARCHAR(64)  NULL,
    status        VARCHAR(16)  NOT NULL DEFAULT '在馆' COMMENT '在馆/借出',
    category_id   INT          NOT NULL,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_book_category FOREIGN KEY (category_id) REFERENCES category(category_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX idx_book_title (title),
    INDEX idx_book_category (category_id),
    INDEX idx_book_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 读者
CREATE TABLE reader (
    reader_id       INT AUTO_INCREMENT PRIMARY KEY,
    card_no         VARCHAR(32)  NOT NULL UNIQUE COMMENT '借书证号',
    name            VARCHAR(64)  NOT NULL,
    password_hash   VARCHAR(255) NOT NULL,
    phone           VARCHAR(20)  NULL,
    email           VARCHAR(100) NULL,
    register_date   DATE         NOT NULL,
    status          VARCHAR(16)  NOT NULL DEFAULT '正常' COMMENT '正常/冻结',
    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_reader_card (card_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 管理员
CREATE TABLE admin (
    admin_id        INT AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(64)  NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    real_name       VARCHAR(64)  NOT NULL,
    role            VARCHAR(32)  NOT NULL COMMENT 'librarian/sysadmin',
    status          VARCHAR(16)  NOT NULL DEFAULT '正常',
    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 借阅规则（系统配置）
CREATE TABLE borrow_rule (
    rule_id         INT AUTO_INCREMENT PRIMARY KEY,
    max_books       INT            NOT NULL DEFAULT 5,
    borrow_days     INT            NOT NULL DEFAULT 30,
    fine_per_day    DECIMAL(10,2)  NOT NULL DEFAULT 0.50,
    is_active       TINYINT(1)     NOT NULL DEFAULT 1,
    updated_at      DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 借阅记录
CREATE TABLE borrow (
    borrow_id     INT AUTO_INCREMENT PRIMARY KEY,
    reader_id     INT          NOT NULL,
    book_id       INT          NOT NULL,
    borrow_date   DATETIME     NOT NULL,
    due_date      DATETIME     NOT NULL,
    return_date   DATETIME     NULL,
    renew_count   INT          NOT NULL DEFAULT 0,
    status        VARCHAR(16)  NOT NULL DEFAULT '借阅中' COMMENT '借阅中/已归还/逾期',
    notice_remark VARCHAR(255) NULL COMMENT '逾期催还备注',
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_borrow_reader FOREIGN KEY (reader_id) REFERENCES reader(reader_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_borrow_book FOREIGN KEY (book_id) REFERENCES book(book_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    INDEX idx_borrow_reader (reader_id),
    INDEX idx_borrow_book (book_id),
    INDEX idx_borrow_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 逾期费用
CREATE TABLE overdue_fee (
    fee_id        INT AUTO_INCREMENT PRIMARY KEY,
    borrow_id     INT            NOT NULL UNIQUE,
    overdue_days  INT            NOT NULL,
    amount        DECIMAL(10,2)  NOT NULL,
    paid          TINYINT(1)     NOT NULL DEFAULT 0,
    pay_time      DATETIME       NULL,
    created_at    DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_fee_borrow FOREIGN KEY (borrow_id) REFERENCES borrow(borrow_id)
        ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 操作日志
CREATE TABLE log (
    log_id          BIGINT AUTO_INCREMENT PRIMARY KEY,
    operator_id     INT          NOT NULL,
    operator_type   VARCHAR(16)  NOT NULL COMMENT 'reader/admin',
    action          VARCHAR(64)  NOT NULL,
    detail          TEXT         NULL,
    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_log_operator (operator_type, operator_id),
    INDEX idx_log_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
