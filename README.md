# 校园二手交易平台（Campus Secondhand Market）

面向浙江工业大学之江学院校内闲置物品流转场景的全栈 Web 项目，支持商品发布与审核、分类检索、交易订单、统计分析以及数据备份。

![系统工作台](screenshots/01-dashboard.png)

## 功能概览

- **系统工作台**：商品数量、出售中/已售出数量、挂牌总金额、发布趋势、分类占比、近期订单与操作日志。
- **商品管理**：商品增删改查、成色/原价/地点/联系方式管理、关键词与状态筛选、分页、CSV 导出和浏览量统计。
- **交易订单**：为“出售中”商品创建订单；订单完成后通过 SQLite 触发器自动将商品更新为“已售出”。
- **统计分析**：分类分布、状态结构、平均挂牌价、活跃分类与成交额指标。
- **数据备份与离线演示**：支持 JSON 备份/导入；未启动后端时自动降级到浏览器 `localStorage` 演示模式。

## 技术栈

- 后端：Python 3 标准库（`http.server`、`sqlite3`），运行时零第三方依赖
- 前端：原生 HTML5、CSS3、JavaScript、Canvas 图表
- 数据库：SQLite（6 张业务表、7 个索引、2 个视图、2 个触发器）
- 工具链：Playwright（端到端测试与截图）、Black / Ruff（Python 格式化与检查）、Prettier（前端格式化）

## 快速开始

环境要求：Python 3.10+。

### 方式一：一键后台启停（推荐）

macOS / Linux：

```bash
chmod +x start.sh stop.sh run.sh
./start.sh
```

浏览器访问 <http://127.0.0.1:8276>。停止服务：

```bash
./stop.sh
```

自定义端口：`PORT=9000 ./start.sh`（停止时也需传入相同端口：`PORT=9000 ./stop.sh`）。

Windows：双击 `start.bat` 启动、`stop.bat` 停止。

### 方式二：前台调试运行

```bash
./run.sh
# 等价于：python3 app.py --host 127.0.0.1 --port 8276
```

按 `Ctrl+C` 停止。首次启动会自动执行 `sql/01_schema.sql` 和 `sql/02_init_data.sql` 创建并初始化 `data.db`。

也可以直接双击 `index.html` 进入浏览器离线演示模式，完整增删改查和订单触发器逻辑请使用后端模式体验。

## 测试与代码检查

端到端测试会自动在 `127.0.0.1:18276` 启动隔离后端，并使用临时数据库，不会修改本地 `data.db`。测试完成后会自动停止服务并清理临时文件。

```bash
# 安装测试工具
cd tools
npm ci
npx playwright install chromium   # 本机首次缺少 Chromium 时执行

# 运行端到端测试
npm test
```

如需测试已经启动的服务：

```bash
BASE_URL=http://127.0.0.1:8276 npm test
```

代码格式化与静态检查（在仓库根目录执行）：

```bash
python3 -m pip install -r requirements-dev.txt
black --check app.py tools/*.py
ruff check app.py tools/*.py
cd tools && npx prettier --check ../app.js ../config.js ../style.css ../index.html ./*.cjs
```

## 目录结构

```text
campus-secondhand-market/
├── app.py                  # HTTP 服务、API 路由与 SQLite 数据访问
├── app.js                  # 前端交互、Canvas 图表与离线降级逻辑
├── config.json             # 业务字典与初始商品配置
├── config.js               # 浏览器全局配置（供直接打开 HTML 使用）
├── index.html              # 页面入口
├── style.css               # 主题与响应式布局样式
├── start.sh / stop.sh      # macOS / Linux 后台启停脚本
├── start.bat / stop.bat    # Windows 启停脚本
├── run.sh                  # 前台调试启动脚本
├── assets/                 # 校徽、favicon 等品牌资源
├── sql/                    # 建表、初始化数据与常用查询脚本
├── screenshots/            # 桌面端与移动端运行截图
├── docs/                   # 设计文档、毕业论文、SQL 文档、答辩 PPT 与架构图
└── tools/                  # 冒烟测试、截图和文档生成脚本
```

## API 摘要

| 方法   | 路径                     | 说明                                                    |
| ------ | ------------------------ | ------------------------------------------------------- |
| GET    | `/api/status`            | 健康检查与数据库状态                                    |
| GET    | `/api/records`           | 商品列表，支持 `keyword`、`category`、`status` 查询参数 |
| POST   | `/api/records`           | 新增商品                                                |
| PUT    | `/api/records/{id}`      | 修改商品                                                |
| DELETE | `/api/records/{id}`      | 删除商品                                                |
| POST   | `/api/records/{id}/view` | 浏览量加一                                              |
| GET    | `/api/orders`            | 订单列表                                                |
| POST   | `/api/orders`            | 创建订单                                                |
| PUT    | `/api/orders/{id}`       | 更新订单状态（触发商品状态联动）                        |
| GET    | `/api/stats`             | 汇总、分类与趋势统计                                    |
| GET    | `/api/logs`              | 最近 30 条操作日志                                      |

## 文档

- [项目介绍](docs/校园二手交易平台_项目介绍.md)
- [项目立项文档](docs/校园二手交易平台_项目立项文档.md)
- [毕业设计文档](docs/校园二手交易平台_毕业设计文档.md)
- [SQL 目录文档](docs/校园二手交易平台_SQL目录文档.md)
- [毕业论文](docs/校园二手交易平台_毕业论文.md)
- [SQL 脚本说明](sql/README.md)

同名 `.docx` 和 `.pptx` 文件位于 `docs/` 下。Word 首次打开后可按 `Ctrl+A`、`F9` 更新目录域；封面个人信息留空，提交前请自行填写。

## 配置说明

`config.js` 由 `config.json` 同步生成，用于 `file://` 直接打开页面的场景；修改 `config.json` 时请同步更新 `config.js`。运行数据库可通过环境变量 `COURSE_DB` 指定路径。
