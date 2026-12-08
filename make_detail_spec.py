# -*- coding: utf-8 -*-
"""Build the fifth-experiment detailed design specification for TravelMind."""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"D:\code\python\TravelMind")
ASSETS = ROOT / "docs" / "第五次实验_assets"
OUT = ROOT / "docs" / "第五次实验_提交版" / "第9组-TravelMind-详细设计说明书.docx"
OUT.parent.mkdir(parents=True, exist_ok=True)

CN_FONT = "宋体"
EN_FONT = "Times New Roman"
BODY_SIZE = 12
TABLE_HEADER_FILL = "D9E2F3"
TABLE_ALT_FILL = "F2F6FC"
CODE_FILL = "F2F2F2"


def set_run_font(run, size=BODY_SIZE, bold=False, color=None):
    run.font.name = EN_FONT
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), CN_FONT)
    rfonts.set(qn("w:ascii"), EN_FONT)
    rfonts.set(qn("w:hAnsi"), EN_FONT)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell_margins(cell, left=0.10, right=0.10, top=0.05, bottom=0.05):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = tcPr.find(qn("w:tcMar"))
    if tcMar is None:
        tcMar = OxmlElement("w:tcMar")
        tcPr.append(tcMar)
    for tag, value in (("left", left), ("right", right), ("top", top), ("bottom", bottom)):
        node = tcMar.find(qn(f"w:{tag}"))
        if node is None:
            node = OxmlElement(f"w:{tag}")
            tcMar.append(node)
        node.set(qn("w:w"), str(int(Cm(value).twips)))
        node.set(qn("w:type"), "dxa")


def set_cell_text(cell, text, size=9, bold=False, center=False, color=None):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.1
    p.paragraph_format.first_line_indent = Pt(0)
    run = p.add_run(str(text))
    set_run_font(run, size=size, bold=bold, color=color)


def set_table_width(table, widths_cm):
    table.autofit = False
    tblPr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for row in table.rows:
        for idx, width in enumerate(widths_cm):
            row.cells[idx].width = Cm(width)
    for idx, width in enumerate(widths_cm):
        table.columns[idx].width = Cm(width)


def add_table(doc, headers, rows, widths, font_size=9, header_size=9, center_cols=None, alt=True):
    center_cols = center_cols or []
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_width(table, widths)
    hdr = table.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for idx, h in enumerate(headers):
        c = hdr.cells[idx]
        set_cell_text(c, h, size=header_size, bold=True, center=True)
        shade(c, TABLE_HEADER_FILL)
        set_cell_margins(c)
    for ridx, row in enumerate(rows):
        tr = table.add_row()
        trPr = tr._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        for cidx, value in enumerate(row):
            c = tr.cells[cidx]
            set_cell_text(c, value, size=font_size, center=(cidx in center_cols))
            set_cell_margins(c)
            if alt and ridx % 2 == 1:
                shade(c, TABLE_ALT_FILL)
    return table


_TABLE_COUNTS: dict[int, int] = {}
_FIGURE_COUNTS: dict[int, int] = {}


def add_caption(doc, chapter, title):
    _TABLE_COUNTS[chapter] = _TABLE_COUNTS.get(chapter, 0) + 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    run = p.add_run(f"表 {chapter}-{_TABLE_COUNTS[chapter]}  {title}")
    set_run_font(run, size=10.5, bold=True)


def add_figure_caption(doc, chapter, title):
    _FIGURE_COUNTS[chapter] = _FIGURE_COUNTS.get(chapter, 0) + 1
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(8)
    run = p.add_run(f"图 {chapter}-{_FIGURE_COUNTS[chapter]}  {title}")
    set_run_font(run, size=10.5)


def add_body(doc, text, indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.first_line_indent = Pt(24) if indent else Pt(0)
    pf.keep_together = True
    run = p.add_run(text)
    set_run_font(run, size=BODY_SIZE)


def add_bullet(doc, text, size=BODY_SIZE):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.4
    pf.space_before = Pt(0)
    pf.space_after = Pt(3)
    pf.left_indent = Cm(0.74)
    pf.first_line_indent = Cm(-0.37)
    pf.keep_together = True
    run = p.add_run(text)
    set_run_font(run, size=size)


def add_ref(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(3)
    pf.left_indent = Cm(0.74)
    pf.first_line_indent = Cm(-0.74)
    pf.keep_together = True
    run = p.add_run(text)
    set_run_font(run, size=BODY_SIZE)


def add_heading(doc, text, level=1):
    p = doc.add_heading(level=level)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.keep_with_next = True
    if level == 1:
        pf.space_before = Pt(12)
        pf.space_after = Pt(6)
        size = 14
    elif level == 2:
        pf.space_before = Pt(10)
        pf.space_after = Pt(4)
        size = 13
    else:
        pf.space_before = Pt(8)
        pf.space_after = Pt(4)
        size = 12
    run = p.add_run(text)
    set_run_font(run, size=size, bold=True, color=RGBColor(0, 0, 0))


def add_picture(doc, path, width_cm=15.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))


def add_code_block(doc, lines):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    set_table_width(table, [16.0])
    trPr = table.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    cell = table.rows[0].cells[0]
    shade(cell, CODE_FILL)
    set_cell_margins(cell, left=0.2, right=0.2, top=0.12, bottom=0.12)
    cell.paragraphs[0]._element.getparent().remove(cell.paragraphs[0]._element)
    for line in lines:
        p = cell.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.first_line_indent = Pt(0)
        run = p.add_run(line if line else " ")
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")


def add_page_number_footer(section):
    section.different_first_page_header_footer = True
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("第 ")
    set_run_font(run, size=9)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "1"
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    run._r.append(t)
    run._r.append(fld3)
    run2 = p.add_run(" 页")
    set_run_font(run2, size=9)


def new_section(doc, *, landscape: bool):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Cm(29.7)
        section.page_height = Cm(21.0)
        section.left_margin = Cm(2.0)
        section.right_margin = Cm(2.0)
        section.top_margin = Cm(1.8)
        section.bottom_margin = Cm(1.6)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.left_margin = Cm(2.6)
        section.right_margin = Cm(2.4)
        section.top_margin = Cm(2.4)
        section.bottom_margin = Cm(2.2)
    section.footer.is_linked_to_previous = True
    section.different_first_page_header_footer = False
    return section


def add_toc(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "（在 Word 中右键“更新域”生成目录）"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(t)
    run._r.append(fld_end)
    set_run_font(run, size=10.5)


def build_static_toc(doc, marker):
    """Insert a compact one-page TOC before the marker using page numbers from JSON."""
    mapping_path = ROOT / "docs" / "第五次实验_assets" / "toc_pages.json"
    mapping = {}
    if mapping_path.exists():
        mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
    entries = []
    for p in doc.paragraphs:
        if p.style.name not in ("Heading 1", "Heading 2"):
            continue
        text = p.text.strip()
        if not text or not text[0].isdigit():
            continue
        entries.append((p.style.name, text))
    for style, text in entries:
        para = marker.insert_paragraph_before()
        pf = para.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(1)
        pf.line_spacing = 0.95
        pf.first_line_indent = Pt(0)
        if style == "Heading 2":
            pf.left_indent = Cm(0.75)
        pf.tab_stops.add_tab_stop(Cm(15.9), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        run = para.add_run(text)
        set_run_font(run, size=10.5 if style == "Heading 1" else 9.0, bold=(style == "Heading 1"))
        run2 = para.add_run("\t" + str(mapping.get(text, "—")))
        set_run_font(run2, size=10.5 if style == "Heading 1" else 9.0, bold=(style == "Heading 1"))
    marker._element.getparent().remove(marker._element)


# ---------------------------------------------------------------------------
# document setup
# ---------------------------------------------------------------------------
doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.left_margin = Cm(2.6)
section.right_margin = Cm(2.4)
section.top_margin = Cm(2.4)
section.bottom_margin = Cm(2.2)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = EN_FONT
normal.font.size = Pt(BODY_SIZE)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), CN_FONT)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.first_line_indent = Pt(24)

for name, size in (("Heading 1", 14), ("Heading 2", 13), ("Heading 3", 12)):
    st = styles[name]
    st.font.name = EN_FONT
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor(0, 0, 0)
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), CN_FONT)
styles["Heading 1"].paragraph_format.page_break_before = True

add_page_number_footer(section)
header = section.header
hp = header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
hr = hp.add_run("TravelMind 智能旅行规划系统 · 详细设计说明书")
set_run_font(hr, size=9, color=RGBColor(0x66, 0x66, 0x66))

doc.core_properties.title = "TravelMind 智能旅行规划系统详细设计说明书"
doc.core_properties.author = "第 9 组"
doc.core_properties.subject = "软件工程综合实验第五次实验"


def centered(text, size, bold=False, after=6, color=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, color=color)


# ---------------------------------------------------------------------------
# cover
# ---------------------------------------------------------------------------
centered("", 10, after=0)
centered("软件工程综合实验", 16, after=10)
centered("第五次实验：详细设计说明书", 14, after=24)
centered("TravelMind 智能旅行规划系统", 24, bold=True, after=8)
centered("详细设计说明书", 22, bold=True, after=24)
centered(
    "本说明书在实验四软件结构图与模块说明表的基础上，逐个模块说明内部处理逻辑、"
    "数据结构、接口与出错处理，作为实验六编码、测试和组内分工的直接依据。",
    10.5,
    after=30,
)

cover = doc.add_table(rows=6, cols=2)
cover.style = "Table Grid"
cover.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_width(cover, [3.2, 7.0])
cover_rows = [
    ("小　　组", "第 9 组"),
    ("小组成员", "吴梓豪　杨诗哲　方伟明"),
    ("指导教师", "刘镭"),
    ("课程名称", "软件工程实验"),
    ("设计版本", "V1.0"),
    ("完成日期", "2026 年 12 月 8 日"),
]
for i, (key, value) in enumerate(cover_rows):
    set_cell_text(cover.rows[i].cells[0], key, size=10.5, bold=True, center=True)
    set_cell_text(cover.rows[i].cells[1], value, size=10.5)
    set_cell_margins(cover.rows[i].cells[0], top=0.12, bottom=0.12)
    set_cell_margins(cover.rows[i].cells[1], top=0.12, bottom=0.12)

doc.add_page_break()
add_heading(doc, "修订记录", 1)
add_caption(doc, 0, "文档修订记录")
add_table(
    doc,
    ["版本", "日期", "修订内容", "修订人"],
    [
        ["V1.0", "2026-12-08", "依据实验四 V1.2 结构图完成全部核心模块详细设计；外围模块按代表性设计；补充数据库表、接口规约、错误码和评审记录。", "第 9 组"],
    ],
    [2.0, 3.0, 9.2, 1.8],
    font_size=9,
    center_cols=[0, 1, 3],
)

doc.add_page_break()
add_heading(doc, "目　录", 1)
toc_marker = doc.add_paragraph("__TOC_PLACEHOLDER__")

# ---------------------------------------------------------------------------
# 1 引言
# ---------------------------------------------------------------------------
add_heading(doc, "1 引言", 1)
add_heading(doc, "1.1 编写目的", 2)
add_body(doc, "本说明书用于指导 TravelMind 智能旅行规划系统的编码、测试和组内分工。读者对象为第 9 组编码人员、测试人员、课程指导教师和评审人。文档在实验四《概要设计说明书》确定的 27 个模块边界内，逐个模块说明内部处理逻辑、关键数据结构、模块接口、数据库表、界面布局和出错处理，使程序员不需要再询问设计者即可开始编码。")
add_body(doc, "本阶段不展开到具体编程语言的源码、框架配置和部署脚本；伪代码只描述处理步骤，不代替实现。凡涉及外部服务（高德、RollingGo）的地方，只说明请求、返回、状态与失败降级，不把第三方原始响应直接暴露给上层。")

add_heading(doc, "1.2 项目背景", 2)
add_body(doc, "TravelMind 是软件工程课程设计项目，面向国内单城市多日旅行规划。系统接收城市、日期、天数、人数、预算、兴趣、节奏、交通偏好、每日时间窗和步行上限，生成逐日行程，接入真实高德路线与近 4 天天气，计算门票、市内交通、餐饮、住宿四类费用，输出每日 1→2→3 静态顺序图和未知项说明，并支持方案版本保存、历史查看和重新生成。验收城市为福州、北京，上海为可选扩展。")
add_body(doc, "前四次实验依次完成了可行性研究、项目开发计划、需求分析和概要设计。实验四最终结构为 27 个模块：M0 行程规划总控；M1 输入与候选控制（M1.1～M1.5）；M2 行程编排控制（M2.1～M2.4）；M3 路线与费用控制（M3.1～M3.4）；M4 结果输出控制（M4.1～M4.3）；M5 版本事务调度（M5.1～M5.5）。本设计沿用该编号，不新增、删除或合并模块。")

