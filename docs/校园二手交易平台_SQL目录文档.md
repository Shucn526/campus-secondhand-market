![浙江工业大学之江学院校徽](../assets/logo.png)

# 校园二手交易平台 SQL 目录文档

> **学校名称**：浙江工业大学之江学院  
> **对应系统**：校园二手交易平台（课题编号 76）  
> **数据库类型**：SQLite 3 嵌入式关系数据库  
> **脚本目录**：项目根目录 `sql/`  
> **文档用途**：说明 SQL 脚本目录结构、执行顺序、数据库构造流程、表结构、索引、视图、触发器、初始数据、常用查询与备份恢复方法

---

## 1 SQL 目录结构说明

### 1.1 目录文件清单

项目所有数据库结构定义（DDL）与数据操作语句（DML）集中管理在项目根目录的 `sql/` 文件夹中，文件名前带有两位序号前缀，表示推荐的执行先后顺序：

```text
sql/
├── 01_schema.sql       # 第一步：建表、约束、索引、视图与触发器（结构定义 DDL）
├── 02_init_data.sql    # 第二步：基础字典与演示业务数据导入（数据初始化 DML）
└── 03_queries.sql      # 第三步（按需）：常用业务查询、统计分析与维护示例语句（SELECT / 维护）
```

| 文件名 | 脚本类型 | 核心内容 | 幂等性 | 执行时机 |
| :--- | :--- | :--- | :--- | :--- |
| `01_schema.sql` | DDL | 6 张表、7 个显式索引、2 个视图、2 个触发器、2 条 PRAGMA 配置 | 支持重复执行（全部 `IF NOT EXISTS`） | 每次启动后端自动执行，或手动首次建库 |
| `02_init_data.sql` | DML | 9 个用户、4 个分类、8 条商品、2 笔订单、4 条收藏、1 条初始化日志 | 支持（全部 `INSERT OR IGNORE`） | 空库初始化时由后端自动执行；手动执行亦安全 |
| `03_queries.sql` | SELECT / 维护 | 11 组常用业务查询、联表查询、统计视图查询、执行计划分析 | 只读查询无副作用 | 运维分析、课程实验演示时按需执行 |

### 1.2 SQL 脚本与应用代码的关系

传统纯前端页面只能使用浏览器 localStorage 临时存数据，而本系统将数据持久化下沉到 SQLite 文件数据库，并由 `app.py` 负责加载 `sql/` 目录脚本：

1. `app.py` 启动时计算 `SQL_DIR = ROOT / "sql"`。
2. 在 `init_db()` 函数中读取 `01_schema.sql` 全文并调用 `conn.executescript(...)` 执行，保证数据表、索引、视图与触发器全部就绪。
3. 随后执行字段迁移检查，再检查 `records` 表数据行数：若为 0 则自动执行 `02_init_data.sql` 导入演示数据。
4. 运行期间的增删改查通过 `Handler` 类中的参数化 SQL 执行，参数值来自前端 JSON 请求体。

因此，`sql/` 目录不仅是论文与说明文档的附件，更是系统每次启动都会真实运行的核心组成部分。详细目录与字段说明也可参阅根目录下的 `sql/README.md`。

---

## 2 数据库构造流程

### 2.1 自动构造流程图

![图2-1 数据库初始化与构造流程图](images/fig05-db-init-flow.png)

### 2.2 手动构造方式（sqlite3 命令行）

若电脑上安装有 `sqlite3` 命令行工具，可在项目根目录按顺序执行以下命令：

```bash
# 1. 创建数据库文件并执行结构脚本（6 表、索引、视图、触发器）
sqlite3 data.db < sql/01_schema.sql

# 2. 导入基础字典与演示数据
sqlite3 data.db < sql/02_init_data.sql

# 3. 验证数据表与记录数量
sqlite3 data.db "SELECT name FROM sqlite_master WHERE type='table';"
sqlite3 data.db "SELECT COUNT(*) AS goods_count FROM records;"
```

### 2.3 手动构造方式（Python 标准库，无需 sqlite3 CLI）

在 macOS / Linux / Windows 上，即使没有单独安装 `sqlite3` 命令行工具，也可以用 Python 一行命令完成建库：

