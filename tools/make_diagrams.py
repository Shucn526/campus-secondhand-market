#!/usr/bin/env python3
"""生成毕业设计/立项/毕业论文所需的高清架构图、数据库图与流程图（正交连线无交叉版）。"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "images"
OUT.mkdir(parents=True, exist_ok=True)
FONT_CANDIDATES = [
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/AssetsV2/com_apple_MobileAsset_Font7/3419f2a427639ad8c8e139149a287865a90fa17e.asset/AssetData/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
]
FONT_PATH = next((Path(path) for path in FONT_CANDIDATES if Path(path).is_file()), None)
FALLBACK_FAMILIES = ["PingFang SC", "Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "DejaVu Sans"]


def fp(size=11, bold=False):
    weight = "bold" if bold else "normal"
    if FONT_PATH:
        return fm.FontProperties(fname=str(FONT_PATH), size=size, weight=weight)
    return fm.FontProperties(family=FALLBACK_FAMILIES, size=size, weight=weight)


BLUE = "#0f74b8"
DARK = "#0d1f33"
MID = "#2c5f8a"
LIGHT = "#eaf4fc"
BORDER = "#9ec7e8"
GREEN = "#0e9f6e"
ORANGE = "#e08e0b"
RED = "#d64545"
GRAY = "#64748b"


def canvas(w=14, h=9, xlim=100, ylim=100):
    fig, ax = plt.subplots(figsize=(w, h), dpi=150)
    ax.set_xlim(0, xlim)
    ax.set_ylim(0, ylim)
    ax.set_aspect("auto")
    ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax


def title(ax, text, sub="", y=96, xlim=100):
    ax.text(xlim / 2, y, text, fontproperties=fp(20, True), ha="center", va="center", color=DARK)
    if sub:
        ax.text(xlim / 2, y - 3.8, sub, fontproperties=fp(11), ha="center", va="center", color=GRAY)


def box(
    ax, cx, cy, w, h, text, fc=LIGHT, ec=BLUE, tc=DARK, size=11, bold=False, lw=1.4, r=0.9, sub=None
):
    p = FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={r}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
        zorder=3,
    )
    ax.add_patch(p)
    if sub:
        ax.text(
            cx,
            cy + h * 0.19,
            text,
            fontproperties=fp(size, True),
            ha="center",
            va="center",
            color=tc,
            zorder=4,
        )
        ax.text(
            cx,
            cy - h * 0.22,
            sub,
            fontproperties=fp(size - 1.5),
            ha="center",
            va="center",
            color=tc if tc != "white" else "#dbeafe",
            zorder=4,
        )
    else:
        ax.text(
            cx,
            cy,
            text,
            fontproperties=fp(size, bold),
            ha="center",
            va="center",
            color=tc,
            zorder=4,
            linespacing=1.45,
        )
    return dict(
        cx=cx,
        cy=cy,
        w=w,
        h=h,
        t=(cx, cy + h / 2),
        b=(cx, cy - h / 2),
        l=(cx - w / 2, cy),
        r=(cx + w / 2, cy),
    )


def diamond(ax, cx, cy, w, h, text, fc="#fffbeb", ec=ORANGE, size=11):
    pts = [[cx - w / 2, cy], [cx, cy + h / 2], [cx + w / 2, cy], [cx, cy - h / 2]]
    ax.add_patch(plt.Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.6, zorder=3))
    ax.text(
        cx, cy, text, fontproperties=fp(size, True), ha="center", va="center", color=DARK, zorder=4
    )
    return dict(
        cx=cx,
        cy=cy,
        w=w,
        h=h,
        t=(cx, cy + h / 2),
        b=(cx, cy - h / 2),
        l=(cx - w / 2, cy),
        r=(cx + w / 2, cy),
    )


def arrow(ax, p1, p2, label="", color="#475569", dashed=False, size=9.5, label_pos=None):
    a = FancyArrowPatch(
        p1,
        p2,
        arrowstyle="-|>",
        mutation_scale=14,
        linewidth=1.5,
        color=color,
        linestyle="--" if dashed else "-",
        zorder=2,
    )
    ax.add_patch(a)
    if label:
        mx, my = label_pos if label_pos else ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 1.6)
        ax.text(
            mx,
            my,
            label,
            fontproperties=fp(size, True),
            ha="center",
            va="center",
            color=color,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.95),
            zorder=5,
        )


def poly_arrow(ax, pts, label="", color="#475569", dashed=False, size=9.5, label_pos=None):
    for i in range(len(pts) - 2):
        ax.plot(
            [pts[i][0], pts[i + 1][0]],
            [pts[i][1], pts[i + 1][1]],
            color=color,
            lw=1.5,
            linestyle="--" if dashed else "-",
            zorder=2,
        )
    arrow(ax, pts[-2], pts[-1], "", color=color, dashed=dashed)
    if label:
        mx, my = (
            label_pos
            if label_pos
            else ((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2 + 1.6)
        )
        ax.text(
            mx,
            my,
            label,
            fontproperties=fp(size, True),
            ha="center",
            va="center",
            color=color,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.95),
            zorder=5,
        )


def line(ax, p1, p2, color="#64748b", lw=1.3, dashed=False):
    ax.plot(
        [p1[0], p2[0]],
        [p1[1], p2[1]],
        color=color,
        lw=lw,
        linestyle="--" if dashed else "-",
        zorder=1,
    )


def save(fig, name):
    fig.savefig(OUT / name, bbox_inches="tight", pad_inches=0.25, facecolor="white")
    plt.close(fig)
    print("generated", name)


# ============================================================ 1 系统总体架构图
fig, ax = canvas(14.5, 10.2, 100, 108)
title(
    ax,
    "校园二手交易平台总体架构图",
    "浙江工业大学之江学院 · B/S 分层架构 · RESTful 接口 + SQLite 持久化",
    y=104,
)
layers = [
    (
        88,
        "用户访问层",
        "#eef6ff",
        [
            ("学生卖家", "发布闲置 / 管理商品"),
            ("学生买家", "检索筛选 / 下单购买"),
            ("系统管理员", "审核上架 / 维护数据"),
        ],
    ),
    (
        70,
        "表现层 (前端)",
        "#f0fdfa",
        [
            ("工作台 Dashboard", "HTML5 + Canvas 图表"),
            ("商品管理 / 订单", "app.js 动态渲染"),
            ("配置与样式", "config.js + style.css"),
        ],
    ),
    (
        52,
        "业务接口层",
        "#fffbeb",
        [
            ("商品 CRUD 接口", "/api/records"),
            ("交易订单接口", "/api/orders"),
            ("统计与日志接口", "/api/stats · /api/logs"),
        ],
    ),
    (
        34,
        "数据访问层",
        "#fdf4ff",
        [
            ("SQLite3 数据连接", "连接超时与忙等待"),
            ("事务与参数校验", "参数合法性 / COMMIT"),
            ("视图与触发器", "自动状态联动"),
        ],
    ),
    (
        16,
        "数据存储层",
        "#f8fafc",
        [
            ("data.db (SQLite)", "6 张业务数据表"),
            ("索引与 WAL 模式", "2 个视图 / 7 组索引"),
            ("备份与导出", "JSON / CSV 导出"),
        ],
    ),
]
for y, lname, fc, items in layers:
    box(ax, 11.5, y, 16, 12, lname, fc=DARK, ec=DARK, tc="white", size=12)
    for x, (t, s) in zip([31, 51.5, 72], items):
        box(ax, x, y, 19, 12, t, fc=fc, ec=BORDER, tc=DARK, size=11, sub=s)
for i in range(len(layers) - 1):
    y1 = layers[i][0] - 6.2
    y2 = layers[i + 1][0] + 6.2
    arrow(ax, (51.5, y1), (51.5, y2), "", color=BLUE)
box(ax, 90.5, 47, 13, 70, "", fc="#fff1f2", ec="#fda4af", lw=1.4)
items_sec = [
    "参数合法性校验",
    "SQL 参数化防注入",
    "外键约束与级联",
    "操作审计日志",
    "跨平台一键启停",
    "localStorage 兜底",
]
for i, t in enumerate(items_sec):
    yy = 76 - i * 10.5
    box(ax, 90.5, yy, 11, 6.5, t, fc="white", ec="#fda4af", tc="#9f1239", size=8.8, lw=1.0)
ax.add_patch(
    FancyBboxPatch(
        (84, 83),
        13,
        7,
        boxstyle="round,pad=0,rounding_size=0.8",
        fc="#9f1239",
        ec="#9f1239",
        zorder=4,
    )
)
ax.text(
    90.5,
    86.5,
    "安全与运维保障",
    fontproperties=fp(10.5, True),
    ha="center",
    va="center",
    color="white",
    zorder=5,
)
save(fig, "fig01-architecture.png")

# ============================================================ 2 系统功能模块图
fig, ax = canvas(15, 8.6, 100, 100)
title(ax, "校园二手交易平台功能模块结构图", "五大核心子系统 · 20 项细分功能点", y=96)
box(
    ax,
    50,
    83,
    40,
    7.5,
    "浙江工业大学之江学院 · 校园二手交易平台",
    fc=DARK,
    ec=DARK,
    tc="white",
    size=13,
)
mods = [
    (10.5, "系统工作台", ["核心指标卡片", "发布趋势折线图", "分类占比环图", "订单与日志速览"]),
    (30.5, "商品管理", ["商品发布与编辑", "审核与状态维护", "多条件查询分页", "详情浏览与导出"]),
    (50.5, "交易订单", ["出售中商品下单", "订单号自动生成", "订单确认与取消", "完成联动已售出"]),
    (70.5, "统计分析", ["分类数量柱状图", "交易状态结构图", "平均挂牌价分析", "成交额汇总分析"]),
    (90.5, "系统设置", ["后端连接检测", "JSON 备份恢复", "CSV 数据导出", "校徽与课题信息"]),
]
line(ax, (10.5, 72), (90.5, 72), color=BLUE, lw=1.8)
line(ax, (50, 79.25), (50, 72), color=BLUE, lw=1.8)
for x, name, leaves in mods:
    b = box(ax, x, 64, 16.5, 6.8, name, fc=BLUE, ec=BLUE, tc="white", size=12)
    line(ax, (x, 72), (x, b["t"][1]), color=BLUE, lw=1.8)
    prev_b = b["b"]
    for i, leaf in enumerate(leaves):
        y = 51.5 - i * 10
        lb = box(
            ax,
            x,
            y,
            16.5,
            6.4,
            leaf,
            fc=LIGHT if i % 2 == 0 else "#f8fafc",
            ec=BORDER,
            tc=DARK,
            size=10.5,
        )
        line(ax, prev_b, lb["t"], color="#94a3b8", lw=1.3)
        prev_b = lb["b"]
save(fig, "fig02-modules.png")

# ============================================================ 3 系统用例图
fig, ax = canvas(15, 9.5, 100, 100)
title(ax, "校园二手交易平台系统用例图", "三类角色协同：学生卖家、学生买家与系统管理员", y=96)
ax.add_patch(
    FancyBboxPatch(
        (22, 7),
        56,
        80,
        boxstyle="round,pad=0,rounding_size=1.2",
        facecolor="#f8fbff",
        edgecolor=BORDER,
        lw=1.5,
        ls="--",
        zorder=1,
    )
)
ax.text(50, 84, "校园二手交易平台系统边界", fontproperties=fp(11.5, True), ha="center", color=BLUE)


def actor(ax, x, y, label):
    ax.add_patch(Circle((x, y + 6), 2.1, fill=False, ec=DARK, lw=1.8, zorder=3))
    line(ax, (x, y + 3.9), (x, y - 2.8), color=DARK, lw=1.8)
    line(ax, (x - 3.2, y + 1.4), (x + 3.2, y + 1.4), color=DARK, lw=1.8)
    line(ax, (x, y - 2.8), (x - 2.8, y - 7.2), color=DARK, lw=1.8)
    line(ax, (x, y - 2.8), (x + 2.8, y - 7.2), color=DARK, lw=1.8)
    ax.text(x, y - 11.5, label, fontproperties=fp(11.5, True), ha="center", color=DARK)


actor(ax, 10, 67, "学生卖家")
actor(ax, 10, 34, "学生买家")
actor(ax, 91, 49, "系统管理员")

left_cases = [
    (78, "发布闲置商品"),
    (67, "编辑商品信息"),
    (56, "下架闲置商品"),
    (45, "分类与关键词检索"),
    (34, "查看详情并下单"),
    (23, "导出 CSV / JSON"),
]
right_cases = [
    (76, "审核商品上架"),
    (63, "管理商品状态"),
    (50, "确认 / 取消订单"),
    (37, "查看统计分析"),
    (24, "查看操作日志"),
]
for y, t in left_cases:
    ax.add_patch(Ellipse((38, y), 23, 7.6, facecolor="white", edgecolor=BLUE, lw=1.4, zorder=3))
    ax.text(38, y, t, fontproperties=fp(10.3, True), ha="center", va="center", color=DARK, zorder=4)
for y, t in right_cases:
    ax.add_patch(Ellipse((64, y), 22, 8.4, facecolor="white", edgecolor=GREEN, lw=1.4, zorder=3))
    ax.text(64, y, t, fontproperties=fp(10.3, True), ha="center", va="center", color=DARK, zorder=4)

for y in [78, 67, 56]:
    line(ax, (12, 67), (26.3, y), color=GRAY, lw=1.2)
for y in [45, 34, 23]:
    line(ax, (12, 34), (26.3, y), color=GRAY, lw=1.2)
for y in [76, 63, 50, 37, 24]:
    line(ax, (89, 49), (75.2, y), color=GRAY, lw=1.2)
save(fig, "fig03-use-cases.png")

# ============================================================ 4 数据库 ER 图
fig, ax = canvas(15.5, 11.5, 100, 116)
title(
    ax,
    "校园二手交易平台数据库 E-R 关系图",
    "6 张业务表 · 主外键约束 · 逻辑关联与物理外键结合",
    y=112,
)


def entity_table(ax, cx, cy, w, title_txt, rows, header_fc=BLUE):
    rh, hh = 3.5, 5.2
    total_h = hh + len(rows) * rh + 1.4
    top = cy + total_h / 2
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, top - total_h),
            w,
            total_h,
            boxstyle="round,pad=0,rounding_size=0.8",
            fc="white",
            ec=header_fc,
            lw=1.4,
            zorder=3,
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, top - hh),
            w,
            hh,
            boxstyle="round,pad=0,rounding_size=0.8",
            fc=header_fc,
            ec=header_fc,
            lw=1.4,
            zorder=4,
        )
    )
    ax.text(
        cx,
        top - hh / 2,
        title_txt,
        fontproperties=fp(10.8, True),
        ha="center",
        va="center",
        color="white",
        zorder=5,
    )
    for i, r in enumerate(rows):
        yy = top - hh - rh * (i + 0.5) - 0.7
        color = RED if r.startswith("PK") else (BLUE if r.startswith("FK") else DARK)
        ax.text(
            cx - w / 2 + 1.1,
            yy,
            r,
            fontproperties=fp(8.4, r.startswith("PK")),
            ha="left",
            va="center",
            color=color,
            zorder=5,
        )
    return dict(
        cx=cx,
        cy=cy,
        w=w,
        h=total_h,
        t=(cx, top),
        b=(cx, top - total_h),
        l=(cx - w / 2, cy),
        r=(cx + w / 2, cy),
    )


u = entity_table(
    ax,
    13.5,
    92,
    22,
    "users（用户表）",
    [
        "PK id INTEGER",
        "UQ student_no TEXT",
        "name TEXT 姓名",
        "college TEXT 学院",
        "phone TEXT 电话",
        "role TEXT 角色",
    ],
)
c = entity_table(
    ax,
    13.5,
    46,
    22,
    "categories（分类表）",
    ["PK id INTEGER", "UQ name TEXT 分类名", "sort_order INTEGER", "enabled INTEGER"],
)
r = entity_table(
    ax,
    50,
    68,
    27,
    "records（商品表·核心）",
    [
        "PK id INTEGER",
        "UQ code TEXT 商品编号",
        "title TEXT 物品名称",
        "person TEXT 发布同学",
        "category TEXT 分类",
        "status TEXT 交易状态",
        "value REAL 价格",
        "date TEXT 发布日期",
        "condition_level TEXT 成色",
        "original_price REAL 原价",
        "location TEXT 交易地点",
        "contact TEXT 联系方式 / views INTEGER",
    ],
)
o = entity_table(
    ax,
    86.5,
    88,
    24,
    "orders（订单表）",
    [
        "PK id INTEGER",
        "UQ order_no TEXT",
        "FK record_id INTEGER",
        "title TEXT 商品名称",
        "buyer_name TEXT 买家",
        "seller_name TEXT 卖家",
        "amount REAL 成交额",
        "status TEXT / order_date TEXT",
    ],
)
f = entity_table(
    ax,
    86.5,
    39,
    24,
    "favorites（收藏表）",
    ["PK id INTEGER", "FK record_id INTEGER", "user_name TEXT 收藏人", "UQ (record_id, user_name)"],
)
lg = entity_table(
    ax,
    50,
    15,
    27,
    "operation_logs（日志表）",
    [
        "PK id INTEGER",
        "action TEXT 操作类型",
        "target_code TEXT 编号",
        "detail TEXT / operator TEXT",
    ],
)

poly_arrow(
    ax,
    [u["r"], (r["l"][0], 88)],
    "发布 1:N（逻辑关联）",
    color=GRAY,
    dashed=True,
    size=9,
    label_pos=(31, 92),
)
poly_arrow(ax, [c["r"], (c["r"][0] + 4, 46), (c["r"][0] + 4, 54), r["l"]], "", color=MID)
ax.text(
    31,
    52,
    "分类 1:N\n(名称引用)",
    fontproperties=fp(8.8, True),
    ha="center",
    color=MID,
    bbox=dict(fc="white", ec="none"),
    zorder=5,
)
poly_arrow(
    ax, [r["r"], (r["r"][0], 88), o["l"]], "1:N 下单", color=BLUE, size=9, label_pos=(69, 93)
)
arrow(ax, (63.5, 43), (74.5, 43), "1:N 收藏", color=GREEN, size=9, label_pos=(69, 46.5))
poly_arrow(
    ax, [r["b"], lg["t"]], "增删改自动写入审计日志", color=GRAY, size=9, label_pos=(50, 33.5)
)
save(fig, "fig04-er-diagram.png")

# ============================================================ 5 数据库构造流程图
fig, ax = canvas(11.5, 11.5, 100, 106)
title(
    ax,
    "数据库初始化与构造流程图",
    "应用启动自动执行：建库 → 建表 → 兼容迁移 → 种子数据 → 索引/视图/触发器",
    y=102,
)
steps = [
    (91, "启动后端 app.py（main 入口）", DARK, "white"),
    (81, "确定数据库路径 DB（默认 data.db，支持 COURSE_DB 环境变量）", LIGHT, DARK),
    (71, "连接 SQLite 并开启 PRAGMA journal_mode=WAL、foreign_keys=ON", LIGHT, DARK),
    (61, "执行 sql/01_schema.sql（IF NOT EXISTS 幂等创建 6 表）", "#eff6ff", DARK),
    (51, "PRAGMA table_info(records) 检查旧表缺失字段并 ALTER TABLE 补齐", "#fdf4ff", DARK),
]
prev = None
for y, t, fc, tc in steps:
    b = box(
        ax,
        50,
        y,
        80,
        6.8,
        t,
        fc=fc,
        ec=BLUE if fc != DARK else DARK,
        tc=tc,
        size=10.5,
        bold=(fc == DARK),
    )
    if prev:
        arrow(ax, prev, b["t"], color=BLUE)
    prev = b["b"]

d = diamond(ax, 50, 36, 44, 10, "records 表记录数是否为 0？", size=11)
arrow(ax, prev, d["t"], color=BLUE)
b_yes = box(
    ax,
    25,
    19,
    38,
    9,
    "是：执行 sql/02_init_data.sql\n导入用户/分类/商品/订单/日志",
    fc="#ecfdf5",
    ec=GREEN,
    tc=DARK,
    size=10.5,
)
b_no = box(
    ax,
    75,
    19,
    34,
    9,
    "否：保留已有业务数据\n仅幂等补充分类字典",
    fc="#f8fafc",
    ec=GRAY,
    tc=DARK,
    size=10.5,
)
poly_arrow(
    ax, [(d["l"][0], d["l"][1]), (25, 36), b_yes["t"]], "是", color=GREEN, label_pos=(23, 31)
)
poly_arrow(ax, [(d["r"][0], d["r"][1]), (75, 36), b_no["t"]], "否", color=GRAY, label_pos=(77, 31))
b_end = box(
    ax,
    50,
    4.5,
    76,
    6.5,
    "数据库构造完成，启动 ThreadingHTTPServer 提供 HTTP 服务",
    fc=DARK,
    ec=DARK,
    tc="white",
    size=10.5,
)
poly_arrow(ax, [b_yes["b"], (25, 10), (40, 10), (40, b_end["t"][1])], "", color=GREEN)
poly_arrow(ax, [b_no["b"], (75, 10), (60, 10), (60, b_end["t"][1])], "", color=GRAY)
save(fig, "fig05-db-init-flow.png")

# ============================================================ 6 业务流程图（纵向清爽版）
fig, ax = canvas(12.5, 12.4, 100, 112)
title(
    ax,
    "校园二手交易核心业务流程图",
    "覆盖商品发布、审核上架、买家下单、履约交付与触发器联动全链路",
    y=108,
)
n1 = box(
    ax, 46, 97, 42, 6.2, "开始：卖家填写并提交闲置商品信息", fc=DARK, ec=DARK, tc="white", size=11
)
n2 = box(
    ax,
    46,
    86,
    46,
    6.6,
    "后端参数校验并写入 records 表\n初始交易状态 = “待审核”",
    fc=LIGHT,
    ec=BLUE,
    size=10.5,
)
d1 = diamond(ax, 46, 73, 40, 10, "管理员审核是否通过？", size=11)
n3 = box(
    ax,
    46,
    59,
    44,
    6.6,
    "审核通过：更新 records 状态为“出售中”\n商品可被检索与下单",
    fc=LIGHT,
    ec=BLUE,
    size=10.5,
)
n4 = box(
    ax,
    46,
    47,
    44,
    6.4,
    "买家检索选购商品并提交买家姓名",
    fc="#f0fdfa",
    ec=GREEN,
    tc=DARK,
    size=10.5,
)
n5 = box(
    ax,
    46,
    36,
    46,
    6.4,
    "后端生成订单号写入 orders（待确认）\n同步写入 operation_logs 操作日志",
    fc=LIGHT,
    ec=BLUE,
    size=10.2,
)
d2 = diamond(ax, 46, 23, 38, 9, "线下交易是否达成？", size=10.8)
n6 = box(
    ax,
    46,
    11.5,
    56,
    6.2,
    "订单改为“已完成” + 触发器自动置商品为“已售出”",
    fc=GREEN,
    ec=GREEN,
    tc="white",
    size=10.5,
)

for a, b in [
    (n1["b"], n2["t"]),
    (n2["b"], d1["t"]),
    (d1["b"], n3["t"]),
    (n3["b"], n4["t"]),
    (n4["b"], n5["t"]),
    (n5["b"], d2["t"]),
    (d2["b"], n6["t"]),
]:
    arrow(ax, a, b, color=BLUE if a != n6 else GREEN)
ax.text(
    50,
    63.8,
    "通过",
    fontproperties=fp(9.5, True),
    color=GREEN,
    bbox=dict(fc="white", ec="none"),
    zorder=5,
)
ax.text(
    50,
    27.4,
    "达成",
    fontproperties=fp(9.5, True),
    color=GREEN,
    bbox=dict(fc="white", ec="none"),
    zorder=5,
)

# 右侧驳回回路（不穿过任何框）
rej = box(ax, 86, 73, 20, 8, "驳回退回修改\n或作下架处理", fc="#fff1f2", ec=RED, tc=DARK, size=9.8)
arrow(ax, d1["r"], rej["l"], "不通过", color=RED, label_pos=(74, 76))
poly_arrow(
    ax,
    [(rej["cx"] + rej["w"] / 2, 73), (97, 73), (97, 97), (n1["r"][0], 97)],
    "重新提交",
    color=RED,
    label_pos=(97, 83),
)

# 左侧交易取消回路
cancel = box(ax, 14, 23, 22, 8.4, "订单置为\n“已取消”", fc="#fffbeb", ec=ORANGE, tc=DARK, size=10)
arrow(ax, d2["l"], cancel["r"], "未达成", color=ORANGE, label_pos=(23, 26.5))
n_end = box(ax, 46, 2, 26, 3.4, "结束", fc=DARK, ec=DARK, tc="white", size=10)
arrow(ax, n6["b"], n_end["t"], color=GREEN)
poly_arrow(ax, [cancel["b"], (14, 2), n_end["l"]], "", color=GRAY)
save(fig, "fig06-business-flow.png")

# ============================================================ 7 状态流转图
fig, ax = canvas(14, 8.8, 100, 100)
title(
    ax,
    "商品状态与订单状态转换图",
    "上半部分：商品四态流转 · 下半部分：订单三态流转与触发器联动",
    y=96,
)
s0 = box(ax, 17, 76, 18, 10, "待审核\n（初始发布）", fc="#fff7e8", ec="#f59e0b", tc=DARK, size=11)
s1 = box(ax, 46, 76, 18, 10, "出售中\n（可检索下单）", fc="#ebf5ff", ec=BLUE, tc=DARK, size=11)
s2 = box(ax, 78, 76, 18, 10, "已售出\n（交易闭环）", fc="#ecfdf5", ec=GREEN, tc=DARK, size=11)
s3 = box(ax, 46, 55, 18, 10, "已下架\n（撤下/退回）", fc="#fff1f2", ec="#f43f5e", tc=DARK, size=11)

# 双向平行直箭头，不重叠
poly_arrow(ax, [(26, 78.5), (37, 78.5)], "审核通过", color=GREEN, label_pos=(31.5, 81.2))
poly_arrow(ax, [(37, 73.5), (26, 73.5)], "退回修改", color=ORANGE, label_pos=(31.5, 70.5))
arrow(ax, s1["r"], s2["l"], "订单完成触发", color=GREEN, label_pos=(62, 79.5))
arrow(ax, s1["b"], s3["t"], "卖家下架", color=RED, label_pos=(52, 65.5))
poly_arrow(ax, [(37, 55), (29, 55), (29, 68), (22, 71.2)], "", color=GRAY, dashed=True)
ax.text(19, 60.5, "重新上架", fontproperties=fp(9, True), color=GRAY)

line(ax, (5, 45), (95, 45), color=BORDER, lw=1.5)
o1 = box(ax, 20, 25, 20, 10, "待确认\n（订单已创建）", fc="#fff7e8", ec="#f59e0b", tc=DARK, size=11)
o2 = box(ax, 50, 25, 20, 10, "已完成\n（货款两清）", fc="#ecfdf5", ec=GREEN, tc=DARK, size=11)
o3 = box(ax, 82, 25, 16, 10, "已取消\n（交易终止）", fc="#fff1f2", ec="#f43f5e", tc=DARK, size=11)
arrow(ax, o1["r"], o2["l"], "确认完成", color=GREEN, label_pos=(35, 28))
poly_arrow(
    ax, [(20, 20), (20, 12), (82, 12), (82, o3["b"][1])], "取消订单", color=RED, label_pos=(50, 12)
)
# 触发器联动线走最右侧外缘，不穿任何框
poly_arrow(ax, [(60, 25), (64, 25), (64, 71), (78, 71)], "", color=GREEN, dashed=True)
ax.text(
    66.5,
    43,
    "触发器联动更新商品状态",
    fontproperties=fp(8.8, True),
    color=GREEN,
    ha="left",
    va="center",
    rotation=90,
    bbox=dict(fc="white", ec="none"),
)
save(fig, "fig07-state-transition.png")

# ============================================================ 8 接口时序图
fig, ax = canvas(15.5, 9.8, 100, 104)
title(
    ax,
    "交易下单与订单完成接口时序图",
    "展示浏览器、前端脚本、后端 Handler、参数校验与 SQLite 数据库之间的完整调用时序",
    y=100,
)
parts = [
    (11, "浏览器用户"),
    (29, "前端 app.js"),
    (48, "Handler(app.py)"),
    (68, "参数与业务校验"),
    (88, "SQLite (data.db)"),
]
for x, name in parts:
    box(
        ax,
        x,
        87,
        15.5,
        7,
        name,
        fc=DARK if x == 48 else BLUE,
        ec=DARK if x == 48 else BLUE,
        tc="white",
        size=10,
    )
    line(ax, (x, 83.5), (x, 7), color="#94a3b8", lw=1.3, dashed=True)

msgs = [
    (11, 29, 77, "1. 填写买家姓名，点击“创建订单”", False, BLUE),
    (29, 48, 69, "2. POST /api/orders (JSON)", False, BLUE),
    (48, 68, 61, "3. 校验买家非空、商品状态为“出售中”", False, MID),
    (68, 48, 54, "4. 校验通过", True, GRAY),
    (48, 88, 46, "5. INSERT INTO orders（事务开启）", False, GREEN),
    (88, 48, 38, "6. 插入成功返回记录", True, GREEN),
    (48, 88, 30, "7. INSERT operation_logs 并 COMMIT 提交", False, GREEN),
    (48, 29, 22, "8. HTTP 201 返回 JSON 订单数据", True, BLUE),
    (29, 11, 14, "9. 刷新订单列表并弹出成功提示", False, BLUE),
]
for x1, x2, y, txt, dash, col in msgs:
    arrow(ax, (x1, y), (x2, y), "", color=col, dashed=dash)
    ax.text(
        (x1 + x2) / 2,
        y + 2.3,
        txt,
        fontproperties=fp(9.5, True),
        ha="center",
        color=DARK,
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.92),
        zorder=6,
    )
box(
    ax,
    50,
    5,
    82,
    6,
    "联动说明：PUT /api/orders/{id} 将状态改为“已完成”时，触发器在同一事务内自动 UPDATE records SET status=已售出",
    fc="#ecfdf5",
    ec=GREEN,
    tc=DARK,
    size=9.5,
)
save(fig, "fig08-api-sequence.png")

# ============================================================ 9 部署拓扑图
fig, ax = canvas(14, 9, 100, 100)
title(ax, "系统部署与运行拓扑图", "轻量级单机/宿舍局域网部署 · 零第三方依赖 · 跨平台一键启停", y=96)
box(ax, 17, 63, 27, 38, "", fc="#f8fbff", ec=BORDER)
ax.text(17, 79, "客户端访问终端", fontproperties=fp(12, True), ha="center", color=BLUE)
box(ax, 17, 68, 21, 9, "PC 浏览器", fc="white", ec=BLUE, size=10.5, sub="Chrome / Edge / Safari")
box(ax, 17, 53, 21, 9, "移动端浏览器", fc="white", ec=BLUE, size=10.5, sub="响应式自适应布局")

box(ax, 51, 60, 28, 46, "", fc="#f4f9ff", ec=BLUE, lw=1.6)
ax.text(
    51, 80, "应用服务器（本机 / 校园主机）", fontproperties=fp(12, True), ha="center", color=BLUE
)
box(
    ax,
    51,
    70,
    23,
    9,
    "ThreadingHTTPServer",
    fc=DARK,
    ec=DARK,
    tc="white",
    size=10.5,
    sub="Python 标准库多线程 HTTP 服务",
)
box(
    ax,
    51,
    56,
    23,
    9,
    "app.py 路由与业务逻辑",
    fc=LIGHT,
    ec=BLUE,
    size=10.5,
    sub="/api/records · /api/orders",
)
box(
    ax,
    51,
    42,
    23,
    9,
    "跨平台一键启停脚本",
    fc="#fffbeb",
    ec=ORANGE,
    size=10.5,
    sub="start.sh/stop.sh · start.bat/stop.bat",
)

box(ax, 86, 63, 23, 38, "", fc="#f0fdf4", ec=GREEN)
ax.text(86, 79, "数据存储与脚本", fontproperties=fp(12, True), ha="center", color=GREEN)
box(
    ax,
    86,
    69,
    19,
    9,
    "data.db (SQLite)",
    fc="white",
    ec=GREEN,
    size=10.5,
    sub="6表 / 2视图 / 2触发器",
)
box(
    ax,
    86,
    54,
    19,
    9,
    "sql/ 脚本目录",
    fc="white",
    ec=GREEN,
    size=10.5,
    sub="01_schema / 02_init / 03_query",
)

box(
    ax,
    50,
    15,
    80,
    11,
    "数据交换与备份：JSON 全量备份与导入恢复  ·  CSV 报表导出（Excel 直接打开）\n离线兜底机制：未启动后端时前端自动切换 localStorage 浏览器演示模式",
    fc="#f8fafc",
    ec=BORDER,
    size=10.5,
)
arrow(ax, (30.5, 68), (37, 68), "HTTP", color=BLUE, label_pos=(34, 71))
arrow(ax, (30.5, 55), (37, 55), "REST/JSON", color=BLUE, label_pos=(33.8, 52))
arrow(ax, (65, 62), (74.5, 62), "SQL", color=GREEN, label_pos=(69.75, 65))
arrow(ax, (51, 37), (51, 21), "备份与导出", color=GRAY, label_pos=(57, 28))
arrow(ax, (65, 42), (74.5, 46), "初始化/维护", color=ORANGE, label_pos=(70, 40))
save(fig, "fig09-deployment.png")

# ============================================================ 10 甘特图
fig, ax = plt.subplots(figsize=(13, 7), dpi=150)
fig.patch.set_facecolor("white")
tasks = [
    ("选题调研与需求收集", 1, 2, "#64748b"),
    ("可行性分析与项目立项", 2, 2, "#0f74b8"),
    ("总体架构与原型设计", 3, 2, "#0f74b8"),
    ("数据库模型与 SQL 设计", 5, 2, "#0284c7"),
    ("后端接口与业务逻辑开发", 6, 4, "#0f74b8"),
    ("前端页面与图表开发", 7, 4, "#38bdf8"),
    ("订单闭环与触发器联调", 10, 2, "#10b981"),
    ("系统测试与性能优化", 12, 2, "#f59e0b"),
    ("文档撰写与论文定稿", 11, 4, "#8b5cf6"),
    ("毕业设计答辩准备", 15, 1, "#ef4444"),
]
for i, (name, start, dur, col) in enumerate(tasks):
    y = len(tasks) - 1 - i
    ax.barh(y, dur, left=start, height=0.58, color=col, alpha=0.92, edgecolor="white")
    ax.text(
        start + dur / 2,
        y,
        f"{dur}周",
        fontproperties=fp(9.5, True),
        ha="center",
        va="center",
        color="white",
    )
ax.set_yticks(range(len(tasks)))
ax.set_yticklabels([t[0] for t in reversed(tasks)], fontproperties=fp(11))
ax.set_xticks(range(1, 17))
ax.set_xticklabels([f"第{i}周" for i in range(1, 17)], fontproperties=fp(9.5))
ax.set_xlim(1, 16.5)
ax.grid(axis="x", linestyle="--", alpha=0.35)
ax.spines[["top", "right"]].set_visible(False)
ax.set_title(
    "校园二手交易平台项目研发进度甘特图（共 16 周）",
    fontproperties=fp(18, True),
    color=DARK,
    pad=18,
)
fig.tight_layout()
save(fig, "fig10-gantt.png")

# ============================================================ 11 HTTP 接口处理流程图
fig, ax = canvas(11.5, 11.5, 100, 106)
title(ax, "HTTP 请求处理与统一响应流程图", "app.py Handler 请求分发、参数校验与事务安全机制", y=102)
ys = [90, 80, 70, 60]
txts = [
    "接收 HTTP 请求（ThreadingHTTPServer 多线程分发）",
    "解析 URL 路径与请求方法（GET / POST / PUT / DELETE）",
    "判断路径类型：静态资源文件 or /api/* 业务接口",
    "接口分发：/api/records、/api/orders、/api/stats、/api/logs",
]
prev = None
for y, t in zip(ys, txts):
    b = box(
        ax,
        50,
        y,
        78,
        6.8,
        t,
        fc=LIGHT if y != 90 else DARK,
        ec=BLUE,
        tc="white" if y == 90 else DARK,
        size=10.5,
    )
    if prev:
        arrow(ax, prev, b["t"], color=BLUE)
    prev = b["b"]

b_chk = box(
    ax,
    50,
    48,
    78,
    6.8,
    "非 GET 请求：读取 JSON（限制 ≤1MB）并执行字段合法性校验",
    fc="#fffbeb",
    ec=ORANGE,
    tc=DARK,
    size=10.5,
)
arrow(ax, prev, b_chk["t"], color=BLUE)
b_ok = box(
    ax,
    27,
    33,
    38,
    9,
    "校验通过：执行参数化 SQL\n事务提交 COMMIT + 写操作日志",
    fc="#ecfdf5",
    ec=GREEN,
    tc=DARK,
    size=10.2,
)
b_err = box(
    ax,
    73,
    33,
    34,
    9,
    "校验异常 / SQL 异常\n捕获异常返回错误信息",
    fc="#fff1f2",
    ec=RED,
    tc=DARK,
    size=10.2,
)
poly_arrow(
    ax,
    [(42, b_chk["b"][1]), (42, 42), (27, 42), b_ok["t"]],
    "合法",
    color=GREEN,
    label_pos=(33, 44),
)
poly_arrow(
    ax, [(58, b_chk["b"][1]), (58, 42), (73, 42), b_err["t"]], "非法", color=RED, label_pos=(67, 44)
)
b_out = box(
    ax,
    50,
    15,
    72,
    9,
    "统一封装 send_json(data, status) 输出 JSON\nContent-Type: application/json; charset=utf-8",
    fc=DARK,
    ec=DARK,
    tc="white",
    size=10.5,
)
poly_arrow(
    ax,
    [b_ok["b"], (27, 22), (40, 22), (40, b_out["t"][1])],
    "200 / 201",
    color=GREEN,
    label_pos=(30, 25),
)
poly_arrow(
    ax,
    [b_err["b"], (73, 22), (60, 22), (60, b_out["t"][1])],
    "400 / 404",
    color=RED,
    label_pos=(70, 25),
)
save(fig, "fig11-api-flow.png")

# ============================================================ 12 测试流程图
fig, ax = canvas(14, 8.6, 100, 100)
title(ax, "系统测试与质量保障流程图", "功能黑盒 + 接口验证 + Playwright 浏览器自动化冒烟测试", y=96)
cols = [
    (10, "制定测试计划", "明确功能范围\n设计用例与边界值"),
    (28.5, "数据库接口测试", "curl 验证 CRUD\n触发器与外键校验"),
    (47, "功能模块测试", "增删改查/分页/筛选\n订单下单与完成闭环"),
    (65.5, "自动化冒烟测试", "Playwright 无头浏览器\n真实点击与断言校验"),
    (84, "兼容与响应式测试", "桌面端 1440px\n移动端 390px 验证"),
]
prev = None
for x, t, sub in cols:
    b = box(ax, x, 69, 15.5, 17, t, fc=LIGHT, ec=BLUE, size=10.2, sub=sub)
    if prev:
        arrow(ax, prev, b["l"], color=BLUE)
    prev = b["r"]

box(
    ax,
    65.5,
    40,
    33,
    11,
    "发现缺陷：定位问题 → 修复代码 → 回归测试",
    fc="#fff1f2",
    ec=RED,
    tc=DARK,
    size=10.8,
)
box(
    ax,
    25,
    40,
    33,
    11,
    "全部用例通过：整理测试结果与运行截图",
    fc="#ecfdf5",
    ec=GREEN,
    tc=DARK,
    size=10.8,
)
poly_arrow(ax, [(65.5, 60.5), (65.5, 45.5)], "存在未通过项", color=RED, label_pos=(73, 53))
poly_arrow(ax, [(49, 40), (41.5, 40)], "", color="white")
# 回归回到测试执行：从缺陷框上侧回到自动化测试底部右缘
poly_arrow(ax, [(80, 45.5), (80, 53), (72, 53), (72, 60.5)], "", color=RED)
arrow(ax, (65.5, 34.5), (25, 34.5), "", color="white")
# 通过连线：自动化测试向下分支到通过框（绕左侧干净通道）
poly_arrow(
    ax, [(59, 60.5), (59, 50), (25, 50), (25, 45.5)], "全部通过", color=GREEN, label_pos=(40, 52.5)
)
b_final = box(
    ax,
    45,
    15,
    62,
    9,
    "形成测试报告与结论，支撑毕业设计“系统测试”章节",
    fc=DARK,
    ec=DARK,
    tc="white",
    size=11.5,
)
arrow(ax, (25, 34.5), (25, 15), color=GREEN)
arrow(ax, (25, 15), (14, 15), "", color="white")
line(ax, (25, 15), (38, 15), color=GREEN)
poly_arrow(ax, [(65.5, 34.5), (65.5, 15), (58, 15)], "", color="white")
# 修复回归后的汇聚线：缺陷修复完成也进入最终回归结论
poly_arrow(ax, [(65.5, 34.5), (65.5, 26), (52, 26), (52, 19.5)], "", color=GRAY)
save(fig, "fig12-test-flow.png")
print("ALL 12 diagrams regenerated")