add_heading(doc, "1.3 定义", 2)
add_caption(doc, 1, "主要术语与缩写")
add_table(
    doc,
    ["术语", "说明"],
    [
        ["POI", "Point of Interest，景点/兴趣点；本系统只取城市内的景点类 POI。"],
        ["候选（PlanningCandidate）", "从 POI、开放时间、票价整合出的规划器输入对象。"],
        ["逐日草案（DayPlan）", "某一天按时间排列的景点、路线段、天气、步行距离和用餐块。"],
        ["硬约束", "开放时间、每日时间窗、步行上限、每日条目上限、跨日不重复、指定景点必须排入。"],
        ["软目标", "预算、兴趣匹配、节奏、路线便利、天气适宜性、费用构成；只影响评分，不补偿硬约束违规。"],
        ["指定/排除景点", "用户在已有方案上批量指定“某天必须包含某景点”或“不要某景点”，提交后整趟重生成新版本；不新增模块。"],
        ["版本（PlanVersion）", "一次规划条件、结果、数据快照和餐宿选择的持久化记录；重新规划只追加版本。"],
        ["路线状态", "ok/failed/mock；failed 时距离/耗时为 null，不得用直线距离冒充。"],
        ["费用三态", "confirmed/estimated/partial/unknown；unknown 金额为 null，不按 0 元计入。"],
        ["静态顺序图", "后端代理高德底图并用 Pillow 绘制 1→2→3 编号的 PNG，不做导航和交互地图。"],
        ["判定表", "用条件组合与动作的表格表达多分支业务规则，保证条件组合不遗漏。"],
        ["接口规约", "接口名称、参数、返回值、错误码及含义的约定，是模块之间的“合同”。"],
    ],
    [3.6, 12.2],
    font_size=9,
    center_cols=[0],
)

add_heading(doc, "1.4 参考资料", 2)
for text in [
    "[1] 《TravelMind 智能旅行规划系统需求规格说明书》，第 9 组，2026-11。",
    "[2] 《TravelMind 智能旅行规划系统概要设计说明书》V1.2，第 9 组，2026-11-27。",
    "[3] 《TravelMind API Contract v0.3》，docs/API_CONTRACT_V0.3.md。",
    "[4] 《TravelMind 当前需求与实施计划》，docs/PROJECT_PLAN.md。",
    "[5] GB/T 8567—2006《计算机软件文档编制规范》。",
    "[6] 《软件工程》设计性实验学生指导书及第五次实验任务说明。",
]:
    add_ref(doc, text)

# ---------------------------------------------------------------------------
# 2 设计概述
# ---------------------------------------------------------------------------
add_heading(doc, "2 设计概述", 1)
add_heading(doc, "2.1 设计依据与范围", 2)
add_body(doc, "本设计以实验四 V1.2 的最终软件结构图和模块说明表为依据。复核后确认：M0～M5 的控制关系、M1.1～M5.5 的功能边界、扇出 3～5、模块总数 27、层次不超过三级均保持不变。本次不对概要设计做结构性修订。")
add_body(doc, "模块清单与设计深度见表 2-1。按第五次实验要求，核心加工模块和数据存取模块全部完整设计；M1.4 基础数据维护属于面向维护人员的辅助入口，M4.2 静态图生成属于外部工具型模块，二者按代表性模块展开，说明其输入输出、关键步骤与出错处理，不再逐行展开全部绘图细节。界面类内容不在 27 个后端模块中单列，统一放在 4.4 节说明。")
add_caption(doc, 2, "详细设计模块清单与设计深度")
module_rows = [
    ["M0", "行程规划总控", "控制", "完整", "总控调度，必须完整设计"],
    ["M1", "输入与候选控制", "控制", "完整", "主链路入口"],
    ["M1.1", "条件校验", "核心功能", "完整", "含指定/排除约束校验"],
    ["M1.2", "候选检索", "核心功能", "完整", "POI 候选来源"],
    ["M1.3", "开放与票价筛选", "核心功能", "完整", "硬约束与票价状态"],
    ["M1.4", "基础数据维护", "外围功能", "代表性", "维护人员入口，非旅行者主流程"],
    ["M1.5", "基础数据访问", "数据存取", "完整", "D1 唯一访问入口"],
    ["M2", "行程编排控制", "控制", "完整", "逐日编排调度"],
    ["M2.1", "候选池整理", "核心功能", "完整", "评分、指定优先、稳定偏好"],
    ["M2.2", "逐日分配", "核心功能", "完整", "跨日去重与未来指定预留"],
    ["M2.3", "顺序与时间编排", "核心功能", "完整", "时间窗、用餐、缓冲"],
    ["M2.4", "约束校验与调整", "核心功能", "完整", "硬约束与冲突码"],
    ["M3", "路线与费用控制", "控制", "完整", "路线/天气/费用调度"],
    ["M3.1", "路线天气获取", "核心功能", "完整", "真实路线与天气"],
    ["M3.2", "费用核算", "核心功能", "完整", "四类费用与预算差额"],
    ["M3.3", "外部服务适配", "核心功能", "完整", "高德协议隔离"],
    ["M3.4", "缓存管理", "核心功能", "完整", "TTL 与请求级缓存"],
    ["M4", "结果输出控制", "控制", "完整", "输出阶段调度"],
    ["M4.1", "结果组装", "核心功能", "完整", "逐日结果与费用"],
    ["M4.2", "静态图生成", "外围功能", "代表性", "外部工具型模块，说明关键投影与失败降级"],
    ["M4.3", "状态与未知项标注", "核心功能", "完整", "状态口径统一"],
    ["M5", "版本事务调度", "控制", "完整", "版本操作事务"],
    ["M5.1", "事务鉴别", "核心功能", "完整", "保存/查看/重新生成/调整"],
    ["M5.2", "版本保存", "数据存取", "完整", "唯一版本号与快照"],
    ["M5.3", "版本查询", "数据存取", "完整", "列表/详情/选择读取"],
    ["M5.4", "重新生成调度", "核心功能", "完整", "循环回 M0"],
    ["M5.5", "版本数据访问", "数据存取", "完整", "D2 唯一访问入口"],
]
add_table(doc, ["编号", "名称", "层次", "设计深度", "取舍说明"], module_rows, [1.6, 4.1, 2.4, 2.0, 5.7], font_size=8.5, center_cols=[0, 2, 3])

new_section(doc, landscape=True)
add_picture(doc, ROOT / "docs" / "第四次实验_assets" / "structure_final.png", width_cm=25.0)
add_figure_caption(doc, 2, "最终软件结构图（27 个模块，沿用实验四图 3-3）")
new_section(doc, landscape=False)

add_heading(doc, "2.2 设计约束", 2)
add_body(doc, "编码阶段必须遵守以下约束。约束与实验四的模块边界、实验三的数据口径和课程环境一致；任何偏离都应在修订记录中说明。")
add_caption(doc, 2, "设计约束与落实方式")
add_table(
    doc,
    ["约束", "具体要求", "落实方式"],
    [
        ["运行环境", "Windows 本地演示；后端 Python 3.11 + FastAPI；前端 Vue 3 + TypeScript + Vite；PostgreSQL + PostGIS。", "后端通过 .env 配置数据库与高德 Key；前端通过 Vite 代理访问后端。"],
        ["模块边界", "沿用实验四 27 个模块编号，不新增/删除/合并；不改变调用关系。", "第 5 章逐模块编号；指定/排除景点作为 M1.1、M2.4、M5.1 的内部逻辑。"],
        ["命名规范", "Python 模块/函数小写下划线；类名 PascalCase；数据库表名小写下划线；JSON 字段小写下划线。", "与现有 app/、schemas/、models/ 命名保持一致。"],
        ["数据口径", "金额 CNY、两位小数；距离米、耗时秒；坐标库内 WGS84，调用高德前转 GCJ-02。", "costs.py、coordinates.py 统一处理，模块内不重复实现。"],
        ["未知数据", "未知必须显式标记，不能填 0、空字符串或假装已确认。", "费用 unknown 金额为 null；路线 failed 距离/耗时为 null；天气 unknown 不参与评分。"],
        ["外部服务", "单元测试不访问真实高德/RollingGo；Key 只存在后端环境变量。", "测试用固定 fixture/MockTransport；前端不接触 Key。"],
        ["文档一致", "模块编号、接口字段、数据库表名与本说明书一致；变更先改文档再改代码。", "评审时按表 7-4 逐项核对。"],
    ],
    [2.8, 7.6, 5.4],
    font_size=8.8,
    center_cols=[0],
)

add_heading(doc, "2.3 与实验四的差异说明", 2)
add_body(doc, "实验四 V1.2 之后，代码在既有模块内部增加了“指定某天景点/排除景点后整趟重生成”和“保存餐宿选择时原子重算费用”两项能力。按本次实验“不改变模块边界”的要求，本设计将其处理为模块内部行为，不新增模块、不改变调用关系：")
for text in [
    "M1.1 条件校验增加 pinned_by_day、excluded_poi_ids、base_plan_id 的字段级和跨字段校验；",
    "M2.4 约束校验增加“指定景点必须排入”的硬约束和六类冲突原因码；",
    "M5.1 事务鉴别增加“基于已有版本调整”的保存路径，仍走 M5.2 保存新版本；",
    "M4.2 静态图投影改为高德 512px 世界瓦片口径，属于模块内部实现修正，不改变接口；",
    "M5.2 保存的 request_json 增加上述字段，plan_json 结构不变，旧版本仍可读取。",
]:
    add_bullet(doc, text)
add_body(doc, "这些差异不改变 27 个模块的职责、编号和调用关系，因此不需要回退修订实验四结构图；但应在实验六编码说明和测试用例中单独覆盖。")

# ---------------------------------------------------------------------------
# 3 数据结构设计
# ---------------------------------------------------------------------------
add_heading(doc, "3 数据结构设计", 1)
add_heading(doc, "3.1 数据库表结构", 2)
add_body(doc, "系统当前有 16 张表。与 v0.3 规划主链路直接相关的是 cities、users、pois、opening_hours、tickets、trips、plan_versions 七张；其余九张为早期演示或只读遗留表，当前规划与版本主链路不写入。表结构以 SQLAlchemy 模型为准，PostgreSQL 使用 JSONB，SQLite 测试使用 JSON。")
add_body(doc, "主键均为自增整数；金额 Numeric(12,2) 或 Numeric(10,2)；时间带时区；几何字段使用 PostGIS geometry(POINT,4326)。所有表保留 created_at；可变表保留 updated_at。")