```bash
python3 -c "import sqlite3, pathlib; c=sqlite3.connect('data.db'); c.executescript(pathlib.Path('sql/01_schema.sql').read_text(encoding='utf-8')); c.executescript(pathlib.Path('sql/02_init_data.sql').read_text(encoding='utf-8')); print('数据库构造完成')"
```

> **注意**：Windows 的 CMD 终端中路径分隔符与引号建议写为双引号，若执行含中文注释的 SQL 文件务必指定 `encoding='utf-8'`，避免使用系统默认 GBK 编码读取导致乱码或语法错误。

### 2.4 SQLite 运行参数（PRAGMA）说明

| PRAGMA 指令 | 设置值 | 作用说明 |
| :--- | :--- | :--- |
| `PRAGMA journal_mode = WAL;` | WAL（预写日志模式） | 允许多个读请求与一个写请求并发执行，减少“数据库被锁定”概率，断电恢复更安全 |
| `PRAGMA foreign_keys = ON;` | ON | SQLite 默认关闭外键约束，必须显式开启才能使 `FOREIGN KEY` 和 `ON DELETE CASCADE` 生效 |
| `PRAGMA busy_timeout = 5000;` | 5000 毫秒 | 遇到写锁时最多等待 5 秒再重试，而不是立即报错 |

---

## 3 数据库实体关系总览

平台数据库共包含 **6 张用户业务表**（系统查询统计时不包含 SQLite 自动维护的 `sqlite_sequence` 表），实体关系如下：

![图3-1 数据库 E-R 关系图](images/fig04-er-diagram.png)

### 3.1 关系模式表达式

- `users`(**id**, student_no[UQ], name, college, phone, role, created_at)
- `categories`(**id**, name[UQ], sort_order, enabled)
- `records`(**id**, code[UQ], title, person, category, status, date, value, note, condition_level, original_price, location, contact, views, created_at, updated_at)
- `orders`(**id**, order_no[UQ], record_id[FK], title, buyer_name, seller_name, amount, status, order_date, note, created_at)
- `favorites`(**id**, record_id[FK], user_name, created_at)　**外键约束**：`record_id REFERENCES records(id) ON DELETE CASCADE`，联合唯一约束 `UNIQUE(record_id, user_name)`
- `operation_logs`(**id**, action, target_code, detail, operator, created_at)

---

## 4 建表脚本与字段详解

### 4.1 用户表 users

**用途**：存储学生学号、姓名、联系电话与角色信息，支撑卖家身份管理与后续用户体系扩展。

```sql
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_no  TEXT    NOT NULL UNIQUE,
    name        TEXT    NOT NULL,
    college     TEXT    NOT NULL DEFAULT '浙江工业大学之江学院',
    phone       TEXT    DEFAULT '',
    role        TEXT    NOT NULL DEFAULT '学生',
    created_at  TEXT    DEFAULT (datetime('now','localtime'))
);
```

| 字段名 | 类型 | 约束 | 说明 | 示例值 |
| :--- | :--- | :--- | :--- | :--- |
| id | INTEGER | 主键自增 | 内部唯一标识 | 1 |
| student_no | TEXT | 非空、唯一 | 学号/工号 | `20230101` |
| name | TEXT | 非空 | 姓名 | `张明` |
| college | TEXT | 非空，默认学校名 | 所属学校 | `浙江工业大学之江学院` |
| phone | TEXT | 默认空串 | 联系电话 | `13805710001` |
| role | TEXT | 非空，默认学生 | 角色类型 | `学生` / `管理员` |
| created_at | TEXT | 默认本地时间 | 创建时间 | `2026-12-23 20:00:00` |

### 4.2 分类表 categories

**用途**：维护商品分类字典，保证分类名称统一、可排序、可启停。

```sql
CREATE TABLE IF NOT EXISTS categories (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL UNIQUE,
    sort_order  INTEGER NOT NULL DEFAULT 0,
    enabled     INTEGER NOT NULL DEFAULT 1
);
```

| 字段名 | 类型 | 约束 | 说明 | 示例值 |
| :--- | :--- | :--- | :--- | :--- |
| id | INTEGER | 主键自增 | 分类主键 | 1 |
| name | TEXT | 非空、唯一 | 分类名称 | `教材书籍` |
| sort_order | INTEGER | 非空，默认 0 | 排序权重 | 1 |
| enabled | INTEGER | 非空，默认 1 | 启用标志（布尔语义） | 1 |

