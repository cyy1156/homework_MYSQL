-- Phase 4 migration (仅当数据库在阶段 4 之前已建库时需要)
-- 推荐: python scripts/migrate_phase4.py
USE library_db;

ALTER TABLE borrow
  ADD COLUMN notice_remark VARCHAR(255) NULL COMMENT '逾期催还备注' AFTER status;