active_tables = [
    ("cities", "城市", [
        ("id", "INTEGER", "PK", "城市主键"),
        ("name", "VARCHAR(128)", "NOT NULL", "城市名，唯一检索依据"),
        ("province", "VARCHAR(128)", "NULL", "省份"),
        ("country", "VARCHAR(64)", "NOT NULL", "国家，默认中国"),
        ("amap_adcode", "VARCHAR(16)", "NULL", "高德行政区划编码；北京 110000、福州 350100"),
        ("geom", "geometry(POINT,4326)", "NOT NULL", "城市中心点 WGS84"),
        ("created_at", "TIMESTAMP", "NOT NULL", "创建时间"),
        ("updated_at", "TIMESTAMP", "NOT NULL", "更新时间"),
    ]),
    ("users", "用户", [
        ("id", "INTEGER", "PK", "用户主键；首版仅演示用户"),
        ("username", "VARCHAR(64)", "NOT NULL", "用户名"),
        ("email", "VARCHAR(255)", "NULL", "邮箱"),
        ("phone", "VARCHAR(32)", "NULL", "电话"),
        ("full_name", "VARCHAR(128)", "NULL", "姓名"),
        ("is_active", "BOOLEAN", "NOT NULL", "是否启用"),
        ("created_at", "TIMESTAMP", "NOT NULL", "创建时间"),
        ("updated_at", "TIMESTAMP", "NOT NULL", "更新时间"),
    ]),
    ("pois", "景点 POI", [
        ("id", "INTEGER", "PK", "POI 主键"),
        ("city_id", "INTEGER", "FK→cities.id，NOT NULL", "所属城市"),
        ("name", "VARCHAR(255)", "NOT NULL", "景点名"),
        ("poi_type", "VARCHAR(64)", "NOT NULL", "高德类型原文"),
        ("category", "VARCHAR(128)", "NULL", "人工类别，用于兴趣匹配"),
        ("description", "TEXT", "NULL", "简介"),
        ("geom", "geometry(POINT,4326)", "NOT NULL", "景点坐标 WGS84"),
        ("rating", "NUMERIC(3,2)", "NULL", "评分"),
        ("avg_cost", "NUMERIC(10,2)", "NULL", "参考人均，不作为门票"),
        ("address", "TEXT", "NULL", "地址"),
        ("source", "VARCHAR(128)", "NOT NULL", "数据来源"),
        ("source_url", "TEXT", "NULL", "来源链接"),
        ("crawl_time", "TIMESTAMP", "NULL", "采集时间"),
        ("confidence", "NUMERIC(4,3)", "NULL", "可信度 0～1"),
        ("interest_tags", "JSON/JSONB", "NOT NULL", "兴趣标签权重"),
        ("visit_minutes", "INTEGER", "NULL", "建议游玩时长（分钟）"),
        ("opening_hours_raw", "TEXT", "NULL", "开放时间原文"),
        ("created_at", "TIMESTAMP", "NOT NULL", "创建时间"),
        ("updated_at", "TIMESTAMP", "NOT NULL", "更新时间"),
    ]),
    ("opening_hours", "开放时间", [
        ("id", "INTEGER", "PK", "主键"),
        ("poi_id", "INTEGER", "FK→pois.id，NOT NULL", "所属景点"),
        ("day_of_week", "VARCHAR(16)", "NOT NULL", "mon/tue/wed/thu/fri/sat/sun"),
        ("open_time", "TIME", "NULL", "开放时间；空表示未知"),
        ("close_time", "TIME", "NULL", "关闭时间；空表示未知"),
        ("is_closed", "BOOLEAN", "NOT NULL", "是否明确闭馆"),
        ("effective_from", "DATE", "NULL", "生效开始"),
        ("effective_to", "DATE", "NULL", "生效结束"),
        ("source", "VARCHAR(128)", "NOT NULL", "官方/高德等来源"),
        ("source_url", "TEXT", "NULL", "来源链接"),
        ("updated_at", "TIMESTAMP", "NOT NULL", "更新时间"),
        ("confidence", "NUMERIC(4,3)", "NULL", "可信度"),
    ]),
    ("tickets", "门票", [
        ("id", "INTEGER", "PK", "主键"),
        ("poi_id", "INTEGER", "FK→pois.id，NOT NULL", "所属景点"),
        ("ticket_type", "VARCHAR(64)", "NOT NULL", "成人票/学生票/联票等"),
        ("price", "NUMERIC(10,2)", "NOT NULL", "单价"),
        ("currency", "VARCHAR(16)", "NOT NULL", "默认 CNY"),
        ("price_desc", "TEXT", "NULL", "旺季/淡季等说明"),
        ("status", "VARCHAR(16)", "NOT NULL", "confirmed/estimated/unknown"),
        ("applies_to", "VARCHAR(32)", "NULL", "adult/child/student 等"),
        ("effective_from", "DATE", "NULL", "适用开始"),
        ("effective_to", "DATE", "NULL", "适用结束"),
        ("source", "VARCHAR(128)", "NOT NULL", "官方来源"),
        ("source_url", "TEXT", "NULL", "官方链接"),
        ("verified_at", "DATE", "NULL", "核验日期"),
        ("raw_text", "TEXT", "NULL", "官方原文"),
        ("updated_at", "TIMESTAMP", "NOT NULL", "更新时间"),
        ("confidence", "NUMERIC(4,3)", "NULL", "可信度"),
    ]),
    ("trips", "旅行容器", [
        ("id", "INTEGER", "PK", "主键"),
        ("user_id", "INTEGER", "FK→users.id，NOT NULL", "所属用户"),
        ("destination_city_id", "INTEGER", "FK→cities.id，NOT NULL", "目的地城市"),
        ("destination_city_name", "VARCHAR(128)", "NOT NULL", "创建时城市名快照"),
        ("destination_city_adcode", "VARCHAR(16)", "NULL", "创建时 adcode 快照"),
        ("title", "VARCHAR(200)", "NOT NULL", "标题"),
        ("created_at", "TIMESTAMP", "NOT NULL", "创建时间"),
        ("updated_at", "TIMESTAMP", "NOT NULL", "更新时间"),
    ]),
    ("plan_versions", "方案版本", [
        ("id", "INTEGER", "PK", "版本主键"),
        ("trip_id", "INTEGER", "FK→trips.id，NOT NULL", "所属旅行"),
        ("version_no", "INTEGER", "NOT NULL，UNIQUE(trip_id, version_no)", "版本号，从 1 递增"),
        ("status", "VARCHAR(16)", "NOT NULL", "ok/partial/empty"),
        ("start_date", "DATE", "NOT NULL", "首日"),
        ("days_count", "INTEGER", "NOT NULL", "天数"),
        ("adults_count", "INTEGER", "NOT NULL", "成人数"),
        ("children_count", "INTEGER", "NOT NULL", "儿童数"),
        ("budget_total", "NUMERIC(12,2)", "NOT NULL", "整单预算"),
        ("total_estimated_cost", "NUMERIC(12,2)", "NOT NULL", "已确认+估算总额"),
        ("budget_difference", "NUMERIC(12,2)", "NOT NULL", "预算差额"),
        ("over_budget", "BOOLEAN", "NOT NULL", "是否超预算"),
        ("weather_known", "BOOLEAN", "NOT NULL", "天气是否全部已知"),
        ("request_json", "JSON/JSONB", "NOT NULL", "请求条件快照（含指定/排除）"),
        ("plan_json", "JSON/JSONB", "NOT NULL", "完整方案快照（只读）"),
        ("data_snapshot", "JSON/JSONB", "NOT NULL", "数据来源与版本"),
        ("selection_json", "JSON/JSONB", "NOT NULL", "餐宿选择与重算费用"),
        ("generated_at", "TIMESTAMP", "NOT NULL", "生成时间"),
        ("created_at", "TIMESTAMP", "NOT NULL", "创建时间"),
    ]),
]
for idx, (table_name, title, fields) in enumerate(active_tables, start=1):
    add_heading(doc, f"3.1.{idx} {table_name}（{title}）", 3)
    add_caption(doc, 3, f"{table_name} 表结构")
    add_table(doc, ["字段", "类型", "约束", "说明"], fields, [3.3, 4.0, 4.4, 4.1], font_size=8.0, center_cols=[0, 1])

add_heading(doc, "3.2 遗留表与只读说明", 2)
add_body(doc, "以下九张表来自早期演示或中间版本，当前规划、版本保存和费用主链路不写入。保留是为了兼容历史数据；新代码不得依赖这些表判断当前行程。实验六如需清理，应先做数据迁移和回滚方案，不在本次详细设计中删除。")
add_caption(doc, 3, "遗留表清单与处理")
add_table(
    doc,
    ["表名", "主要内容", "当前处理"],
    [
        ["hotels / hotel_offers", "演示酒店与房价", "只读；住宿实时价走 RollingGo，不写此表"],
        ["weather", "演示天气", "只读；规划按高德实时预报，不写此表"],
        ["expenses", "旧 trip 级费用", "只读；费用改由 plan_versions.plan_json/selection_json 保存"],
        ["transport_plans / transport_options", "旧城际/市内交通方案", "只读；相邻景点路线实时走高德"],
        ["trip_days", "旧逐日表", "只读；逐日结果保存在 plan_json.days"],
        ["itinerary_items", "旧行程条目", "只读；条目保存在 plan_json.days[].items"],
        ["user_preferences", "旧用户偏好", "只读；偏好进入每次请求的 request_json"],
    ],
    [4.0, 5.4, 6.4],
    font_size=8.5,
    center_cols=[0],
)

add_heading(doc, "3.3 表间关系", 2)
add_body(doc, "核心关系为：City 1—N POI；POI 1—N OpeningHour；POI 1—N Ticket；User 1—N Trip；Trip 1—N PlanVersion。Trip 只保存目的地容器，日期、人数、预算和偏好属于 PlanVersion；因此重新规划只追加版本，不修改旧版本。")
add_caption(doc, 3, "核心表关系与删除策略")
add_table(
    doc,
    ["关系", "基数", "外键", "删除策略"],
    [
        ["City → POI", "1:N", "pois.city_id", "城市被引用时禁止删除"],
        ["POI → OpeningHour", "1:N", "opening_hours.poi_id", "随 POI 级联删除"],
        ["POI → Ticket", "1:N", "tickets.poi_id", "随 POI 级联删除"],
        ["User → Trip", "1:N", "trips.user_id", "首版不提供用户删除"],
        ["Trip → PlanVersion", "1:N", "plan_versions.trip_id", "随 Trip 级联删除；单版本可单独删除"],
    ],
    [4.0, 2.2, 5.2, 4.6],
    font_size=8.8,
    center_cols=[1],
)

add_heading(doc, "3.4 数据字典对照", 2)
add_body(doc, "表 3-10 把实验三数据字典中的主要数据流/存储对应到具体表和字段，回答“每条数据流的数据项最终存在哪里”。无法落到数据库的请求级缓存和内存对象，在“落点”中明确标注。")
add_caption(doc, 3, "数据流—数据存储对照")
add_table(
    doc,
    ["数据流/存储", "名称", "主要内容", "落点"],
    [
        ["F1 / D1", "出行条件 / 城市景点数据", "城市、日期、人数、预算、偏好", "trips、pois、opening_hours、tickets"],
        ["F2", "已校验条件", "校验后的字段与默认值", "plan_versions.request_json"],
        ["F3", "候选集", "POI、坐标、开放时间、票价状态", "pois + opening_hours + tickets → 内存 PlanningCandidate"],
        ["F4", "逐日草案", "日期、条目、时间、路线、步行", "plan_versions.plan_json.days"],
        ["F5", "路线/天气结果", "方式、距离、耗时、费用、天气", "plan_json.days[].legs/weather + data_snapshot"],
        ["F6", "完整方案", "逐日结果、费用、未知项", "plan_json"],
        ["F7", "页面结果", "结构化响应", "API 响应，不单独落表"],
        ["F8", "待保存方案", "完整方案快照", "plan_json"],
        ["F9 / F10", "版本记录 / 历史版本", "版本号、条件、结果、摘要", "plan_versions"],
        ["F11", "餐食/住宿选择", "已选餐厅、酒店、重算费用", "plan_versions.selection_json"],
        ["F12 / D3", "缓存", "路线/天气/静态图缓存", "进程内内存缓存，不落表"],
        ["F13 / D2", "版本操作请求 / 历史版本存储", "保存、查看、重新生成、调整", "plan_versions.request_json / plan_json"],
    ],
    [2.7, 4.2, 5.2, 5.5],
    font_size=8.2,
    center_cols=[0],
)

add_heading(doc, "3.5 模块内部数据结构", 2)
add_body(doc, "模块之间只传递领域对象和状态，不传递第三方原始响应。关键结构如下；字段类型以 Python dataclass/Pydantic 模型为准。")
add_caption(doc, 3, "关键内部数据结构")
add_table(
    doc,
    ["结构", "关键字段", "产生/使用模块"],
    [
        ["PlanningCandidate", "poi_id、name、category、interest_tags、estimated_cost、visit_minutes、opening_status、ticket_price/child_price/status、latitude/longitude、opening_windows", "M1.2 产生；M1.3、M2.1 使用"],
        ["DayPlan", "travel_date、items、legs、weather、walk_km、walk_constraint、meals", "M2.3 产生；M2.4、M3、M4 使用"],
        ["PlannedItem", "poi_id、name、start_time、end_time、estimated_cost、opening_known/status、ticket_price/status/source、order", "M2.3 产生；M4.1 输出"],
        ["PlannedLeg", "from_poi_id、to_poi_id、mode、distance_m、duration_s、walking_distance_m、status、cost、segments、fallback_duration_s", "M3.1 产生；M3.2、M4.1 使用"],
        ["TripPlan", "start_date、days、total_estimated_cost、budget_total、status、weather_known、pin_conflicts", "M0/M2 产生；M3/M4 使用"],
        ["PinConflict", "day_index、poi_id、poi_name、reason_code、reason", "M2.4 产生；M0 生成 409"],
        ["CostBreakdown", "tickets/transport/meals/lodging 的 amount+status、total_confirmed、total_estimated、unknown_items、budget_difference、budget_complete", "M3.2 产生；M4.1 输出"],
        ["PlanVersionSummary", "plan_id、version_no、status、start_date、days、人数、费用摘要、weather_known", "M5.3 产生；列表展示"],
    ],
    [3.6, 8.8, 4.4],
    font_size=8.2,
    center_cols=[0],
)