### 4.3 商品信息表 records（核心表）

**用途**：平台最核心的数据表，对应前端“商品管理”和“系统工作台”展示的全部商品数据。原有基础字段为 `id, code, title, person, category, status, date, value, note`，V2.0 版本扩展了成色、原价、交易地点、联系方式、浏览量与更新时间共 6 个字段。

```sql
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
```

| 字段名 | 类型 | 约束与默认值 | 中文含义 | 业务校验规则 |
| :--- | :--- | :--- | :--- | :--- |
| id | INTEGER | PK AUTOINCREMENT | 商品 ID | 自增，不可重复 |
| code | TEXT | NOT NULL UNIQUE | 展示用编号 | 自动生成 `76-1001` 起递增 |
| title | TEXT | NOT NULL | 物品名称 | 非空，长度 ≤80 字符 |
| person | TEXT | NOT NULL | 发布同学 | 非空，长度 ≤40 字符 |
| category | TEXT | NOT NULL | 物品分类 | 枚举：教材书籍、数码产品、生活用品、运动器材 |
| status | TEXT | NOT NULL 默认 `'待审核'` | 交易状态 | 枚举：待审核、出售中、已售出、已下架 |
| date | TEXT | NOT NULL | 发布日期 | 必须匹配 YYYY-MM-DD |
| value | REAL | NOT NULL CHECK(value>=0) | 物品价格（元） | 非负浮点数，保留两位小数 |
| note | TEXT | 默认 `''` | 备注说明 | 文本描述，允许为空 |
| condition_level | TEXT | 默认 `'九成新'` | 物品成色 | 枚举：全新、九成新、八成新、七成新 |
| original_price | REAL | 默认 `0` | 原价参考（元） | 非负浮点数 |
| location | TEXT | 默认 `'校内当面交易'` | 交易地点 | 校内约定地点文本 |
| contact | TEXT | 默认 `''` | 联系方式 | 手机号/微信号文本 |
| views | INTEGER | NOT NULL 默认 `0` | 浏览量 | 查看详情接口自动 +1 |
| created_at | TEXT | 默认本地当前时间 | 记录创建时间 | 数据库自动生成 |
| updated_at | TEXT | 默认本地当前时间 | 最后更新时间 | 修改时由触发器自动刷新 |

### 4.4 交易订单表 orders

**用途**：承载交易订单的生成与状态流转，通过外键 `record_id` 与商品表绑定。

```sql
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
```

| 字段名 | 类型 | 约束与默认值 | 中文含义 | 业务说明 |
| :--- | :--- | :--- | :--- | :--- |
| id | INTEGER | PK AUTOINCREMENT | 订单 ID | 主键 |
| order_no | TEXT | NOT NULL UNIQUE | 订单编号 | 格式 `DDYYYYMMDD0001` |
| record_id | INTEGER | NOT NULL FK → records(id) | 关联商品 ID | 删除商品时级联删除此订单 |
| title | TEXT | NOT NULL | 商品名称快照 | 冗余存储保证历史订单可追溯 |
| buyer_name | TEXT | NOT NULL | 买家姓名 | 创建订单时必填 |
| seller_name | TEXT | NOT NULL | 卖家姓名 | 后端自动从商品表读取填充 |
| amount | REAL | NOT NULL CHECK(amount>=0) | 成交金额 | 默认取商品挂牌价 |
| status | TEXT | NOT NULL 默认 `'待确认'` | 订单状态 | 枚举：待确认、已完成、已取消 |
| order_date | TEXT | NOT NULL | 下单日期 | YYYY-MM-DD |
| note | TEXT | 默认 `''` | 交易备注 | 补充约定事项 |
| created_at | TEXT | 默认本地当前时间 | 创建时间戳 | 精确到秒 |

### 4.5 收藏表 favorites

**用途**：支持商品收藏关系建模与热门商品统计。

