#!/usr/bin/env python3
"""将 docs 目录下的 Markdown 文档转换为排版规范的 Word (.docx) 文档。"""

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
LOGO = ROOT / "assets" / "logo.png"

DOCS_SPEC = [
    {
        "md": "校园二手交易平台_项目立项文档.md",
        "docx": "校园二手交易平台_项目立项文档.docx",
        "doc_type": "项目立项申报书",
        "cover_title": "校园二手交易平台",
        "cover_sub": "设计与实现 · 可行性研究与建设计划",
        "shift": -1,
        "page_break_h1": True,
        "meta": [
            ("课题编号", "76"),
            ("依托学校", "浙江工业大学之江学院"),
            ("项目类别", "校园服务 / Web 全栈应用"),
            ("建设周期", "16 周"),
            ("项目负责人", "________________"),
            ("学号班级", "________________"),
            ("指导教师", "________________"),
            ("编制日期", "2026 年 12 月"),
        ],
    },
    {
        "md": "校园二手交易平台_毕业设计文档.md",
        "docx": "校园二手交易平台_毕业设计文档.docx",
        "doc_type": "毕业设计文档",
        "cover_title": "校园二手交易平台",
        "cover_sub": "系统总体设计与详细设计说明书",
        "shift": -1,
        "page_break_h1": True,
        "meta": [
            ("学校名称", "浙江工业大学之江学院"),
            ("课题编号", "76"),
            ("学院（系）", "________________"),
            ("专业班级", "________________"),
            ("学生姓名", "________________"),
            ("学　　号", "________________"),
            ("指导教师", "________________"),
            ("完成日期", "2026 年 12 月"),
        ],
    },
    {
        "md": "校园二手交易平台_SQL目录文档.md",
        "docx": "校园二手交易平台_SQL目录文档.docx",
        "doc_type": "SQL 目录文档",
        "cover_title": "校园二手交易平台",
        "cover_sub": "数据库脚本目录与数据结构手册",
        "shift": -1,
        "page_break_h1": True,
        "meta": [
            ("学校名称", "浙江工业大学之江学院"),
            ("数据库类型", "SQLite 3 嵌入式数据库"),
            ("脚本目录", "sql/01_schema.sql 等 3 个脚本"),
            ("数据表规模", "6 张业务表 · 7 个索引"),
            ("视图与触发器", "2 个统计视图 · 2 个业务触发器"),
            ("编写人", "________________"),
            ("文档版本", "V2.0（校徽品牌与订单闭环版）"),
            ("编制日期", "2026 年 12 月"),
        ],
    },
    {
        "md": "校园二手交易平台_毕业论文.md",
        "docx": "校园二手交易平台_毕业论文.docx",
        "doc_type": "本科毕业设计（论文）",
        "cover_title": "校园二手交易平台的设计与实现",
        "cover_sub": "Design and Implementation of Campus Secondhand Trading Platform",
        "shift": 0,
        "page_break_h1": True,
        "toc_field": True,
        "meta": [
            ("学校名称", "浙江工业大学之江学院"),
            ("学院（系）", "________________"),
            ("专业班级", "________________"),
            ("学生姓名", "________________"),
            ("学　　号", "________________"),
            ("指导教师", "________________"),
            ("完成日期", "2026 年 12 月"),
        ],
    },
]


def set_run_font(run, east_asia="宋体", latin="Times New Roman", size=12, bold=None, color=None):
    run.font.name = latin
    run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def add_field(
    paragraph, instr, placeholder="（在 Word 中右键此处，选择“更新域”即可自动生成带页码目录）"
):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = instr
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr_text)
    run._r.append(fld_sep)
    run2 = paragraph.add_run(placeholder)
    set_run_font(run2, size=10.5, color=(120, 130, 145))
    run3 = paragraph.add_run()
    run3._r.append(fld_end)


