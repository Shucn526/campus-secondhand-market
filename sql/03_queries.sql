-- =====================================================================
-- 浙江工业大学之江学院 · 校园二手交易平台
-- 文件：sql/03_queries.sql
-- 说明：常用业务查询、统计分析、维护与备份 SQL 示例
-- 用法：sqlite3 data.db 后逐条复制执行，或 sqlite3 data.db < sql/03_queries.sql
-- =====================================================================

-- 1. 多条件组合检索：关键词模糊匹配 + 分类筛选 + 状态筛选 + 分页
SELECT id, code, title, person, category, status, value, condition_level, location
FROM records
WHERE title LIKE '%键盘%'
  AND category = '数码产品'
  AND status = '出售中'
ORDER BY id DESC
LIMIT 6 OFFSET 0;

-- 2. 查询“出售中”商品并按价格升序排列（高性价比排序）
SELECT code, title, person, value, condition_level, date
FROM records
WHERE status = '出售中'
ORDER BY value ASC;

-- 3. 各分类挂牌量与平均价格统计（使用预建视图，查询更简洁）
SELECT * FROM v_category_stats ORDER BY total_count DESC;

-- 4. 交易核心指标概览（使用预建视图）
SELECT * FROM v_trade_summary;

-- 5. 近 30 天每日新增商品趋势（工作台折线图数据源）
SELECT date AS stat_date, COUNT(*) AS publish_count, ROUND(SUM(value), 2) AS publish_amount
FROM records
GROUP BY date
ORDER BY date ASC;

-- 6. 交易订单明细联表查询（订单表 LEFT JOIN 商品表）
SELECT o.order_no,
       o.title AS goods_title,
       r.category,
       o.buyer_name,
       o.seller_name,
       o.amount,
       o.status,
       o.order_date
FROM orders o
LEFT JOIN records r ON o.record_id = r.id
ORDER BY o.id DESC;

-- 7. 热门商品排行：按收藏数与浏览量综合排序
SELECT r.id,
       r.code,
       r.title,
       r.views,
       COUNT(f.id) AS favorite_count
FROM records r
LEFT JOIN favorites f ON r.id = f.record_id
GROUP BY r.id
ORDER BY favorite_count DESC, r.views DESC
LIMIT 10;

-- 8. 成交金额统计：已完成订单总额与平均客单价
SELECT COUNT(*) AS completed_orders,
       ROUND(SUM(amount), 2) AS total_turnover,
       ROUND(AVG(amount), 2) AS avg_order_amount
FROM orders
WHERE status = '已完成';

-- 9. 最近后台操作审计日志
SELECT action, target_code, detail, operator, created_at
FROM operation_logs
ORDER BY id DESC
LIMIT 20;

-- 10. 数据库维护：执行计划查看索引命中情况
EXPLAIN QUERY PLAN
SELECT * FROM records WHERE category = '教材书籍' AND status = '待审核';

-- 11. 数据备份（SQLite 在线备份为独立备份文件，可在 sqlite3 命令行执行）
-- .backup backup/data-backup.db