```sql
CREATE TABLE IF NOT EXISTS favorites (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    record_id   INTEGER NOT NULL,
    user_name   TEXT    NOT NULL,
    created_at  TEXT    DEFAULT (datetime('now','localtime')),
    UNIQUE (record_id, user_name),
    FOREIGN KEY (record_id) REFERENCES records(id) ON DELETE CASCADE
);
```

| 字段名 | 类型 | 约束与默认值 | 中文含义 | 说明 |
| :--- | :--- | :--- | :--- | :--- |
| id | INTEGER | PK AUTOINCREMENT | 收藏 ID | 主键 |
| record_id | INTEGER | NOT NULL FK → records(id) | 商品 ID | 外键级联删除 |
| user_name | TEXT | NOT NULL，联合唯一 | 收藏人姓名 | 同一用户不能重复收藏同一商品 |
| created_at | TEXT | 默认本地当前时间 | 收藏时间 | 自动记录 |

### 4.6 操作日志表 operation_logs

**用途**：审计追踪所有写操作，便于排查误删与展示系统运行轨迹。

```sql
CREATE TABLE IF NOT EXISTS operation_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    action      TEXT NOT NULL,
    target_code TEXT DEFAULT '',
    detail      TEXT DEFAULT '',
    operator    TEXT NOT NULL DEFAULT '系统管理员',
    created_at  TEXT DEFAULT (datetime('now','localtime'))
);
```

| 字段名 | 类型 | 约束与默认值 | 中文含义 | 示例值 |
| :--- | :--- | :--- | :--- | :--- |
| id | INTEGER | PK AUTOINCREMENT | 日志 ID | 1 |
| action | TEXT | NOT NULL | 操作动作 | `新增商品` / `更新订单` / `删除商品` |
| target_code | TEXT | 默认 `''` | 关联编号 | `76-1002` 或 `DD20261203001` |
| detail | TEXT | 默认 `''` | 详情描述 | `发布《闲置机械键盘》，价格 69.0 元` |
| operator | TEXT | NOT NULL 默认 `'系统管理员'` | 操作人 | `系统管理员` |
| created_at | TEXT | 默认本地当前时间 | 操作时间 | 自动生成 |

---

## 5 索引、视图与触发器脚本说明

### 5.1 索引脚本

索引全部在 `01_schema.sql` 末尾创建：

```sql
CREATE INDEX IF NOT EXISTS idx_records_category ON records(category);
CREATE INDEX IF NOT EXISTS idx_records_status   ON records(status);
CREATE INDEX IF NOT EXISTS idx_records_date     ON records(date);
CREATE INDEX IF NOT EXISTS idx_records_person   ON records(person);
CREATE INDEX IF NOT EXISTS idx_orders_record    ON orders(record_id);
CREATE INDEX IF NOT EXISTS idx_orders_status    ON orders(status);
CREATE INDEX IF NOT EXISTS idx_logs_created     ON operation_logs(created_at DESC);
```

查看某个表的索引列表与执行计划的方法：

```sql
PRAGMA index_list('records');
EXPLAIN QUERY PLAN SELECT * FROM records WHERE category = '教材书籍' AND status = '待审核';
```

### 5.2 视图脚本与实测结果

**视图 1：`v_category_stats`（分类维度统计视图）**

```sql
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
```

在系统初始种子数据上实际执行 `SELECT * FROM v_category_stats ORDER BY category;` 的真实查询结果如下：

| category | total_count | on_sale_count | sold_count | total_value | avg_price |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 教材书籍 | 2 | 0 | 0 | 184.0 | 92.0 |
| 数码产品 | 2 | 2 | 0 | 230.0 | 115.0 |
| 生活用品 | 2 | 0 | 2 | 276.0 | 138.0 |
| 运动器材 | 2 | 1 | 0 | 322.0 | 161.0 |

**视图 2：`v_trade_summary`（交易概览视图）**

```sql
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
```

视图不占用额外数据存储空间，把复杂的条件求和逻辑封装在数据库内部，后端 `/api/stats` 接口只需 `SELECT * FROM v_trade_summary` 一行查询即可获得全部指标。

### 5.3 触发器脚本

**触发器 1：自动更新时间戳 `trg_records_updated_at`**