# ---------------------------------------------------------------------------
# 4 接口设计
# ---------------------------------------------------------------------------
add_heading(doc, "4 接口设计", 1)
add_heading(doc, "4.1 模块间接口规约", 2)
add_body(doc, "本节只写模块之间的调用契约，不写 HTTP 字段的完整 JSON。参数类型使用 Python 类型；错误码见 4.3。所有接口遵守：输入不修改调用方对象；失败返回显式状态或抛业务异常；不向上传递第三方原始响应。")

add_heading(doc, "4.1.1 规划整趟行程 plan_trip", 3)
add_caption(doc, 4, "plan_trip 参数与返回")
add_table(
    doc,
    ["项目", "内容"],
    [
        ["接口", "plan_trip(start_date, days, candidates, preferences, weather_by_date, route_provider, city, transport_preference, pinned_by_day, excluded_poi_ids, previous_day_by_poi) → TripPlan"],
        ["输入", "首日、天数 1～30、候选列表、偏好、按日期天气、路线提供者、城市名、交通偏好、指定/排除、上一版景点→天映射"],
        ["输出", "TripPlan：逐日 DayPlan、总费用、状态、天气已知标记、pin_conflicts"],
        ["错误", "days 越界抛 ValueError；指定冲突写入 pin_conflicts，不抛异常，由 M0 转 409"],
        ["约束", "不修改 candidates；同一景点不跨日重复；未来指定景点不得被更早日期占用"],
    ],
    [3.0, 13.0],
    font_size=8.8,
    center_cols=[0],
)

add_heading(doc, "4.1.2 单日排程 generate_day_plan", 3)
add_caption(doc, 4, "generate_day_plan 参数与返回")
add_table(
    doc,
    ["项目", "内容"],
    [
        ["接口", "generate_day_plan(travel_date, candidates, preferences, weather_suitable, weather, route_provider, city, transport_preference, pinned_poi_ids, preferred_poi_ids, stability_bonus) → DayPlan"],
        ["输入", "当天日期、候选、偏好、天气适宜性、天气对象、路线、城市、交通偏好、指定集合、稳定偏好集合、稳定加分 0.04"],
        ["输出", "DayPlan：items、legs、weather、walk_km、walk_constraint、meals"],
        ["错误", "候选不足返回空 items；路线失败产生 failed leg；不抛业务异常"],
        ["约束", "开放时间、每日时间窗、用餐顺延、步行上限、每日条目上限均在此执行"],
    ],
    [3.0, 13.0],
    font_size=8.8,
    center_cols=[0],
)

add_heading(doc, "4.1.3 费用核算 build_costs", 3)
add_caption(doc, 4, "build_costs 参数与返回")
add_table(
    doc,
    ["项目", "内容"],
    [
        ["接口", "build_costs(trip: TripPlan, request: PlanCreateRequest, city: str) → CostBreakdown"],
        ["输入", "整趟方案、请求（人数/预算/餐宿参数/房间/晚数）、城市名"],
        ["输出", "四类费用金额与状态、total_confirmed、total_estimated、unknown_items、budget_difference、budget_complete"],
        ["错误", "未知票价不抛错，金额置 null 并进入 unknown_items；城市无参考值时用请求值或标 unknown"],
        ["约束", "门票按成人/儿童人数乘单价；餐饮按人数×天数；住宿按房间×晚数；不含城际交通"],
    ],
    [3.0, 13.0],
    font_size=8.8,
    center_cols=[0],
)

add_heading(doc, "4.1.4 静态图 fetch_static_map", 3)
add_caption(doc, 4, "fetch_static_map 参数与返回")
add_table(
    doc,
    ["项目", "内容"],
    [
        ["接口", "fetch_static_map(points: list[tuple[float,float]], size='750*420', zoom: int|None, client: httpx.Client|None) → bytes"],
        ["输入", "GCJ-02 经纬度点列；尺寸；可选 zoom；可选 HTTP 客户端"],
        ["输出", "PNG 字节流；编号 1..N 已绘制"],
        ["错误", "无点、无 Key、请求失败、非 PNG、绘图失败均抛 StaticMapError"],
        ["约束", "zoom 按高德 512px 世界瓦片；四周留 60px；前端不接触 Key"],
    ],
    [3.0, 13.0],
    font_size=8.8,
    center_cols=[0],
)

add_heading(doc, "4.1.5 外部服务适配与版本接口", 3)
add_caption(doc, 4, "其他关键接口")
add_table(
    doc,
    ["接口", "输入", "输出", "错误/降级"],
    [
        ["CachedAmapProvider.route(origin, destination, mode, city, cityd)", "两坐标、方式、城市", "RouteLeg（距离/耗时/步行/费用/状态）", "超时/失败→status=failed，距离/耗时 None"],
        ["CachedAmapProvider.weather_by_date(city_adcode, dates)", "adcode、日期列表", "date→WeatherDay", "失败→空字典，上层标 unknown"],
        ["recalculate_selection_costs(version)", "PlanVersion（selection_json）", "CostBreakdown", "无选择时保留原估算；未知项保留"],
        ["version_detail(version)", "PlanVersion", "PlanDetail", "plan_json 缺字段时按 schema 默认值处理"],
    ],
    [5.0, 3.8, 3.8, 3.4],
    font_size=8.2,
    center_cols=[],
)

add_heading(doc, "4.2 外部 REST 接口", 2)
add_body(doc, "HTTP 接口以前端实际调用为准，路径统一前缀 /api/v1。所有写操作使用 JSON；错误响应统一为 {detail: ...}，业务冲突返回 409，参数校验失败返回 422，外部服务未配置返回 503，静态图失败返回 502。")
add_caption(doc, 4, "主要 REST 接口清单")
rest_rows = [
    ["POST", "/trips", "创建单城市旅行容器", "city、title", "TripRead", "404 城市不存在"],
    ["GET", "/trips", "我的方案列表", "user_id?", "TripList", "参数错误 422"],
    ["GET", "/trips/{id}", "旅行详情与版本列表", "—", "TripDetail", "404"],
    ["PUT", "/trips/{id}", "修改标题", "title", "TripRead", "404"],
    ["DELETE", "/trips/{id}", "删除旅行及其版本", "—", "204", "404"],
    ["POST", "/trips/{id}/plans", "生成并保存新版本", "PlanCreateRequest", "PlanDetail(201)", "409/422/503"],
    ["GET", "/trips/{id}/plans", "版本列表", "—", "PlanVersionList", "404"],
    ["GET", "/plans/{id}", "完整方案", "—", "PlanDetail", "404"],
    ["DELETE", "/plans/{id}", "删除版本", "—", "204", "404"],
    ["GET", "/plans/{id}/selections", "读取餐宿选择", "—", "PlanSelections", "404"],
    ["PUT", "/plans/{id}/selections", "保存选择并原子重算费用", "PlanSelections", "PlanDetail", "404"],
    ["POST", "/plans/{id}/costs/recalculate", "按已选餐宿重算", "—", "PlanDetail", "404"],
    ["GET", "/plans/{id}/days/{d}/map", "每日静态顺序图", "—", "PNG", "404/502"],
    ["GET", "/plans/{id}/days/{d}/poi-options", "按天可调整景点", "—", "PoiOptionList", "404"],
    ["GET", "/plans/{id}/days/{d}/meals/{type}/areas", "用餐区域", "—", "MealAreaList", "404/503"],
    ["GET", ".../areas/{area}/restaurants", "区域内餐厅", "—", "MealSuggestionList", "404/503"],
    ["GET", ".../nearby", "附近其他餐厅", "—", "MealSuggestionList", "404/503"],
    ["GET", "/plans/{id}/stays/suggestions", "住宿推荐", "—", "StaySuggestionList", "404/503"],
    ["GET", "/plans/{id}/stays/search", "按酒店/品牌搜索", "q", "StaySuggestionList", "404/503"],
]
add_table(doc, ["方法", "路径", "用途", "请求", "响应", "错误"], rest_rows, [1.2, 5.0, 4.0, 3.2, 3.0, 2.6], font_size=7.4, header_size=7.8, center_cols=[0])

add_heading(doc, "4.3 错误码体系", 2)
add_body(doc, "错误码按模块分段：TM-1xxx 输入与基础数据，TM-2xxx 排程与约束，TM-3xxx 外部服务，TM-4xxx 输出与静态图，TM-5xxx 版本，TM-9xxx 系统。HTTP 状态码只表达传输语义，业务原因由 error_code 和 details 表达。")
add_caption(doc, 4, "错误码与 HTTP 状态映射")
add_table(
    doc,
    ["错误码", "含义", "HTTP", "检测模块", "处理/提示"],
    [
        ["TM-1001", "请求参数校验失败", "422", "M1.1", "字段级错误列表"],
        ["TM-1002", "城市不存在", "404", "M1.2", "提示支持福州/北京"],
        ["TM-1003", "城市与 Trip 不一致", "409", "M0", "换城市请新建 Trip"],
        ["TM-1004", "基础版本不存在", "404", "M5.1", "提示版本已删除"],
        ["TM-1005", "基础版本条件不一致", "409", "M5.1", "请按表单重新生成"],
        ["TM-2001", "无可用候选", "404", "M1.2", "提示暂无可排景点"],
        ["TM-2101", "指定景点不在城市库", "409", "M2.4", "冲突列表"],
        ["TM-2102", "指定景点当天闭馆", "409", "M2.4", "冲突列表"],
        ["TM-2103", "开放窗口与时间窗不重叠", "409", "M2.4", "冲突列表"],
        ["TM-2104", "游玩时长超过时间窗", "409", "M2.4", "冲突列表"],
        ["TM-2105", "叠加用餐后放不下", "409", "M2.4", "冲突列表"],
        ["TM-2106", "当天名额/步行/时间冲突", "409", "M2.4", "冲突列表"],
        ["TM-3001", "高德未配置", "503", "M3.3", "降级为 unknown"],
        ["TM-3002", "路线失败", "200 + leg.status=failed", "M3.1", "距离/耗时 null，回退估算"],
        ["TM-3003", "天气未知", "200 + weather.status=unknown", "M3.1", "中性评分，备注"],
        ["TM-4001", "静态图失败", "502", "M4.2", "前端降级为列表"],
        ["TM-5001", "版本不存在", "404", "M5.3/M5.5", "提示版本不存在"],
        ["TM-5002", "版本号冲突", "409/500", "M5.2", "重试或提示"],
        ["TM-9001", "未捕获异常", "500", "M0", "记录日志，不暴露内部细节"],
    ],
    [2.2, 5.0, 3.4, 2.6, 4.0],
    font_size=8.0,
    center_cols=[0, 2, 3],
)

add_heading(doc, "4.4 用户界面设计", 2)
add_body(doc, "前端为 Vue 3 单页应用，采用“总览 → 创建旅行 → 方案结果 → 住宿推荐”的导航结构。界面不追求美工，但每个可操作元素都必须有明确的校验、成功反馈和失败反馈。图 4-1 为方案结果页的布局线框；表 4-8 说明主要界面的元素、校验和反馈。")
add_picture(doc, ASSETS / "wire_result.png", width_cm=15.8)
add_figure_caption(doc, 4, "方案结果页布局线框（桌面端）")
add_caption(doc, 4, "主要界面元素、校验与反馈")
add_table(
    doc,
    ["界面/区域", "主要元素", "输入/校验", "操作与反馈"],
    [
        ["总览", "三屏叙事、开始规划、导航", "滚动分页；表单字段必填", "滚动到创建页；缺字段提示"],
        ["创建旅行", "目的地、日期、天数、人数、预算、兴趣/节奏滑块、交通偏好", "城市非空且支持；日期非空；天数 1～30；人数≥1；预算≥0", "生成中禁用按钮；失败显示原因；成功进入结果页"],
        ["方案结果", "摘要卡、费用拆分、每日卡片、静态图、条目/路线、用餐块、工具栏", "版本/餐宿选择来自已保存版本", "查看版本、住宿推荐、重新生成、调整这天"],
        ["调整景点弹窗", "按天分组列表、搜索、指定/排除按钮、冲突列表", "闭馆/时间窗不可行置灰；指定数≤每日上限", "草稿条汇总；应用生成新版本；409 保留草稿并列出冲突"],
        ["餐厅弹窗", "用餐区域、区域内餐厅、附近其他、搜索", "用餐时间预算闸门；搜索词 1～50 字", "选择后写入选餐并自动重算费用"],
        ["住宿推荐", "酒店卡片、搜索、价格状态、选择", "搜索词 1～50 字；无房型不可选", "选择后写入住宿并自动重算费用"],
        ["版本历史", "版本列表、当前标记、查看/删除", "删除需二次确认", "删除当前版本后切到剩余最新版本"],
    ],
    [2.8, 5.2, 4.2, 5.0],
    font_size=8.0,
    center_cols=[0],
)
add_body(doc, "界面上的未知项必须显式展示：票价待核、天气未知、路线失败、静态图不可用分别使用不同文案，不能把失败显示成 0 元或“免费”。方案结果页同时展示“仅 5 个重点景点完成官方核验，其余票价待核”的口径说明。")