def set_cell_shading(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def add_page_number_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("第 ")
    set_run_font(r1, size=9, color=(100, 116, 139))
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_run_font(run, size=9, color=(100, 116, 139))
    r2 = p.add_run(" 页")
    set_run_font(r2, size=9, color=(100, 116, 139))


def setup_document(spec):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2.4)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)

    # 页眉（封面页不显示页眉可通过不同首页页眉实现，保持简洁直接开启）
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = hp.add_run("浙江工业大学之江学院 · 校园二手交易平台")
    set_run_font(hr, east_asia="宋体", size=9, color=(120, 135, 155))
    add_page_number_footer(sec)

    # ---------- 封面页 ----------
    for _ in range(2):
        doc.add_paragraph()
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.add_run().add_picture(str(LOGO), width=Cm(4.2))

    p_school = doc.add_paragraph()
    p_school.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_school.paragraph_format.space_before = Pt(10)
    r = p_school.add_run("浙江工业大学之江学院")
    set_run_font(r, east_asia="黑体", size=26, bold=True, color=(13, 31, 51))

    p_en = doc.add_paragraph()
    p_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_en.add_run("ZHIJIANG COLLEGE, ZHEJIANG UNIVERSITY OF TECHNOLOGY")
    set_run_font(r, size=9.5, color=(15, 116, 184))

    p_type = doc.add_paragraph()
    p_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_type.paragraph_format.space_before = Pt(28)
    r = p_type.add_run(spec["doc_type"])
    set_run_font(r, east_asia="黑体", size=22, bold=True, color=(15, 116, 184))

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(18)
    r = p_title.add_run(spec["cover_title"])
    set_run_font(r, east_asia="黑体", size=26, bold=True, color=(13, 31, 51))

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_sub.add_run(spec["cover_sub"])
    set_run_font(r, east_asia="黑体", size=13, color=(90, 105, 125))

    doc.add_paragraph()
    doc.add_paragraph()
    table = doc.add_table(rows=len(spec["meta"]), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, (k, v) in enumerate(spec["meta"]):
        c0, c1 = table.rows[i].cells
        c0.width = Cm(4.0)
        c1.width = Cm(8.5)
        for c in (c0, c1):
            tcPr = c._tc.get_or_add_tcPr()
            tcBorders = parse_xml(
                f'<w:tcBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="0" w:color="B8CCE4"/></w:tcBorders>'
            )
            tcPr.append(tcBorders)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r0 = p0.add_run(k + "：")
        set_run_font(r0, east_asia="黑体", size=13, bold=True, color=(30, 41, 59))
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r1 = p1.add_run("  " + v)
        set_run_font(r1, size=13, color=(30, 41, 59))
        table.rows[i].height = Cm(0.95)

    if not spec.get("toc_field"):
        add_toc_page(doc)
    return doc


def add_toc_page(doc):
    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.page_break_before = True
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_toc.add_run("目　　录")
    set_run_font(r, east_asia="黑体", size=20, bold=True, color=(13, 31, 51))
    p_toc.paragraph_format.space_after = Pt(18)
    p_field = doc.add_paragraph()
    add_field(p_field, 'TOC \\o "1-3" \\h \\z \\u')
    note = doc.add_paragraph()
    nr = note.add_run(
        "提示：目录页码在首次打开 Word 文档后，按 Ctrl+A 全选并按 F9（或右键“更新域”）即可自动生成。"
    )
    set_run_font(nr, size=9.5, color=(110, 120, 135))


def add_inline(paragraph, text, size=12, base_color=None, east_asia="宋体"):
    tokens = re.split(r"(\*\*.*?\*\*|`.*?`)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = paragraph.add_run(tok[2:-2])
            set_run_font(r, east_asia=east_asia, size=size, bold=True, color=base_color)
        elif tok.startswith("`") and tok.endswith("`"):
            r = paragraph.add_run(tok[1:-1])
            set_run_font(
                r,
                east_asia="Consolas",
                latin="Consolas",
                size=max(8.5, size - 1.5),
                color=(15, 90, 150),
            )
        else:
            r = paragraph.add_run(tok)
            set_run_font(r, east_asia=east_asia, size=size, color=base_color)


def text_width(s):
    return sum(2 if ord(c) > 127 else 1 for c in s)


def render_table(doc, rows):
    if not rows:
        return
    header, data = rows[0], rows[1:]
    ncols = len(header)
    table = doc.add_table(rows=1 + len(data), cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    weights = []
    for c in range(ncols):
        col_texts = [header[c]] + [r[c] if c < len(r) else "" for r in data]
        w = max(6, min(34, max(text_width(t) for t in col_texts) * 0.85 + 4))
        weights.append(w)
    total_w = sum(weights)
    usable_cm = 15.6
    col_widths = [Cm(usable_cm * w / total_w) for w in weights]

    # 表头重复
    trPr = table.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))

    for r_idx, row_data in enumerate([header] + data):
        row = table.rows[r_idx]
        cant = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(cant)
        for c in range(ncols):
            cell = row.cells[c]
            cell.width = col_widths[c]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            txt = row_data[c] if c < len(row_data) else ""
            txt = txt.replace("**", "")
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.1
            if r_idx == 0:
                set_cell_shading(cell, "0F74B8")
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(txt)
                set_run_font(r, east_asia="黑体", size=9.5, bold=True, color=(255, 255, 255))
            else:
                if r_idx % 2 == 0:
                    set_cell_shading(cell, "F4F9FD")
                r = p.add_run(txt)
                set_run_font(r, size=9, color=(30, 41, 59))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def render_image(doc, alt, rel_path, md_dir):
    path = (md_dir / rel_path).resolve()
    if not path.exists():
        p = doc.add_paragraph(f"[图片缺失：{rel_path}]")
        return
    with Image.open(path) as im:
        w, h = im.size
    ratio = h / w
    w_cm = 15.6
    h_cm = w_cm * ratio
    max_h = 18.5
    if h_cm > max_h:
        h_cm = max_h
        w_cm = h_cm / ratio
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(w_cm))
    if alt:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(10)
        r = cap.add_run(alt)
        set_run_font(r, east_asia="黑体", size=10.5, bold=True, color=(51, 65, 85))


