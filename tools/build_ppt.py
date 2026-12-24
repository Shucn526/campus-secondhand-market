#!/usr/bin/env python3
"""生成浙江工业大学之江学院校徽版《毕业答辩》PPT。"""

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "docs" / "images"
SCREENSHOTS = ROOT / "screenshots"
LOGO = ROOT / "assets" / "logo.png"
OUT = ROOT / "docs" / "校园二手交易平台_毕业答辩.pptx"

NAVY = RGBColor(13, 31, 51)
BLUE = RGBColor(15, 116, 184)
LIGHT = RGBColor(234, 244, 252)
GRAY = RGBColor(100, 116, 139)
WHITE = RGBColor(255, 255, 255)
DARK = RGBColor(30, 41, 59)
FONT = "微软雅黑"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def rect(slide, x, y, w, h, fill, line=None):
    from pptx.enum.shapes import MSO_SHAPE

    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line:
        sh.line.color.rgb = line
    else:
        sh.line.fill.background()
    return sh


def textbox(slide, x, y, w, h, text, size=20, color=DARK, bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = ln
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_picture_fit(slide, path, x, y, max_w, max_h):
    with Image.open(path) as im:
        ratio = im.size[1] / im.size[0]
    w, h = max_w, max_w * ratio
    if h > max_h:
        h = max_h
        w = h / ratio
    px = x + (max_w - w) / 2
    py = y + (max_h - h) / 2
    return slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(w), Inches(h))


def chrome(title, subtitle=""):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, 13.333, 0.12, BLUE)
    textbox(s, 0.6, 0.32, 10.5, 0.6, title, size=28, color=NAVY, bold=True)
    if subtitle:
        textbox(s, 0.6, 0.95, 10.5, 0.4, subtitle, size=13, color=BLUE)
    s.shapes.add_picture(str(LOGO), Inches(12.15), Inches(0.28), Inches(0.72), Inches(0.72))
    rect(s, 0, 7.12, 13.333, 0.38, NAVY)
    textbox(
        s,
        0.5,
        7.14,
        12,
        0.3,
        "浙江工业大学之江学院  ·  校园二手交易平台（课题 76）",
        size=10,
        color=WHITE,
    )
    return s


def bullets(slide, items, x=0.8, y=1.5, w=11.5, size=19):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(5.2))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        r = p.add_run()
        r.text = "▎ " + it
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.color.rgb = DARK
        if "：" in it:
            pass
    return tb


# 1 封面
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 13.333, 7.5, NAVY)
rect(s, 0, 5.6, 13.333, 0.06, BLUE)
s.shapes.add_picture(str(LOGO), Inches(5.87), Inches(0.7), Inches(1.6), Inches(1.6))
textbox(
    s,
    1,
    2.5,
    11.33,
    0.5,
    "浙江工业大学之江学院",
    size=26,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
)
textbox(
    s,
    0.8,
    3.2,
    11.73,
    1.0,
    "校园二手交易平台的设计与实现",
    size=40,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
)
textbox(
    s,
    1,
    4.35,
    11.33,
    0.5,
    "本科毕业设计（论文）答辩",
    size=22,
    color=RGBColor(125, 211, 252),
    align=PP_ALIGN.CENTER,
)
textbox(
    s,
    1,
    5.9,
    11.33,
    1.0,
    "答辩人：____________　　学号：____________\n专业班级：____________　　指导教师：____________",
    size=16,
    color=WHITE,
    align=PP_ALIGN.CENTER,
)

# 2 目录
s = chrome("答辩汇报框架", "CONTENTS")
items = [
    ("01", "研究背景与项目立项"),
    ("02", "系统架构与功能设计"),
    ("03", "数据库结构与触发器闭环"),
    ("04", "系统实现与运行展示"),
    ("05", "系统测试与总结展望"),
]
for i, (num, t) in enumerate(items):
    y = 1.55 + i * 1.05
    rect(s, 1.2, y, 10.9, 0.86, LIGHT)
    textbox(s, 1.4, y + 0.12, 1, 0.6, num, size=24, color=BLUE, bold=True)
    textbox(s, 2.5, y + 0.14, 8, 0.6, t, size=21, color=NAVY, bold=True)

