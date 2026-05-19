-- 图书馆管理系统 - 测试数据（分类、图书、借阅规则）
-- 请先执行 init.sql，再执行本文件
-- 用户账号（读者/管理员）请执行: python scripts/seed_test_data.py

USE library_db;

SET NAMES utf8mb4;

-- 借阅规则（可重复执行）
INSERT INTO borrow_rule (max_books, borrow_days, fine_per_day, is_active)
SELECT 5, 30, 0.50, 1 FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM borrow_rule LIMIT 1);

-- 图书分类（可重复执行）
INSERT IGNORE INTO category (name, description) VALUES
('计算机', '计算机科学、编程、数据库'),
('文学', '中外文学作品'),
('经济管理', '经济学、管理学教材'),
('自然科学', '数学、物理、化学');

-- 图书（按 ISBN 去重，可重复执行）
INSERT IGNORE INTO book (isbn, title, author, publisher, publish_date, location, status, category_id) VALUES
('9787111544937', '数据库系统概论', '王珊', '高等教育出版社', '2014-09-01', 'A-01-01', '在馆', 1),
('9787115428028', 'Python编程：从入门到实践', 'Eric Matthes', '人民邮电出版社', '2016-07-01', 'A-01-02', '在馆', 1),
('9787302559943', 'Flask Web开发', 'Miguel Grinberg', '清华大学出版社', '2018-08-01', 'A-01-03', '在馆', 1),
('9787020002207', '红楼梦', '曹雪芹', '人民文学出版社', '1996-12-01', 'B-02-01', '在馆', 2),
('9787020008735', '三国演义', '罗贯中', '人民文学出版社', '1996-12-01', 'B-02-02', '在馆', 2),
('9787111213826', '经济学原理', '曼昆', '机械工业出版社', '2003-01-01', 'C-03-01', '在馆', 3);