```sql
CREATE TRIGGER IF NOT EXISTS trg_records_updated_at
AFTER UPDATE ON records
BEGIN
    UPDATE records SET updated_at = datetime('now', 'localtime') WHERE id = NEW.id;
END;
```

**触发器 2：订单完成自动联动商品售出 `trg_order_completed`**

```sql
CREATE TRIGGER IF NOT EXISTS trg_order_completed
AFTER UPDATE ON orders
WHEN NEW.status = '已完成' AND OLD.status <> '已完成'
BEGIN
    UPDATE records SET status = '已售出' WHERE id = NEW.record_id;
END;
```

**触发器行为验证步骤（可在 sqlite3 中实测）**：

```sql
-- 查看触发前后商品状态对比（以 id=2 的闲置机械键盘为例，初始为出售中）
SELECT id, title, status FROM records WHERE id = 2;

-- 插入一笔待确认订单
INSERT INTO orders(order_no, record_id, title, buyer_name, seller_name, amount, status, order_date)
VALUES('TEST001', 2, '闲置机械键盘', '测试买家', '李雨', 69, '待确认', '2026-12-23');

-- 确认完成订单：此时 NEW.status 从“待确认”变为“已完成”，触发器自动触发
UPDATE orders SET status = '已完成' WHERE order_no = 'TEST001';

-- 再次查询：商品 2 的状态已自动变为“已售出”
SELECT id, title, status FROM records WHERE id = 2;

-- 清理测试数据
DELETE FROM orders WHERE order_no = 'TEST001';
DELETE FROM records WHERE id = 2;  -- 仅测试环境清理时使用，日常请保留业务数据
```

---

## 6 初始数据脚本说明（02_init_data.sql）

`02_init_data.sql` 采用 `INSERT OR IGNORE` 语法，所有唯一键冲突的记录自动跳过，不会抛出异常。

| 目标表 | 初始记录数 | 具体内容 |
| :--- | ---: | :--- |
| users | 9 行 | 8 名学生（学号 20230101～20230108，与张明、李雨等示例卖家对应）+ 1 名管理员（`admin`） |
| categories | 4 行 | 教材书籍、数码产品、生活用品、运动器材（sort_order 依次为 1～4） |
| records | 8 行 | 商品编号 `76-1001`～`76-1008`，价格覆盖 46～207 元，包含不同成色、原价、交易地点与浏览量 |
| orders | 2 行 | 订单 `DD20261203001`（宿舍台灯 92 元，已完成）、`DD20261207002`（收纳整理箱 184 元，已完成），已完成成交额合计 276 元 |
| favorites | 4 行 | 机械键盘、无线鼠标、高等数学教材的收藏记录 |
| operation_logs | 1 行 | `id=1` 的“初始化数据库”日志 |

---

## 7 常用 SQL 查询手册（03_queries.sql）

`03_queries.sql` 整理了 11 类高频业务与运维查询，以下精选核心语句并说明其业务含义：

### 7.1 多条件组合检索与分页

```sql
SELECT id, code, title, person, category, status, value, condition_level, location
FROM records
WHERE title LIKE '%键盘%'
  AND category = '数码产品'
  AND status = '出售中'
ORDER BY id DESC
LIMIT 6 OFFSET 0;
```

`LIMIT 6 OFFSET 0` 表示每页 6 条，第二页只需将 OFFSET 改为 6，第三页改为 12。

### 7.2 高性价比排序

```sql
SELECT code, title, person, value, condition_level, date
FROM records
WHERE status = '出售中'
ORDER BY value ASC;
```

### 7.3 近 N 天发布趋势聚合（工作台折线图数据源）

```sql
SELECT date AS stat_date, COUNT(*) AS publish_count, ROUND(SUM(value), 2) AS publish_amount
FROM records
GROUP BY date
ORDER BY date ASC;
```

### 7.4 订单明细联表查询（LEFT JOIN）

```sql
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
```

使用 `LEFT JOIN` 而非 `INNER JOIN` 的好处是即使某条商品记录被清理（在关闭级联的情况下），订单历史快照也不会在列表中凭空消失。

### 7.5 热门商品排行（浏览量与收藏数综合）