# 3 背景与痛点
s = chrome("研究背景与痛点", "选题背景与建设必要性")
bullets(
    s,
    [
        "校园场景真实：毕业季与开学季大量教材、数码、生活用品与运动器材闲置，流转需求旺盛",
        "传统群聊信息碎片化：消息刷屏快、历史记录难检索，缺少分类、成色、价格等结构化字段",
        "状态滞后难追踪：商品售出后信息仍在群内传播，买卖双方沟通成本高",
        "缺乏交易凭据：无订单记录与操作日志，不利于交易核对与管理员统计分析",
        "建设意义：促进闲置资源循环利用，助力浙江工业大学之江学院绿色校园建设",
    ],
    size=19,
)

# 4 目标与指标
s = chrome("项目目标与建设指标", "可量化、可验收的建设目标")
metrics = [
    ("6 张", "核心业务表"),
    ("7 组", "查询索引"),
    ("2 + 2", "视图与触发器"),
    ("11 个", "REST 接口"),
    ("5 大", "前端功能子系统"),
    ("4 套", "跨平台启停脚本"),
]
for i, (v, k) in enumerate(metrics):
    x = 0.7 + (i % 3) * 4.15
    y = 1.7 + (i // 3) * 2.4
    rect(s, x, y, 3.7, 1.9, LIGHT)
    textbox(s, x, y + 0.25, 3.7, 0.8, v, size=36, color=BLUE, bold=True, align=PP_ALIGN.CENTER)
    textbox(s, x, y + 1.15, 3.7, 0.5, k, size=17, color=NAVY, align=PP_ALIGN.CENTER)

# 5 总体架构
s = chrome("系统总体架构设计", "五层分层架构 · Python 标准库后端 · SQLite 持久化")
add_picture_fit(s, IMG / "fig01-architecture.png", 1.1, 1.35, 11.1, 5.65)

# 6 功能模块
s = chrome("系统功能模块设计", "五大子系统 · 20 项细分功能")
add_picture_fit(s, IMG / "fig02-modules.png", 0.9, 1.4, 11.5, 5.6)

# 7 数据库 ER 图
s = chrome("数据库概念结构设计（E-R 图）", "主外键关联 + 逻辑关联结合，遵循第三范式")
add_picture_fit(s, IMG / "fig04-er-diagram.png", 1.3, 1.35, 10.8, 5.65)

# 8 数据表与触发器
s = chrome("数据库表与触发器闭环设计", "通过触发器保证订单完成与商品售出状态原子一致")
rows = [
    ("records 商品表（核心）", "16 个字段：成色、原价、地点、价格非负约束等"),
    ("orders 订单表", "record_id 外键级联删除、订单编号唯一、成交金额非负"),
    ("users / categories", "学号唯一、角色字段；分类字典唯一与排序启停"),
    ("favorites / logs", "收藏联合唯一约束；关键操作全量审计日志"),
    ("trg_order_completed", "订单变为已完成 → 自动 UPDATE 商品为已售出"),
]
tbl = s.shapes.add_table(
    len(rows) + 1, 2, Inches(0.9), Inches(1.65), Inches(11.5), Inches(4.6)
).table
tbl.columns[0].width = Inches(4.2)
tbl.columns[1].width = Inches(7.3)
for j, h in enumerate(["数据库对象", "结构设计与业务作用"]):
    c = tbl.cell(0, j)
    c.fill.solid()
    c.fill.fore_color.rgb = BLUE
    c.text = h
    for p in c.text_frame.paragraphs:
        for r in p.runs:
            r.font.name = FONT
            r.font.size = Pt(16)
            r.font.bold = True
            r.font.color.rgb = WHITE
for i, (a, b) in enumerate(rows, 1):
    for j, txt in enumerate([a, b]):
        c = tbl.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = LIGHT if i % 2 else WHITE
        c.text = txt
        for p in c.text_frame.paragraphs:
            for r in p.runs:
                r.font.name = FONT
                r.font.size = Pt(15)
                r.font.color.rgb = DARK

# 9 业务流程
s = chrome("核心业务闭环流程", "发布 → 审核 → 下单 → 线下履约 → 触发器联动")
add_picture_fit(s, IMG / "fig06-business-flow.png", 2.5, 1.3, 8.3, 5.75)

# 10 工作台截图
s = chrome("系统实现（一）：系统工作台", "校徽品牌视觉 + 指标卡 + 发布趋势 + 分类环图")
add_picture_fit(s, SCREENSHOTS / "01-dashboard.png", 1.6, 1.35, 10.1, 5.65)

# 11 商品管理截图
s = chrome("系统实现（二）：商品管理与发布表单", "增删改查 · 多条件筛选 · 分页 · 成色与原价字段")
add_picture_fit(s, SCREENSHOTS / "02-product-management.png", 0.5, 1.5, 6.1, 4.6)
add_picture_fit(s, SCREENSHOTS / "03-product-form.png", 6.8, 1.5, 6.0, 4.6)
textbox(
    s,
    0.6,
    6.3,
    12,
    0.5,
    "支持关键词、分类、状态组合筛选及 CSV 导出（Excel 直接打开）",
    size=16,
    color=BLUE,
    bold=True,
    align=PP_ALIGN.CENTER,
)

# 12 订单截图
s = chrome("系统实现（三）：交易订单闭环", "下单校验商品状态，确认完成后数据库自动联动")
add_picture_fit(s, SCREENSHOTS / "06-order-management.png", 0.5, 1.5, 6.1, 4.6)
add_picture_fit(s, SCREENSHOTS / "07-order-form.png", 6.8, 1.5, 6.0, 4.6)
textbox(
    s,
    0.6,
    6.3,
    12,
    0.5,
    "订单号自动生成 · 操作日志实时记录 · 前端同步刷新商品与订单状态",
    size=16,
    color=BLUE,
    bold=True,
    align=PP_ALIGN.CENTER,
)

# 13 统计分析
s = chrome("系统实现（四）：统计分析", "原生 Canvas 绘制图表，离线环境也可正常显示")
add_picture_fit(s, SCREENSHOTS / "08-analytics.png", 1.6, 1.35, 10.1, 5.65)

# 14 测试与性能
s = chrome("系统测试与性能验证", "Playwright 自动化冒烟测试 100% 通过")
bullets(
    s,
    [
        "功能测试：14 组核心用例（新增/编辑/筛选/分页/详情/删除/导出/下单闭环/启停）全部通过",
        "触发器验证：订单状态改为“已完成”后，商品自动更新为“已售出”；重复更新不重复触发",
        "约束验证：负价格、非法分类与状态、空标题均被后端拦截并返回 HTTP 400 中文错误提示",
        "自动化冒烟：node tools/smoke.cjs 输出 PASS（RESULT 1 / 1），页面无 JS 异常",
        "性能实测：核心接口平均响应 0.64～1.31 ms；20 线程并发 200 请求吞吐约 561.7 req/s",
    ],
    size=18,
)

# 15 交付物与运维
s = chrome("工程交付物与跨平台运维脚本", "一键启动、停止与健康检查")
bullets(
    s,
    [
        "macOS / Linux：./start.sh 启动，./stop.sh 停止（PID 文件管理 + nohup 后台日志）",
        "Windows：start.bat 启动，stop.bat 停止（PowerShell 健康检查与进程清理）",
        "零第三方运行依赖：后端纯 Python 标准库，数据库使用内置 SQLite",
        "完整文档体系：立项文档、毕业设计文档、SQL 目录文档、毕业论文（均含 MD 与 Word 版）",
        "SQL 目录规范：sql/01_schema.sql、02_init_data.sql、03_queries.sql 分离管理",
    ],
    size=18,
)

# 16 致谢
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 13.333, 7.5, NAVY)
s.shapes.add_picture(str(LOGO), Inches(5.92), Inches(1.0), Inches(1.5), Inches(1.5))
textbox(
    s,
    1,
    3.0,
    11.33,
    1.0,
    "恳请各位老师批评指正",
    size=44,
    color=WHITE,
    bold=True,
    align=PP_ALIGN.CENTER,
)
textbox(
    s,
    1,
    4.3,
    11.33,
    0.6,
    "浙江工业大学之江学院 · 校园二手交易平台的设计与实现",
    size=20,
    color=RGBColor(125, 211, 252),
    align=PP_ALIGN.CENTER,
)

prs.save(OUT)
print("SAVED", OUT.name, len(prs.slides), "slides", OUT.stat().st_size // 1024, "KB")