add_heading(doc, "4.5 界面动作与模块/接口对照", 2)
add_body(doc, "为避免界面动作与后端模块脱节，表 4-9 把主要交互动作映射到承接模块和接口。界面只负责收集、校验和展示，不直接拼接高德 Key，也不直接读写数据库。")
add_caption(doc, 4, "界面动作—模块—接口对照")
add_table(
    doc,
    ["界面动作", "触发位置", "承接模块", "接口/数据"],
    [
        ["生成方案", "总览/创建页", "M0、M1、M2、M3、M4、M5", "POST /trips/{id}/plans"],
        ["查看版本列表", "结果页工具栏", "M5.3、M5.5", "GET /trips/{id}/plans"],
        ["查看某版本", "版本面板", "M5.3、M5.5", "GET /plans/{id}"],
        ["重新生成", "结果页工具栏", "M5.4 → M0", "POST /trips/{id}/plans"],
        ["调整这天", "每日卡片", "M1.1、M2.4、M5.1、M5.2", "GET poi-options；POST plans（pinned）"],
        ["选择餐厅/酒店", "餐厅弹窗/住宿页", "M3.2、M5.5", "PUT /plans/{id}/selections"],
        ["查看静态图", "每日卡片", "M4.2", "GET /plans/{id}/days/{d}/map"],
        ["删除版本", "版本面板", "M5.5", "DELETE /plans/{id}"],
    ],
    [3.0, 3.4, 4.8, 4.8],
    font_size=8.4,
    center_cols=[0],
)

# ---------------------------------------------------------------------------
# 5 模块详细设计
# ---------------------------------------------------------------------------
add_heading(doc, "5 模块详细设计", 1)
add_body(doc, "本章按实验四模块编号逐节展开。每个模块给出编号/名称、功能与输入输出、处理逻辑、涉及的数据表与接口、出错处理。控制模块描述调度与分派，功能模块描述“怎么做”；伪代码只表达步骤，不是源代码。")

MODULE_TABLE: list[tuple] = []


def module_section(num, mid, name, kind, purpose, inputs, outputs, tables, calls, pseudo, errors, extra=None, figure=None):
    add_heading(doc, f"5.{num} {mid} {name}", 2)
    add_body(doc, f"模块类型：{kind}。{purpose}")
    if figure:
        add_picture(doc, figure, width_cm=15.6)
        add_figure_caption(doc, 5, f"{mid} 处理流程")
    add_caption(doc, 5, f"{mid} 输入输出与依赖")
    add_table(
        doc,
        ["项目", "内容"],
        [["输入", inputs], ["输出", outputs], ["数据表", tables], ["调用接口", calls]],
        [2.6, 13.4],
        font_size=8.8,
        center_cols=[0],
    )
    add_body(doc, "处理逻辑：", indent=False)
    add_code_block(doc, pseudo)
    if extra:
        kind_extra = extra[0]
        if kind_extra == "decision":
            _, caption, headers, rows, widths = extra
            add_caption(doc, 5, caption)
            add_table(doc, headers, rows, widths, font_size=8.2, center_cols=[0])
        elif kind_extra == "body":
            add_body(doc, extra[1])
    add_body(doc, "出错处理：", indent=False)
    for err in errors:
        add_bullet(doc, err, size=10.5)
    MODULE_TABLE.append([mid, name, kind])


module_section(
    1, "M0", "行程规划总控", "控制模块（核心）",
    "按阶段调度 M1 输入候选、M2 行程编排、M3 路线费用、M4 结果输出和 M5 版本事务；对冲突、外部失败和空结果做统一出口。",
    "F1 出行条件、F13 版本操作请求、各阶段状态",
    "F7 行程结果、F9 版本记录、状态/错误响应",
    "trips、plan_versions（读/写摘要）",
    "plan_trip、build_costs、trip_response、version_detail",
    [
        "开始",
        "  接收请求；校验 trip 存在且 city 与 Trip 一致",
        "  若请求带 base_plan_id：由 M5.1 校验归属和日期/天数",
        "  M1：校验条件、检索候选、按开放/票价筛选",
        "  M2：逐日分配、排序、时间编排、硬约束校验",
        "  若 pin_conflicts 非空：返回 409，不进入保存",
        "  M3：相邻景点路线/天气、四类费用与预算差额",
        "  M4：组装逐日结果、静态图、状态与未知项",
        "  M5：分配版本号，保存 request/plan/data 快照",
        "  返回 PlanDetail（201）",
        "结束",
    ],
    ["城市与 Trip 不一致 → 409，不生成版本", "指定景点冲突 → 409，附冲突列表", "高德未配置/失败 → 标记 unknown/failed，不伪造数据", "未捕获异常 → 500，记录日志并返回通用提示"],
    figure=ASSETS / "flow_m0.png",
)

module_section(
    2, "M1", "输入与候选控制", "控制模块（核心）",
    "统一组织条件校验、候选检索、开放/票价筛选和数据维护入口，向 M2 提供带状态的候选集，避免主链路直接访问存储或解析原始数据。",
    "F1 出行条件、D1 城市/POI/票价/开放时间",
    "F3 候选集、校验错误、维护结果",
    "cities、pois、opening_hours、tickets",
    "candidates_for_city、is_closed_on、visit_window",
    [
        "接收 M0 的请求",
        "调用 M1.1 校验字段与跨字段约束；失败则汇总错误返回",
        "调用 M1.2 按城市读取 POI 并组装候选",
        "调用 M1.3 按日期过滤明确闭馆，保留未知并标注",
        "若为数据维护任务：转 M1.4，经 M1.5 写入",
        "把候选和状态交给 M2",
    ],
    ["字段错误 → 422，一次汇总", "城市不存在 → 404", "候选为空 → M1.2 返回空，由 M0 输出 empty/404", "数据维护冲突 → 保留原记录并返回冲突清单"],
)

module_section(
    3, "M1.1", "条件校验", "核心功能",
    "对请求做字段级和跨字段校验，生成后续模块可直接消费的“已校验条件快照”，并校验指定/排除/基础版本约束。",
    "原始请求 JSON（城市、日期、天数、人数、预算、兴趣、节奏、交通偏好、时间窗、条目上限、步行上限、餐宿参数、指定/排除、base_plan_id）",
    "F2 已校验条件；字段级错误列表；规范化后的指定/排除集合",
    "trips（校验城市一致性）、plan_versions（校验 base_plan_id）",
    "Pydantic 模型校验、M5.1 版本归属校验",
    [
        "读取 city、start_date、days、adults、children、budget_total",
        "校验 days 在 1..30；adults>=1；children>=0；budget_total>=0",
        "校验 interests 每项 0..100；pace 0..100；max_daily_items 1..20",
        "校验 daily_end > daily_start；max_walk_km>0 或 null",
        "规范化 pinned_by_day：剔除空列表；每天去重；天数在 1..days",
        "校验同一 POI 不被指定到多天；指定与排除不重叠",
        "校验每天指定数 <= max_daily_items",
        "若 base_plan_id 存在：校验属于本 trip，且 start_date/days 与请求一致",
        "生成已校验条件快照；失败则一次性汇总字段错误",
    ],
    ["字段/范围错误 → TM-1001，HTTP 422", "指定与排除重叠、跨天重复、指定超上限 → TM-1001，HTTP 422", "base 版本不存在 → TM-1004，HTTP 404", "base 条件不一致 → TM-1005，HTTP 409"],
    extra=("decision", "指定/排除约束校验判定表", ["条件", "规则", "结果", "错误码"], [
        ["天数 < 1 或 > 30", "拒绝", "参数错误", "TM-1001"],
        ["同一 POI 出现在两个日期", "拒绝", "参数错误", "TM-1001"],
        ["同一 POI 同时在指定和排除", "拒绝", "参数错误", "TM-1001"],
        ["某天指定数 > max_daily_items", "拒绝", "参数错误", "TM-1001"],
        ["base_plan_id 不属于当前 trip", "拒绝", "基础版本不存在", "TM-1004"],
        ["base 的日期/天数与请求不同", "拒绝", "条件不一致", "TM-1005"],
        ["以上均不触发", "通过", "生成已校验条件", "—"],
    ], [5.0, 3.6, 4.0, 3.4]),
)

module_section(
    4, "M1.2", "候选检索", "核心功能",
    "按城市从数据库读取景点，连同坐标、开放时间和票价记录组装为 PlanningCandidate，作为后续筛选和排程的候选来源。",
    "城市名、limit（默认 200）",
    "PlanningCandidate 列表（含坐标、兴趣标签、游玩时长、开放窗口、票价状态）",
    "cities、pois、opening_hours、tickets",
    "resolve_city、load_candidates、build_candidate",
    [
        "按城市名精确匹配 City；不存在则抛 CityNotFoundError",
        "按 city_id 查询 POI，同时取 ST_Y/ST_X 作为纬经度",
        "selectinload 预加载 opening_hours 和 tickets，避免逐条查询",
        "按 POI.id 排序，最多 200 条",
        "把每条 POI 映射为 PlanningCandidate：类别、标签、时长、票价、开放窗口、坐标",
        "返回候选列表；空列表不抛异常，由上层判断",
    ],
    ["城市不存在 → TM-1002，HTTP 404", "POI 无坐标 → 坐标字段 null，步行为 unknown", "无开放时间 → opening_windows 为空，视为未知不排除", "无票价 → ticket_status=unknown，不按 0 元"],
)

module_section(
    5, "M1.3", "开放与票价筛选", "核心功能",
    "按出行日期过滤明确闭馆的景点，保留开放时间未知的景点并标注；整理门票状态与单价，供排程和费用使用。",
    "候选列表、出行日期",
    "可排候选集 F3、淘汰原因、开放/票价状态",
    "pois、opening_hours、tickets",
    "is_closed_on、visit_window、ticket_info",
    [
        "对每个候选取当天星期键（mon..sun）",
        "查找 opening_hours：is_closed=True → 淘汰并记原因",
        "有 open/close 时间 → 生成 VisitWindow(known=True)",
        "无记录或时间缺失 → VisitWindow(known=False)，保留",
        "读取 tickets：confirmed/estimated 得到单价与票种；无记录 → unknown",
        "输出候选集与每条的状态标记，不修改数据库",
    ],
    ["明确闭馆 → 不排入，记录 closed_on_date", "开放时间未知 → 放行并标 opening_status=unknown", "票价未知 → ticket_status=unknown，不按免费处理", "票价存在但币种非 CNY → 费用模块标 unknown"],
    extra=("decision", "开放时间三态判定", ["数据表现", "判定", "排程处理", "标注"], [
        ["有窗口且 is_closed=True", "闭馆", "不排入", "closed_on_date"],
        ["有 open/close 时间", "已知开放", "访问须落在窗口内", "opening_status=confirmed/estimated"],
        ["无窗口/该日无记录/起止为空", "未知", "放行", "opening_status=unknown"],
    ], [5.0, 3.2, 4.4, 3.4]),
)

