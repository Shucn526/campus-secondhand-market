# SQL 脚本目录说明（浙江工业大学之江学院 · 校园二手交易平台）

本目录存放平台数据库的全部 SQL 脚本，供应用启动自动加载或手动建库使用。

## 执行顺序

| 序号 | 文件 | 说明 |
| --- | --- | --- |
| 1 | `01_schema.sql` | 建表 DDL：6 张业务表（users、categories、records、orders、favorites、operation_logs）、7 个索引、2 个统计视图、2 个触发器 |
| 2 | `02_init_data.sql` | 初始化 DML：导入学生/管理员账号、4 个分类、8 条商品、2 笔订单、收藏与日志示例（`INSERT OR IGNORE` 幂等） |
| 3 | `03_queries.sql` | 常用查询与统计 SQL：多条件分页、趋势聚合、订单联表、热门排行、成交额、执行计划等 |

## 手动执行

```bash
sqlite3 ../data.db < 01_schema.sql
sqlite3 ../data.db < 02_init_data.sql
```

若未安装 `sqlite3` 命令行工具，也可直接启动后端 `app.py`（或运行 `start.sh` / `start.bat`），后端会自动完成建库和初始化。

## 详细文档

完整的表字段字典、索引/视图/触发器说明、数据库构造流程图、ER 图、备份恢复与常见报错处理，请查看：

- `../docs/校园二手交易平台_SQL目录文档.md`
- `../docs/校园二手交易平台_SQL目录文档.docx`