def add_code_block(doc, code_lines):
    if not code_lines:
        return
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.right_indent = Cm(0.2)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.15
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>'))
    for i, ln in enumerate(code_lines):
        r = p.add_run(ln)
        set_run_font(r, east_asia="Consolas", latin="Consolas", size=8.5, color=(15, 23, 42))
        if i < len(code_lines) - 1:
            r.add_break()


def convert_md(doc, md_path, spec):
    md_dir = md_path.parent
    lines = md_path.read_text(encoding="utf-8").splitlines()

    # 跳过首个 --- 之前的封面占位区（封面已由脚本生成）
    start_idx = 0
    for i, ln in enumerate(lines):
        if ln.strip() == "---":
            start_idx = i + 1
            break

    i = start_idx
    first_h1_done = False
    skip_manual_toc = False
    while i < len(lines):
        ln = lines[i]
        stripped = ln.strip()

        if stripped.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            add_code_block(doc, block)
            continue

        if not stripped or stripped == "---":
            i += 1
            continue

        # Markdown 表格
        if (
            stripped.startswith("|")
            and i + 1 < len(lines)
            and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip())
        ):
            raw_rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                raw_rows.append(lines[i].strip())
                i += 1
            header = [c.strip() for c in raw_rows[0].strip("|").split("|")]
            data = [[c.strip() for c in r.strip("|").split("|")] for r in raw_rows[2:]]
            render_table(doc, [header] + data)
            continue

        # 图片
        m_img = re.fullmatch(r"!\[(.*?)\]\((.*?)\)", stripped)
        if m_img:
            render_image(doc, m_img.group(1), m_img.group(2), md_dir)
            i += 1
            continue

        # 标题
        m_h = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_h:
            level = len(m_h.group(1)) + spec["shift"]
            level = max(1, min(4, level))
            text = m_h.group(2).strip()
            if level == 1:
                if spec.get("page_break_h1") and first_h1_done:
                    pass
                p = doc.add_heading(level=1)
                p.paragraph_format.page_break_before = True
                p.paragraph_format.space_before = Pt(6)
                p.paragraph_format.space_after = Pt(12)
                r = p.add_run(text)
                set_run_font(
                    r,
                    east_asia="黑体",
                    size=18 if spec["shift"] == 0 else 17,
                    bold=True,
                    color=(13, 31, 51),
                )
                first_h1_done = True
                skip_manual_toc = text == "目录"
                if skip_manual_toc:
                    doc._body._body.remove(p._p)
                    add_toc_page(doc)
            else:
                skip_manual_toc = False
                p = doc.add_heading(level=level)
                p.paragraph_format.space_before = Pt(10 if level == 2 else 8)
                p.paragraph_format.space_after = Pt(6)
                size_map = {2: 14.5, 3: 12.5, 4: 11.5}
                r = p.add_run(text)
                set_run_font(
                    r,
                    east_asia="黑体",
                    size=size_map.get(level, 12),
                    bold=True,
                    color=(15, 116, 184) if level == 2 else (30, 41, 59),
                )
            i += 1
            continue

        if skip_manual_toc:
            i += 1
            continue

        # 引用块
        if stripped.startswith(">"):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.line_spacing = 1.3
            add_inline(p, stripped.lstrip("> ").strip(), size=10.5, base_color=(90, 105, 125))
            i += 1
            continue

        # 无序列表
        if re.match(r"^[-*]\s+", stripped):
            text = re.sub(r"^[-*]\s+", "", stripped)
            indent = len(ln) - len(ln.lstrip(" "))
            p = doc.add_paragraph(style="List Bullet")
            if indent >= 2:
                p.paragraph_format.left_indent = Cm(1.4)
            p.paragraph_format.line_spacing = 1.4
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, text, size=11.5)
            i += 1
            continue

        # 有序列表
        if re.match(r"^\d+\.\s+", stripped):
            text = re.sub(r"^\d+\.\s+", "", stripped)
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.line_spacing = 1.4
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, text, size=11.5)
            i += 1
            continue

        # 普通正文段落（合并连续非空行）
        para_lines = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", "|", "```", ">", "!", "- ", "---"))
                or re.match(r"^\d+\.\s+", nxt)
            ):
                break
            para_lines.append(nxt)
            i += 1
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(24)
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(5)
        add_inline(p, "".join(para_lines) if spec["shift"] == 0 else " ".join(para_lines), size=12)


def main():
    for spec in DOCS_SPEC:
        md_path = DOCS / spec["md"]
        doc = setup_document(spec)
        convert_md(doc, md_path, spec)
        out_path = DOCS / spec["docx"]
        doc.save(out_path)
        print(f"SAVED {out_path.name} ({out_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