module_section(
    6, "M1.4", "基础数据维护", "外围功能（代表性设计）",
    "面向数据维护人员，校验城市、POI、坐标、票价、开放时间、来源和核验日期，形成可重复执行的种子/更新入口。普通旅行者界面不直接调用。",
    "维护录入/导入数据（城市、POI、坐标、票价、开放时间、来源 URL、核验日期）",
    "更新结果、冲突/异常清单、待确认项",
    "cities、pois、opening_hours、tickets",
    "seed_city_data、fetch_city_pois、人工核验数据文件",
    [
        "读取城市/POI/票价/开放时间数据文件",
        "校验必填：名称、城市、坐标、来源、核验日期",
        "坐标必须是 GCJ-02 且能转换为库内 WGS84",
        "按名称+城市幂等匹配；存在则更新，不存在则插入",
        "票价必须有 status 和 ticket_type；未知保留 null，不填 0",
        "开放时间保留原文、来源和核验日期",
        "输出新增/更新/冲突数量；失败整体回滚",
    ],
    ["必填缺失 → 拒绝该条并列入异常清单", "坐标非法 → 跳过并记录", "同名多条 → 保留 id 最小并记录冲突", "票价未知 → 不写 0，保留 unknown"],
    extra=("body", "本模块为外围辅助模块，按代表性设计展开：完整实现由 scripts/seed_city_data.py 等脚本承担，旅行者主流程不依赖运行时维护界面。"),
)

module_section(
    7, "M1.5", "基础数据访问", "数据存取（核心）",
    "统一封装 D1 的读操作，向 M1.2/M1.3/M1.4 提供 POI、开放时间、票价记录，隔离 SQLAlchemy/PostGIS 细节。",
    "查询条件（城市、POI、日期）",
    "结构化记录、影响行数/状态",
    "cities、pois、opening_hours、tickets",
    "get_db、select、selectinload、commit/rollback",
    [
        "由依赖注入取得 Session",
        "按 city 精确匹配；按 poi_id 批量取开放时间/票价",
        "只读查询不开启写事务；种子写入使用单事务",
        "异常时 rollback，关闭 Session",
        "返回 ORM 对象/字段，不返回原始 SQL 行",
    ],
    ["数据库连接失败 → 500，记录日志", "写入冲突 → rollback，保留原数据", "查询为空 → 返回空列表，不抛异常"],
)

module_section(
    8, "M2", "行程编排控制", "控制模块（核心）",
    "把候选集按天分配，控制每日条目上限、跨日去重、未来指定预留和稳定偏好，输出逐日草案给 M3。",
    "F3 候选集、天数、每日约束、指定/排除、上一版映射",
    "F4 初步逐日行程、违规/未知说明、冲突列表",
    "无直接写表；读取候选内存对象",
    "generate_day_plan、plan_trip",
    [
        "计算每日参考预算 = 总预算 / 天数（预算>0 时）",
        "规范化指定：只保留 1..days 的非空列表",
        "逐日循环 offset=0..days-1",
        "  当天指定集合 = pins[offset+1]",
        "  未来指定集合 = 所有 day>offset+1 的 POI；从当天候选剔除",
        "  已安排集合 scheduled 中的 POI 不再进入当天",
        "  计算当天稳定偏好集合：上一版就在这一天的 POI",
        "  调 generate_day_plan；更新 scheduled",
        "  检查当天每个指定是否排入；未排入生成 PinConflict",
        "汇总逐日状态、费用、天气已知；返回 TripPlan",
    ],
    ["候选不足 → 当天可为空，整趟 partial/empty", "指定冲突 → 记入 pin_conflicts，由 M0 返回 409", "路线失败 → leg failed，walk_constraint=unknown"],
)

module_section(
    9, "M2.1", "候选池整理", "核心功能",
    "按兴趣、费用、可信度、天气计算候选总分；指定景点绝对优先，上一版同天景点加 0.04 稳定分；同分保持原始候选顺序。",
    "候选列表、偏好、天气适宜性、指定/稳定集合",
    "排序后的候选池、排除清单",
    "无",
    "rank_candidates、score_candidate",
    [
        "interest_score = Σ(兴趣权重 × 标签权重)，上限 1",
        "cost_score = 1/(1+estimated_cost/日预算)；预算<=0 时记 1",
        "confidence_score = clamp(confidence,0,1)",
        "weather_score：不敏感=1；未知=0.5；适宜=1；不适宜=0",
        "total = 0.45×interest + 0.20×cost + 0.20×confidence + 0.15×weather",
        "排序键：(是否指定?0:1, -(total+稳定加分), 原始下标)",
        "冻结排序，交给 M2.2 逐日尝试",
    ],
    ["候选为空 → 返回空列表", "兴趣标签缺失 → 该项 0 分", "天气未知 → 0.5 中性分，不声称已优化"],
)

module_section(
    10, "M2.2", "逐日分配", "核心功能",
    "按天从候选池取未安排景点，受每日条目上限、跨日去重、未来指定预留约束；指定景点优先尝试，其余按评分补位。",
    "候选池、天数、max_daily_items、指定/未来指定、已安排集合",
    "逐日候选分组（或当天直接排程的候选序列）",
    "无",
    "generate_day_plan",
    [
        "day_index 从 1 到 days",
        "remaining = 候选 - scheduled - future_pins",
        "pinned_today = pins[day_index]",
        "把 pinned_today 放在候选序列最前（仍按评分相对顺序）",
        "调用当天排程；把实际排入的 POI 加入 scheduled",
        "未排入的指定记录冲突，不静默忽略",
        "继续下一天；候选不足时允许空天",
    ],
    ["未来指定被更早日期抢占 → 不会发生（预留）", "指定未排入 → PinConflict", "候选耗尽 → 后续天为空，状态 partial"],
)

module_section(
    11, "M2.3", "顺序与时间编排", "核心功能",
    "在每日时间窗内按顺序尝试候选，计算路线耗时、游览时长、用餐顺延和缓冲，形成带时间的条目和路段。",
    "当天候选序列、日期、偏好、路线提供者、天气、指定集合",
    "DayPlan（items、legs、weather、walk_km、walk_constraint、meals）",
    "无；路线由 M3.1 提供",
    "build_transport_options、_fit_visit、_shift_out_of_meals",
    [
        "current = 当天 daily_start；day_end = daily_end",
        "生成午餐 12:00–14:00、晚餐 18:00–19:30 时间块",
        "按排序取下一个候选",
        "  若闭馆或已达 max_daily_items：跳过/结束",
        "  若有前一个景点：查步行/公交/驾车/骑行候选",
        "  选择第一条满足时间、步行上限的交通方式",
        "  到达后按开放时间调整开始；与用餐重叠则顺延",
        "  若结束超过关闭时间或 day_end：换下一个候选",
        "  写入 item/leg；累计步行与费用；current=结束+30/10 分钟",
        "所有候选尝试完，返回 DayPlan",
    ],
    ["所有交通方式失败 → 用 15 分钟回退耗时并标 failed/is_estimate", "无路线提供者 → 不生成 leg，walk_unknown=True", "当天放不下 → 该候选跳过，不硬塞"],
)

module_section(
    12, "M2.4", "约束校验与调整", "核心功能",
    "检查开放时间、每日时间窗、用餐顺延、步行上限、每日条目上限、跨日去重和指定景点，违规时换候选或记冲突；不做评分补偿。",
    "逐日草案、硬约束、指定集合",
    "F4 调整后行程、违规原因、部分/空状态、PinConflict 列表",
    "无",
    "is_closed_on、visit_window、day_fit_reason、generate_day_plan",
    [
        "对每个候选依次检查：",
        "  1) 当天是否明确闭馆？是 → 记 closed_on_date",
        "  2) 开放窗口与每日时间窗是否有交集？否 → outside_daily_window",
        "  3) 游览时长+用餐顺延是否放得下？否 → too_long_for_window/does_not_fit_day",
        "  4) 累计步行是否超 max_walk_km？是 → 换下一个候选",
        "  5) 当天条目数是否达上限？是 → 结束当天",
        "  6) 以上通过 → 接受并写入 items/legs",
        "当天结束后：逐个检查指定景点是否排入",
        "  未排入 → 生成 PinConflict(reason_code, reason)",
        "返回当天可行行程；冲突交 M0 转 409",
    ],
    ["指定闭馆 → TM-2102", "开放窗口不交叠 → TM-2103", "时长超窗 → TM-2104", "用餐顺延放不下 → TM-2105", "名额/步行/时间冲突 → TM-2106", "冲突时整单不保存版本，旧版本保持可读"],
    extra=("decision", "指定景点冲突原因判定", ["判定顺序", "条件", "reason_code", "用户提示"], [
        ["1", "POI 不在城市候选库", "not_in_city", "该景点不在当前城市候选库"],
        ["2", "当天明确闭馆", "closed_on_date", "该景点当天闭馆"],
        ["3", "开放窗口与每日时间窗不重叠", "outside_daily_window", "开放时间与出行时间窗不重叠"],
        ["4", "游玩时长超过每日可用时间", "too_long_for_window", "游玩时长超过每日可用时间"],
        ["5", "叠加用餐顺延后放不下", "does_not_fit_day", "叠加用餐时间后当天放不下"],
        ["6", "与同日其他景点争时间/步行/名额失败", "no_room", "与当天其他景点冲突"],
    ], [2.2, 6.6, 4.0, 3.2]),
    figure=ASSETS / "flow_m24.png",
)

module_section(
    13, "M3", "路线与费用控制", "控制模块（核心）",
    "对相邻景点获取真实路线和天气，计算四类费用与预算差额；统一处理外部失败、缓存和状态，向 M4 输出完整方案。",
    "F4 行程、人数/预算参数、日期",
    "F6 完整方案的费用/路线/天气、状态",
    "无直接写表；外部数据由 M3.1/M3.3 获取",
    "build_transport_options、weather_for_dates、build_costs",
    [
        "对每天相邻 item 调 M3.1 取路线；按日期取天气",
        "路线结果写回 DayPlan.legs；累积步行",
        "调 M3.2 计算四类费用与预算差额",
        "调 M4.3 需要的状态字段在 M4 统一标注",
        "返回带路线/天气/费用的完整方案",
    ],
    ["路线失败 → 标 failed，不伪造距离", "天气未知 → 中性评分，备注", "费用未知 → 金额 null，预算不完整"],
)

module_section(
    14, "M3.1", "路线天气获取", "核心功能",
    "按相邻景点和日期请求真实路线与近 4 天天气，记录方式、距离、耗时、费用、来源和失败状态；不用直线距离替代。",
    "相邻景点对、交通偏好、日期、城市",
    "RouteLeg 列表、WeatherDay 映射、状态",
    "无；外部服务经 M3.3",
    "CachedAmapProvider.route、weather_by_date、build_transport_options",
    [
        "对每对相邻景点：生成步行/公交/驾车/骑行候选",
        "公交请求 strategy=0（最快捷），只取耗时最短的备选",
        "按时间、费用、步行、天气、偏好评分，选择可行方式",
        "路线失败：status=failed，distance/duration=null",
        "所有方式失败：回退 15 分钟，标 is_estimate/fallback_duration_s",
        "按城市 adcode 取预报；只保留请求日期命中的记录",
        "返回路线/天气和状态，不向上抛外部异常",
    ],
    ["超时/HTTP 错误 → failed，距离/耗时 null", "无 Key/adcode → 空结果，上层标 unknown", "公交无覆盖 → 换方式，不强行回退", "天气超范围 → 该日无 WeatherDay"],
)

module_section(
    15, "M3.2", "费用核算", "核心功能",
    "按成人/儿童人数计算门票，累计市内交通、餐饮、住宿，汇总已确认/估算总额、预算差额和未知项。",
    "整趟方案、请求（人数、预算、餐宿参数、房间/晚数）、城市",
    "CostBreakdown、budget_difference、budget_complete、unknown_items",
    "无；票价来自候选/plan_json",
    "build_costs",
    [
        "门票：成人单价×成人数 + 儿童单价×儿童数；无儿童票按成人价估算并标注",
        "门票状态：confirmed/estimated/partial/unknown；unknown 金额不计入总额",
        "市内交通：步行 0；公交/地铁按人；出租车/自驾按车；估算标 estimated",
        "餐饮：人数×天数×人均日预算；用户覆盖优先",
        "住宿：房间数×晚数×每间每晚预算；用户覆盖优先",
        "total_estimated = 门票已确认/估算 + 交通 + 餐饮 + 住宿",
        "budget_difference = budget - total_estimated（预算>0）",
        "unknown_items 列出所有金额未知项；budget_complete = unknown_items 为空",
    ],
    ["票价 unknown → 金额 null，计入 unknown_items，不按 0", "预算=0 → 差额 0，标未设置，不误报超支", "某项未知 → budget_complete=false，差额说明“至少”", "费用为估算 → 标 estimated，不声称已确认"],
    extra=("decision", "费用状态判定", ["费用类别", "已确认", "估算", "未知"], [
        ["门票", "官方票价且票种匹配", "季节价/儿童票缺失按成人价", "无 Ticket 记录"],
        ["市内交通", "—", "公交/打车/骑行参考价", "无可靠计价"],
        ["餐饮", "—", "人数×天数×参考值", "无参考值且用户未填"],
        ["住宿", "RollingGo quoted（实时价）", "城市参考价", "无报价且无参考值"],
    ], [3.2, 4.8, 4.8, 3.2]),
)

