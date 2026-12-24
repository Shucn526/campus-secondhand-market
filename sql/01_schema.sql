-- =====================================================================
-- 浙江工业大学之江学院 · 校园二手交易平台
-- 文件：sql/01_schema.sql
-- 说明：数据库结构定义脚本（建表、约束、索引、视图、触发器）
-- 执行：sqlite3 data.db < sql/01_schema.sql  （或由 app.py 自动执行）
-- =====================================================================

PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

-- 1. 用户表：存储校内师生账号基础信息
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_no  TEXT    NOT NULL UNIQUE,
    name        TEXT    NOT NULL,
    college     TEXT    NOT NULL DEFAULT '浙江工业大学之江学院',
    phone       TEXT    DEFAULT '',
    role        TEXT    NOT NULL DEFAULT '学生',
    created_at  TEXT    DEFAULT (datetime('now','localtime'))
);

-- 2. 分类表：商品分类字典
CREATE TABLE IF NOT EXISTS categories (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL UNIQUE,
    sort_order  INTEGER NOT NULL DEFAULT 0,
    enabled     INTEGER NOT NULL DEFAULT 1
);

-- 3. 商品（记录）表：系统核心业务表，承载闲置物品发布信息
CREATE TABLE IF NOT EXISTS records (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    code            TEXT    NOT NULL UNIQUE,
    title           TEXT    NOT NULL,
    person          TEXT    NOT NULL,
    category        TEXT    NOT NULL,
    status          TEXT    NOT NULL DEFAULT '待审核',
    date            TEXT    NOT NULL,
    value           REAL    NOT NULL DEFAULT 0 CHECK (value >= 0),
    note            TEXT    DEFAULT '',
    condition_level TEXT    DEFAULT '九成新',
    original_price  REAL    DEFAULT 0,
    location        TEXT    DEFAULT '校内当面交易',
    contact         TEXT    DEFAULT '',
    views           INTEGER NOT NULL DEFAULT 0,
    created_at      TEXT    DEFAULT (datetime('now','localtime')),
    updated_at      TEXT    DEFAULT (datetime('now','localtime'))
);

-- 4. 交易订单表：记录买家下单与交易履约过程
CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    order_no    TEXT    NOT NULL UNIQUE,
    record_id   INTEGER NOT NULL,
    title       TEXT    NOT NULL,
    buyer_name  TEXT    NOT NULL,
    seller_name TEXT    NOT NULL,
    amount      REAL    NOT NULL CHECK (amount >= 0),
    status      TEXT    NOT NULL DEFAULT '待确认',
    order_date  TEXT    NOT NULL,
    note        TEXT    DEFAULT '',
    created_at  TEXT    DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (record_id) REFERENCES records(id) ON DELETE CASCADE
);

-- 5. 收藏表：用户对意向商品的收藏，(record_id, user_name) 联合唯一防重复
CREATE TABLE IF NOT EXISTS favorites (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id   INTEGER NOT NULL,
    user_name   TEXT    NOT NULL,
    created_at  TEXT    DEFAULT (datetime('now','localtime')),
    UNIQUE (record_id, user_name),
    FOREIGN KEY (record_id) REFERENCES records(id) ON DELETE CASCADE
);

-- 6. 操作日志表：审计后台新增、修改、删除、下单等关键动作
CREATE TABLE IF NOT EXISTS operation_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    action      TEXT NOT NULL,
    target_code TEXT DEFAULT '',
    detail      TEXT DEFAULT '',
    operator    TEXT NOT NULL DEFAULT '系统管理员',
    created_at  TEXT DEFAULT (datetime('now','localtime'))
);

-- 常用查询索引：加速分类、状态、日期、卖家与订单关联检索
CREATE INDEX IF NOT EXISTS idx_records_category ON records(category);
CREATE INDEX IF NOT EXISTS idx_records_status   ON records(status);
CREATE INDEX IF NOT EXISTS idx_records_date     ON records(date);
CREATE INDEX IF NOT EXISTS idx_records_person   ON records(person);
CREATE INDEX IF NOT EXISTS idx_orders_record    ON orders(record_id);
CREATE INDEX IF NOT EXISTS idx_orders_status    ON orders(status);
CREATE INDEX IF NOT EXISTS idx_logs_created     ON operation_logs(created_at DESC);

-- 视图 1：分类维度统计视图
CREATE VIEW IF NOT EXISTS v_category_stats AS
SELECT
    category,
    COUNT(*) AS total_count,
    SUM(CASE WHEN status = '出售中' THEN 1 ELSE 0 END) AS on_sale_count,
    SUM(CASE WHEN status = '已售出' THEN 1 ELSE 0 END) AS sold_count,
    ROUND(SUM(value), 2) AS total_value,
    ROUND(AVG(value), 2) AS avg_price
FROM records
GROUP BY category;

-- 视图 2：交易概览统计视图
CREATE VIEW IF NOT EXISTS v_trade_summary AS
SELECT
    COUNT(*) AS total_records,
    SUM(CASE WHEN status = '待审核' THEN 1 ELSE 0 END) AS pending_records,
    SUM(CASE WHEN status = '出售中' THEN 1 ELSE 0 END) AS on_sale_records,
    SUM(CASE WHEN status = '已售出' THEN 1 ELSE 0 END) AS sold_records,
    SUM(CASE WHEN status = '已下架' THEN 1 ELSE 0 END) AS offline_records,
    ROUND(SUM(value), 2) AS listed_amount,
    ROUND(SUM(CASE WHEN status = '已售出' THEN value ELSE 0 END), 2) AS sold_amount
FROM records;

-- 触发器 1：商品信息修改时自动刷新 updated_at 时间戳
CREATE TRIGGER IF NOT EXISTS trg_records_updated_at
AFTER UPDATE ON records
BEGIN
    UPDATE records SET updated_at = datetime('now', 'localtime') WHERE id = NEW.id;
END;

-- 触发器 2：订单状态变更为“已完成”时，联动将对应商品置为“已售出”
CREATE TRIGGER IF NOT EXISTS trg_order_completed
AFTER UPDATE ON orders
WHEN NEW.status = '已完成' AND OLD.status <> '已完成'
BEGIN
    UPDATE records SET status = '已售出' WHERE id = NEW.record_id;
END;