```sql
SELECT r.id, r.code, r.title, r.views, COUNT(f.id) AS favorite_count
FROM records r
LEFT JOIN favorites f ON r.id = f.record_id
GROUP BY r.id
ORDER BY favorite_count DESC, r.views DESC
LIMIT 10;
```

### 7.6 成交额与客单价统计

```sql
SELECT COUNT(*) AS completed_orders,
       ROUND(SUM(amount), 2) AS total_turnover,
       ROUND(AVG(amount), 2) AS avg_order_amount
FROM orders
WHERE status = '已完成';
```

---

## 8 数据库备份、恢复与日常维护

### 8.1 备份方式对比

| 备份方式 | 命令 / 操作方法 | 优点 | 注意事项 |
| :--- | :--- | :--- | :--- |
| SQLite 在线备份命令 | `sqlite3 data.db ".backup 'backup/backup.db'"` | 服务运行中也能安全备份，自动处理 WAL | 需安装 sqlite3 CLI |
| Python 备份接口 | 使用 `sqlite3.Connection.backup()` 方法 | 纯标准库，跨平台 | 需在脚本中调用 |
| 冷备份文件复制 | 先执行 `./stop.sh` 停止服务，再复制 `data.db` | 最简单直观，直接得到完整单文件 | **务必先停服务**，否则 WAL 中未落盘的最新事务可能未包含 |

### 8.2 前端应用级备份与恢复

- **JSON 备份**：在“系统设置”页面点击“备份 JSON 数据”，或列表页点击“导出 CSV”，数据以文件形式下载到本地。JSON 恢复支持通过文件选择框批量导入商品记录。
- **SQL 层面恢复**：若 `data.db` 文件损坏，可停止服务后将备份的 `.db` 文件重命名为 `data.db` 覆盖回原目录，再运行 `./start.sh` 启动。

### 8.3 日常清理与维护 SQL

```sql
-- 1. 清理 90 天以前的历史操作日志，控制日志表体积
DELETE FROM operation_logs WHERE created_at < datetime('now', '-90 days', 'localtime');

-- 2. 压缩整理数据库文件、回收已删除记录占用的空闲页
VACUUM;

-- 3. 查看当前各表数据行数
SELECT 'users' AS table_name, COUNT(*) AS rows FROM users
UNION ALL SELECT 'categories', COUNT(*) FROM categories
UNION ALL SELECT 'records', COUNT(*) FROM records
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'favorites', COUNT(*) FROM favorites
UNION ALL SELECT 'operation_logs', COUNT(*) FROM operation_logs;
```

### 8.4 完全重置演示数据库

若希望恢复到最初的 8 条种子商品状态，可在确认数据已备份后执行：

```bash
./stop.sh
rm -f data.db data.db-wal data.db-shm
./start.sh
# start.sh 启动时会自动执行 01_schema.sql 与 02_init_data.sql 重建并初始化数据库
```

---

## 9 SQL 常见报错与解决方案

| 报错信息 | 触发原因 | 解决方案 |
| :--- | :--- | :--- |
| `FOREIGN KEY constraint failed` | 插入订单时 `record_id` 在 records 表中不存在，或外键引用非法值 | 先确认商品 ID 存在；确认连接已执行 `PRAGMA foreign_keys = ON` |
| `CHECK constraint failed: value >= 0` | 直接通过 SQL 插入负价格商品 | 检查价格数值，必须为非负数 |
| `UNIQUE constraint failed: records.code` | 手工插入重复的商品编号 `code` | 使用递增序号或交由后端接口自动生成编号 |
| `database is locked` | 其他客户端（如 DB Browser for SQLite）开启了未提交写事务 | 在第三方数据库工具中点击“提交/Commit”，或关闭其编辑事务 |
| `NOT NULL constraint failed: records.title` | 插入时未提供必填字段 | 补全 `title`、`person`、`category`、`date` 等必填字段 |

---

## 10 SQL 目录与项目文档的对应关系

- 数据库的完整建模思想、范式分析与架构位置详见《校园二手交易平台_毕业设计文档》第 5 章。
- 数据库在毕业设计中的设计依据、关系模式与表结构论文表述详见《校园二手交易平台_毕业论文》第 4.4 节。
- SQL 脚本涉及的业务状态流转规则详见《校园二手交易平台_项目立项文档》第 6 节及本文档配图。