module_section(
    16, "M3.3", "外部服务适配", "核心功能",
    "隔离高德 Web 服务的协议、参数、鉴权、超时和错误码，向上返回领域对象/状态；隔离 RollingGo 的酒店查价。",
    "路线/天气/静态图/酒店请求",
    "领域结果、failed/unknown 状态",
    "无",
    "AmapClient、RollingGoHotelClient",
    [
        "按 mode 选择 mock/cache/live",
        "组装高德参数（Key、坐标、方式、城市）；Key 只在后端",
        "httpx.Client(timeout=15s, trust_env=False)，避免代理环境变量污染",
        "解析 status/info/route/transit/forecast；字段缺失返回失败",
        "失败统一转 failed/unknown，不向上抛原始异常",
        "RollingGo 只调 search/detail，不下单/支付",
    ],
    ["网络超时 → failed/unknown", "高德返回非 1 → failed，不伪造", "Key 缺失 → 503 或 unknown", "解析异常 → failed，记录错误摘要"],
)

module_section(
    17, "M3.4", "缓存管理", "核心功能",
    "按请求键管理路线/天气/餐厅/酒店/静态图缓存和 TTL；cache 模式跨请求复用，live 模式绕过；避免一次规划打满 QPS。",
    "请求键、TTL、模式",
    "缓存结果/未命中信号、静态图字节",
    "进程内内存；无数据库表",
    "CachedAmapProvider、_MAP_CACHE",
    [
        "路线键：起点、终点、方式、城市；TTL 24h",
        "天气键：adcode；TTL 30min",
        "餐厅/酒店键：坐标、半径、排序等；TTL 6h",
        "cache 模式先查全局缓存；未命中调外部并写回",
        "live 模式跳过全局缓存，仅保留请求级缓存",
        "静态图按 (plan_id, day_index) 缓存；满 128 清空",
        "并发用锁保护；过期项在访问时删除",
    ],
    ["缓存未命中 → 调外部，失败不写缓存", "缓存满 → 清空后重存", "Key 缺失 → 不使用缓存，直接降级", "缓存值不可序列化/损坏 → 视为未命中"],
)

module_section(
    18, "M4", "结果输出控制", "控制模块（核心）",
    "把完整方案组装为逐日结果，生成静态顺序图，统一标注 confirmed/estimated/unknown/failed，向旅行者输出 F7。",
    "F6 完整方案、费用、状态",
    "F7 行程结果、静态图/降级列表、状态标签",
    "无直接写表",
    "trip_response、plan_day_map、status 标注",
    [
        "按日组织 items/legs/weather/meals/walk",
        "为每个 item 填 order（1 起）",
        "组装 costs、budget_difference、unknown_items",
        "为每天生成静态图 URL（或 failed）",
        "统一状态：opening/ticket/route/weather/cost/map",
        "输出 notes 与 data_snapshot",
    ],
    ["静态图失败 → map.status=failed，方案仍可用", "部分日期为空 → status=partial", "费用未知 → 保留 null 并标注"],
)

module_section(
    19, "M4.1", "结果组装", "核心功能",
    "按日组织景点、时间、路线、天气、费用、来源和未知项，形成页面/接口可直接消费的结构。",
    "F6 完整方案、费用拆分",
    "结构化 PlanDetail（days/items/legs/costs/notes）",
    "无",
    "trip_response、version_detail",
    [
        "遍历 DayPlan，生成 DayPlanResponse",
        "items 按顺序编号 order=1..n",
        "legs 与相邻 items 对应，保留 segments",
        "weather 有则 known，否则 unknown",
        "汇总 total_estimated_cost、budget_difference、over_budget",
        "附加 notes、source、data_snapshot、request_snapshot",
    ],
    ["字段缺失 → 用 null/unknown，不填 0", "版本快照旧字段缺失 → 按 schema 默认值处理", "费用状态不一致 → 以 costs 为准并标注"],
)

module_section(
    20, "M4.2", "静态图生成", "外围功能（代表性设计）",
    "对每日有序景点生成 1→2→3 编号静态图；失败返回 map.status=failed 和顺序列表。作为外部工具型模块，重点说明坐标转换、投影、编号和失败降级。",
    "每日有序景点（WGS84 坐标）、尺寸、可选 zoom",
    "PNG 字节流或 StaticMapError",
    "无；外部底图经高德静态图",
    "wgs84_to_gcj02、build_static_map_params、draw_numbered_markers、fetch_static_map",
    [
        "把 WGS84 坐标逐点转 GCJ-02",
        "按点集包围盒计算 Web Mercator 中心",
        "按 512px 世界瓦片和 60px 边距，从 zoom 16 向下找能容纳全部点的 zoom",
        "请求无标注高德底图（尺寸 750×420）",
        "用 Pillow 按同一中心/zoom 投影，画编号 1..N",
        "按 (plan_id, day_index) 缓存 PNG；失败抛 StaticMapError",
        "前端 <img> 失败时降级为列表",
    ],
    ["无坐标 → 404/降级", "底图非 PNG/请求失败 → 502", "绘制异常 → 502，不返回半张图", "zoom 口径错误会造成点位偏移，必须用 512 瓦片"],
    extra=("body", "本模块为外围工具型模块，按代表性设计展开。完整实现与回归测试见 app/services/static_map.py 和 tests/test_static_map.py；界面不接触高德 Key。"),
)

module_section(
    21, "M4.3", "状态与未知项标注", "核心功能",
    "统一生成 source/status/reason 标签，汇总未知项和影响范围，避免把失败写成 0 或成功。",
    "各阶段结果/状态",
    "状态标签、unknown_items、部分结果说明",
    "无",
    "planning_notes、costs.unknown_items、weather/route status",
    [
        "opening：confirmed/estimated/unknown",
        "ticket：confirmed/estimated/partial/unknown",
        "route：ok/failed/mock",
        "weather：known/unknown",
        "cost：confirmed/quoted/estimated/partial/unknown",
        "map：ready/failed",
        "汇总 notes：天气未知、路线失败、步行无法校验、预算不完整",
        "输出 unknown_items 和 budget_complete",
    ],
    ["未知 → 明确写“待核/未知”，不写 0", "失败 → 写原因和影响范围", "部分结果 → status=partial，不假装完整"],
    extra=("decision", "状态口径对照", ["维度", "取值", "含义", "页面文案"], [
        ["门票", "confirmed/estimated/partial/unknown", "已核/估算/部分/未知", "已核/估算/待核"],
        ["路线", "ok/failed/mock", "成功/失败/模拟", "距离未知/回退估算"],
        ["天气", "known/unknown", "有预报/无预报", "天气未知"],
        ["地图", "ready/failed", "可用/失败", "静态图暂不可用"],
        ["费用", "confirmed/quoted/estimated/partial/unknown", "确认/实时/估算/部分/未知", "待核/不完整"],
    ], [2.6, 6.2, 4.6, 2.6]),
)

module_section(
    22, "M5", "版本事务调度", "控制模块（核心）",
    "接收保存/查看/重新生成/调整请求，鉴别事务类型并分派；保存与查询经版本数据访问，重生成回到 M0。",
    "F8 待保存方案、F13 版本操作请求",
    "版本记录、历史版本、重新规划请求",
    "plan_versions",
    "save_plan_version、version_detail、next_version_no",
    [
        "解析操作类型：保存/查看/重新生成/调整",
        "校验版本号/归属/条件；非法则 404/409",
        "保存：分配 version_no，写快照",
        "查看：读版本列表/完整方案/选择",
        "重新生成：把修改条件交回 M0，旧版本保留",
        "返回版本记录或新方案",
    ],
    ["版本不存在 → 404", "版本号冲突 → 回滚并重试/409", "调整条件不一致 → 409", "保存失败 → 不产生半成品"],
)

module_section(
    23, "M5.1", "事务鉴别", "核心功能",
    "解析操作类型（保存/查看/重新生成/基于已有版本调整）、版本号和条件，校验请求完整性，选择对应事务路径。",
    "F13 版本操作请求（操作类型、版本号、条件、指定/排除、base_plan_id）",
    "事务类型、目标版本、规范化参数或错误",
    "plan_versions、trips",
    "validate_plan_request、_get_trip、version 查询",
    [
        "读取操作类型；未知类型 → 参数错误",
        "若带 base_plan_id：查版本，校验 trip 归属",
        "校验 base 的 start_date/days 与请求一致",
        "若为调整：规范化 pinned_by_day/excluded_poi_ids",
        "选择调用 M5.2 保存、M5.3 查询或 M5.4 重新生成",
        "把规范化参数交给对应模块",
    ],
    ["版本不存在/不属于本 trip → TM-5001，404", "base 条件不一致 → TM-1005，409", "操作类型缺失 → TM-1001，422", "非法版本号 → TM-1001，422"],
    figure=ASSETS / "flow_m51.png",
)

module_section(
    24, "M5.2", "版本保存", "数据存取（核心）",
    "为当前方案分配唯一版本号，保存条件快照、结果快照和数据快照，保证旧版本不被覆盖。",
    "F8 待保存方案、请求快照、数据快照",
    "F9 版本记录、版本号/保存状态",
    "plan_versions、trips",
    "next_version_no、PlanVersion、version_detail",
    [
        "对 Trip 行加锁，串行分配版本号",
        "version_no = max(version_no)+1",
        "写入 status、start_date、天数、人数、预算、费用摘要",
        "request_json = 完整请求（含 rooms/nights/指定/排除/base_plan_id）",
        "plan_json = 完整响应快照（只读）",
        "data_snapshot = 规划器版本、天气/路线来源",
        "selection_json 初始为空",
        "commit；唯一约束冲突则回滚重试或报错",
    ],
    ["同一 Trip 并发 → 唯一约束兜底", "保存失败 → rollback，不产生半成品", "旧版本已存在 → 只追加，不更新", "快照序列化失败 → 回滚并记录"],
)

module_section(
    25, "M5.3", "版本查询", "数据存取（核心）",
    "列出/读取历史版本及条件快照，支持按版本号查看完整方案、餐宿选择和费用摘要。",
    "版本号/查询条件",
    "F10 历史版本、版本列表、未找到状态",
    "plan_versions",
    "version_summary、version_detail、get_plan_selections",
    [
        "按 trip_id 查版本，按 version_no 升序",
        "生成摘要：版本号、状态、日期、人数、费用、生成时间",
        "读取单版本：plan_json + selection_json 覆盖费用",
        "读取选择：只返回 meals/stay，忽略 costs/totals",
        "不存在 → 404；无版本 → 空列表",
    ],
    ["版本不存在 → TM-5001，404", "plan_json 旧字段缺失 → 默认值", "选择为空 → meals=[], stay=null"],
)

module_section(
    26, "M5.4", "重新生成调度", "核心功能",
    "把修改后的条件交给 M0 发起新一轮规划，旧版本保留；用于“改条件后重新生成”和“指定/排除后重生成”。",
    "修改后的条件、原版本号、指定/排除",
    "新规划请求/新版本结果",
    "plan_versions",
    "plan_trip、create_plan_version",
    [
        "读取当前版本/表单条件",
        "合并新的指定/排除；校验与 base 一致",
        "调用 M0 重新规划（循环调用）",
        "成功后保存为新版本；旧版本不变",
        "若冲突 → 409，不保存，返回冲突列表",
        "返回新版本详情",
    ],
    ["冲突 → 409，不保存", "base 条件不一致 → 409", "外部失败 → 降级标 unknown，仍可保存", "重复提交 → 前端防抖 + 版本唯一约束"],
)

module_section(
    27, "M5.5", "版本数据访问", "数据存取（核心）",
    "统一封装 D2 的版本读写，隔离存储细节，向保存/查询提供事务边界。",
    "版本记录/查询键",
    "持久化结果、版本记录/未找到",
    "plan_versions",
    "SQLAlchemy Session、select、commit/rollback",
    [
        "按 id/trip_id 查询 PlanVersion",
        "写入/更新 selection_json",
        "事务边界：单次保存/重算一个事务",
        "异常 rollback；成功后 refresh",
        "不把 ORM 对象直接返回给 API 层，统一转 schema",
    ],
    ["连接失败 → 500，记录日志", "写入失败 → rollback", "查询为空 → None/空列表，由上层转 404"],
)

add_heading(doc, "5.28 模块覆盖汇总", 2)
add_body(doc, "本节不是新增模块，只对第 5 章的覆盖情况做汇总，便于编码分工和评审核对。27 个模块全部有设计说明；其中 25 个完整设计，M1.4、M4.2 按代表性设计。")
add_caption(doc, 5, "模块分组与设计覆盖汇总")
add_table(
    doc,
    ["分组", "模块", "数量", "主要数据/接口", "设计深度"],
    [
        ["总控", "M0", "1", "trips、plan_versions", "完整"],
        ["输入与候选", "M1、M1.1～M1.5", "6", "cities、pois、opening_hours、tickets", "完整；M1.4 代表性"],
        ["行程编排", "M2、M2.1～M2.4", "5", "候选/逐日草案（内存）", "完整"],
        ["路线与费用", "M3、M3.1～M3.4", "5", "高德/天气、四类费用", "完整"],
        ["结果输出", "M4、M4.1～M4.3", "4", "plan_json、静态图", "完整；M4.2 代表性"],
        ["版本事务", "M5、M5.1～M5.5", "6", "plan_versions、selection_json", "完整"],
        ["合计", "27 个模块", "27", "—", "25 完整 + 2 代表性"],
    ],
    [3.0, 5.0, 1.8, 4.0, 2.2],
    font_size=8.6,
    center_cols=[0, 2, 4],
)

# ---------------------------------------------------------------------------
# 6 出错处理与可靠性
# ---------------------------------------------------------------------------
add_heading(doc, "6 出错处理与可靠性设计", 1)
add_heading(doc, "6.1 出错分类与处理策略", 2)
add_body(doc, "错误分为输入错误、业务约束冲突、外部服务失败、数据缺失和系统故障五类。输入错误和约束冲突在进入昂贵的外部调用前拦截；外部失败一律降级为显式状态，不允许用猜测值继续。")
add_caption(doc, 6, "错误分类与处理策略")
add_table(
    doc,
    ["类别", "典型场景", "检测/处理", "用户可见结果"],
    [
        ["输入错误", "城市为空、日期倒置、天数越界、人数非法、指定重复", "M1.1 字段/跨字段校验，一次汇总", "422 + 字段级错误"],
        ["业务冲突", "指定景点闭馆/放不下、城市与 Trip 不一致、base 条件不一致", "M1.1/M2.4/M5.1 返回 409 + 冲突列表", "不保存版本，旧版本保留"],
        ["外部失败", "高德超时、无 Key、静态图失败、RollingGo 失败", "M3.3/M4.2 转 failed/unknown", "距离未知/地图降级/房价待核"],
        ["数据缺失", "无开放时间、无票价、无天气、无坐标", "M1.3/M3.1/M4.3 标 unknown", "待核/未知，不按 0"],
        ["系统故障", "数据库连接失败、未捕获异常", "M0 兜底 500，记录日志", "通用错误提示，不暴露内部"],
    ],
    [2.6, 6.2, 4.4, 3.2],
    font_size=8.6,
    center_cols=[0],
)

add_heading(doc, "6.2 输入校验与边界处理", 2)
add_body(doc, "关键输入的校验规则如下。校验在 M1.1 统一执行，界面层做同样的前置校验以尽早反馈，但服务端校验不可省略。")
add_caption(doc, 6, "关键输入校验规则")
add_table(
    doc,
    ["字段", "规则", "边界/异常处理"],
    [
        ["city", "非空，必须匹配 Trip 目的地", "不支持的城市 404；大小写/空格先 trim"],
        ["start_date + days", "days 1～30；日期连续", "过去日期允许但天气/房价可能 unknown；越界 422"],
        ["adults/children", "adults≥1；children≥0", "0 成人 422；人数用于门票/餐饮/房间"],
        ["budget_total", "≥0；0 表示未设置", "未设置不计算差额，不误报超支"],
        ["interests", "每项 0～100", "越界 422；进入规划器归一化 0～1"],
        ["pace", "0～100", "映射每日条目上限 2/3/4 与缓冲"],
        ["daily_start/daily_end", "HH:MM；end>start", "相等/倒置 422"],
        ["max_daily_items", "1～20", "越界 422；指定数不得超过它"],
        ["max_walk_km", ">0 或 null", "null 表示不限制；路线未知时标 unknown"],
        ["pinned_by_day", "天数 1..days；每天去重；不跨天重复；与排除不重叠", "违反 422；未知 POI 在 M2.4 报冲突"],
        ["base_plan_id", "属于当前 trip；日期/天数一致", "不存在 404；条件不一致 409"],
        ["q（搜索）", "1～50 字符", "空/超长 422；只用于餐厅/酒店搜索"],
    ],
    [3.2, 7.8, 5.0],
    font_size=8.4,
    center_cols=[0],
)

add_heading(doc, "6.3 降级与可靠性设计", 2)
for text in [
    "外部服务降级：路线失败标 failed、距离/耗时 null；天气未知按中性评分；静态图失败返回 502，前端用列表兜底；酒店无报价保持 null。",
    "缓存与限流：cache 模式跨请求复用路线/天气/酒店数据；请求级缓存避免同一次规划重复调用；0.05 s 最小调用间隔降低 QPS 压力。",
    "事务与版本：保存方案与重算费用使用单事务；版本号唯一约束兜底并发；旧版本只读，不因重新生成被覆盖。",
    "幂等与重复提交：前端按钮禁用 + 防抖；后端唯一约束；冲突请求不写半成品。",
    "数据可追溯：request_json、plan_json、data_snapshot、selection_json 四类快照分别记录条件、结果、来源和选择；旧版本可解释。",
    "安全：高德 Key 只在后端；前端不接触；日志不打印 Key、完整请求体和个人信息。",
]:
    add_bullet(doc, text)

# ---------------------------------------------------------------------------
# 7 评审记录
# ---------------------------------------------------------------------------
add_heading(doc, "7 详细设计评审记录", 1)
add_heading(doc, "7.1 小组讨论与评审过程", 2)
add_body(doc, "小组于 2026 年 12 月 7—8 日完成详细设计初稿和两次集中评审：第一次核对模块清单、数据库表和数据字典；第二次按“换人不问人”抽查 M2.4、M5.1，并统一接口/错误码口径。")
add_caption(doc, 7, "小组讨论记录")
add_table(
    doc,
    ["时间", "参加人员", "讨论主题", "结论"],
    [
        ["2026-12-07 09:00—10:30", "吴梓豪、杨诗哲、方伟明", "复核实验四结构图与模块表，确定详细设计范围", "27 个模块不增删；25 个完整设计，M1.4/M4.2 代表性设计"],
        ["2026-12-07 14:00—16:00", "吴梓豪、杨诗哲、方伟明", "数据库表与实验三数据字典对照", "确认 7 张主表；9 张遗留表只读；补充 F1～F13 对照"],
        ["2026-12-08 09:00—11:00", "吴梓豪、杨诗哲、方伟明", "逐模块处理逻辑与接口规约", "统一 M1.1/M2.4/M5.1 的指定/排除逻辑；错误码分段"],
        ["2026-12-08 14:00—15:30", "吴梓豪、杨诗哲、方伟明", "“换人不问人”抽查与一致性检查", "M2.4、M5.1 复述通过；补充 3 处异常分支和 2 处边界说明"],
    ],
    [3.8, 4.2, 5.0, 3.0],
    font_size=8.2,
    center_cols=[0],
)

add_heading(doc, "7.2 评审问题与修改", 2)
add_caption(doc, 7, "评审问题与修改记录")
add_table(
    doc,
    ["序号", "发现的问题", "修改情况", "负责人"],
    [
        ["1", "指定/排除景点在实验四结构图中没有单独模块", "明确作为 M1.1/M2.4/M5.1 内部逻辑，不新增模块，并在 2.3 记录", "吴梓豪"],
        ["2", "M1.1 只写了字段校验，缺少跨字段规则", "补充天数/人数/时间窗/指定重叠/每日上限/base 条件校验", "杨诗哲"],
        ["3", "M2.4 的冲突原因只有一句话", "细化为 6 个 reason_code，并与 409 响应、poi-options 统一", "方伟明"],
        ["4", "数据库表清单未区分主表与遗留表", "补充 3.1/3.2，明确 7 张主表、9 张只读遗留表", "杨诗哲"],
        ["5", "M4.2 只写“画编号”，没有投影口径", "补充 512px 世界瓦片、60px 边距、zoom 16→3、失败 502", "吴梓豪"],
        ["6", "费用状态和接口错误码不统一", "建立 TM-1xxx～TM-9xxx 分段，补齐 4.3 与 M4.3 对照", "方伟明"],
        ["7", "界面只写了结果页，没有校验和反馈", "补充 4.4 表 4-7，逐界面写输入校验、成功/失败反馈", "杨诗哲"],
    ],
    [1.5, 6.8, 5.8, 1.9],
    font_size=8.2,
    center_cols=[0, 3],
)

add_heading(doc, "7.3 “换人不问人”抽查记录", 2)
add_body(doc, "按任务说明第 5 项，随机请未参与该模块设计的组员只看文档复述处理流程；复述不依赖口头补充即为通过。")
add_caption(doc, 7, "模块复述抽查")
add_table(
    doc,
    ["模块", "抽查人", "复述要点", "结论/修改"],
    [
        ["M2.4 约束校验与调整", "杨诗哲（未参与该模块初稿）", "闭馆→时间窗→用餐顺延→步行→条目上限→指定检查；冲突不保存版本", "通过；补充“未来指定预留”说明"],
        ["M5.1 事务鉴别", "方伟明（未参与该模块初稿）", "保存/查看/重新生成/调整四类；base 校验；重生成回 M0", "通过；补充 base 条件不一致 409"],
        ["M3.2 费用核算", "吴梓豪（复核）", "门票人数计价、四类费用、unknown 不计 0、budget_complete", "通过；补充 quoted 状态"],
    ],
    [4.2, 4.4, 5.6, 1.8],
    font_size=8.2,
    center_cols=[3],
)

add_heading(doc, "7.4 一致性检查", 2)
add_caption(doc, 7, "结构图、模块表、接口与数据表一致性检查")
add_table(
    doc,
    ["检查项", "检查内容", "结果", "结论"],
    [
        ["模块编号", "第 5 章 27 节与实验四 M0～M5.5 一一对应", "27/27", "通过"],
        ["模块边界", "未新增/删除/合并模块；调用关系未变", "一致", "通过"],
        ["数据表", "7 张主表覆盖 F1～F13；遗留表标注只读", "覆盖", "通过"],
        ["接口", "REST 与内部接口均有参数/返回/错误", "覆盖", "通过"],
        ["错误码", "4.3 与各模块出错处理、M4.3 状态口径一致", "一致", "通过"],
        ["界面", "输入、按钮、成功/失败反馈均有说明", "覆盖", "通过"],
    ],
    [2.4, 7.2, 4.2, 2.2],
    font_size=8.4,
    center_cols=[2, 3],
)

add_heading(doc, "7.5 评审结论与修订记录", 2)
add_body(doc, "评审结论：详细设计覆盖实验四全部 27 个模块，核心加工和数据存取模块完整展开，M1.4、M4.2 按代表性设计并说明取舍；模块编号、接口、数据表三者口径一致；M2.4、M5.1 通过“换人不问人”抽查。文档可作为实验六编码和测试的依据。")
add_body(doc, "遗留事项：M1.4 的维护界面、M4.2 的更多视觉样式、部分遗留表的清理方案不在本次展开；如后续需求变更，先更新需求规格说明书和概要设计，再按变更流程修改本说明书。")
add_caption(doc, 7, "修订记录")
add_table(
    doc,
    ["版本", "日期", "修订内容", "修订人"],
    [
        ["V1.0", "2026-12-08", "完成详细设计初稿：27 个模块清单、7 张主表、接口规约、错误码、逐模块伪代码、界面说明和评审记录。", "第 9 组"],
    ],
    [2.0, 3.0, 9.4, 1.8],
    font_size=9,
    center_cols=[0, 1, 3],
)

build_static_toc(doc, toc_marker)
doc.save(OUT)
print("saved", OUT, "tables", sum(_TABLE_COUNTS.values()), "figures", sum(_FIGURE_COUNTS.values()))