# -*- coding: utf-8 -*-
"""Build the fourth-experiment preliminary design specification for TravelMind."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(r"D:\code\python\TravelMind")
ASSETS = ROOT / "docs" / "第四次实验_assets"
OUT = ROOT / "docs" / "第四次实验_提交版" / "第9组-TravelMind-概要设计说明书.docx"
OUT.parent.mkdir(parents=True, exist_ok=True)

CN_FONT = "宋体"
EN_FONT = "Times New Roman"
BODY_SIZE = 12
TABLE_HEADER_FILL = "D9E2F3"
TABLE_ALT_FILL = "F2F6FC"
TABLE_NOTE_FILL = "FFF2CC"


# ---------------------------------------------------------------------------
# low-level helpers
# ---------------------------------------------------------------------------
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
    for side, value in (("left", left), ("right", right), ("top", top), ("bottom", bottom)):
        el = tcMar.find(qn(f"w:{side}"))
        if el is None:
            el = OxmlElement(f"w:{side}")
            tcMar.append(el)
        el.set(qn("w:w"), str(int(value * 567)))
        el.set(qn("w:type"), "dxa")


def set_cell_text(cell, text, size=9, bold=False, center=False, color=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.line_spacing = 1.0
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        run = p.add_run(line)
        set_run_font(run, size=size, bold=bold, color=color)
        if i < len(lines) - 1:
            run.add_break()
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER if center else WD_ALIGN_VERTICAL.TOP


def set_table_width(table, widths_cm):
    table.autofit = False
    table.allow_autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:type"), "dxa")
    tblW.set(qn("w:w"), str(int(sum(widths_cm) * 567)))
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for row in table.rows:
        for idx, width in enumerate(widths_cm):
            row.cells[idx].width = Cm(width)
    for idx, width in enumerate(widths_cm):
        table.columns[idx].width = Cm(width)


def add_table(
    doc,
    headers,
    rows,
    widths,
    font_size=9,
    header_size=9,
    center_cols=None,
    alt=True,
):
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


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, size=10.5, bold=True)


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
    pf.line_spacing = 1.5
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


def add_figure_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(8)
    run = p.add_run(text)
    set_run_font(run, size=10.5)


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

add_page_number_footer(section)
doc.core_properties.title = "TravelMind 智能旅行规划系统概要设计说明书"
doc.core_properties.author = "第 9 组"
doc.core_properties.subject = "软件工程综合实验第四次实验"


# ---------------------------------------------------------------------------
# cover
# ---------------------------------------------------------------------------
def centered(text, size, bold=False, after=6, color=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(after)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, color=color)


centered("", 10, after=0)
centered("", 10, after=0)
centered("软件工程综合实验", 16, after=10)
centered("第四次实验：概要设计说明书", 14, after=24)
centered("TravelMind 智能旅行规划系统", 24, bold=True, after=8)
centered("概要设计说明书", 22, bold=True, after=24)
centered(
    "本说明书说明系统模块组成、调用关系与设计约束，不涉及数据库表结构、详细接口参数、界面布局、算法和代码实现。",
    9,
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
    ("文档版本", "V1.2"),
    ("文档状态", "评审稿"),
    ("日　　期", "2026.11.27"),
]
for i, (k, v) in enumerate(cover_rows):
    c0, c1 = cover.rows[i].cells
    set_cell_text(c0, k, size=11, bold=True, center=True)
    set_cell_text(c1, v, size=11, center=True)
    set_cell_margins(c0, top=0.12, bottom=0.12)
    set_cell_margins(c1, top=0.12, bottom=0.12)
    for c in (c0, c1):
        tcPr = c._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        for edge in ("top", "left", "bottom", "right"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "4")
            el.set(qn("w:color"), "BFBFBF")
            borders.append(el)
        tcPr.append(borders)

doc.add_page_break()

# ---------------------------------------------------------------------------
# pre-task division of labour
# ---------------------------------------------------------------------------
centered("实验四任务前小组分工", 16, bold=True, after=6)
centered("（2026 年 11 月 27 日）", 10.5, after=18)
add_body(
    doc,
    "在第四次实验任务开始前，小组先共同回顾《TravelMind 智能旅行规划系统需求规格说明书》V1.1 和实验三的 0 层数据流图，确认 22 项功能需求与 DFD 的输入输出边界；再按《概要设计说明书》模板搭好章节框架，然后按以下分工执笔。",
)
add_bullet(doc, "吴梓豪（组长）：负责引言、总体设计、数据流图复审与流型判定、初始软件结构图汇总、全文统稿和最终提交。")
add_bullet(doc, "杨诗哲：负责变换分析与事务分析的具体展开，完成顶层调度结构、一级分解和各业务分支的二级分解初稿，汇总模块说明表。")
add_bullet(doc, "方伟明：负责按启发式规则检查初始结构图，完成精化记录表、扇入扇出检查、结构图与功能需求覆盖对照、出错处理与安全概要，以及评审记录初稿。")
add_body(
    doc,
    "任务执行中，三人先各自完成初稿，再进行交叉校对：吴梓豪核对结构图是否能从实验三 DFD 逐条追踪、是否越界写到数据库和详细接口；杨诗哲核对模块说明表与结构图编号是否一一对应；方伟明核对每项功能是否有模块承接、是否存在多余模块或作用域超出控制域的问题。最后由吴梓豪统稿。",
)
add_body(
    doc,
    "以上分工在任务开始前经三人确认；执行中如需调整，由组长记录并在修订记录中说明。本次分工只针对第四次实验的《概要设计说明书》，不改变前三次实验已经提交的范围和结论。",
)
doc.add_page_break()


# ---------------------------------------------------------------------------
# 1 引言
# ---------------------------------------------------------------------------
add_heading(doc, "1 引言", 1)
add_heading(doc, "1.1 编写目的", 2)
add_body(
    doc,
    "本概要设计说明书用于把《TravelMind 智能旅行规划系统需求规格说明书》V1.1 中的 22 项功能需求转化为可实现的软件结构，说明系统由哪些模块组成、模块如何分层与调用、这些模块如何由实验三的数据流图导出，作为实验五详细设计、编码、测试和组内分工的共同依据。",
)
add_body(
    doc,
    "本说明书的主要读者是第 9 组全体成员、指导教师刘镭、课程评审人以及后续接手开发的人员。本阶段只回答系统“由哪些模块组成、模块之间如何组织与调用”，不描述数据库表结构、字段类型、模块间详细接口参数、界面布局、算法步骤和代码实现。",
)

add_heading(doc, "1.2 项目背景", 2)
add_body(
    doc,
    "项目来源于软件工程综合实验可选课题库，课题登记名称为“旅游管理系统”，系统名称为 TravelMind。系统面向国内城市自由行，首版验收城市为福州和北京，上海作为可选扩展；目标是在单城市、多日、给定预算和偏好条件下生成可执行、可解释、可保存的行程。",
)
add_body(
    doc,
    "前三次实验已经完成问题定义与可行性研究、项目开发计划、需求分析，并用顶层图、0 层图和 P3 的 1 层图建立了系统逻辑模型。本设计以实验三的 0 层数据流图为基础进行复审和精化，通过变换分析与事务分析导出初始软件结构，再按启发式规则精化为最终结构。",
)

add_heading(doc, "1.3 定义", 2)
add_caption(doc, "表 1-1  主要术语与缩写")
terms = [
    ("概要设计", "确定系统的模块组成、层次、调用关系和总体接口，不展开到详细设计与代码。"),
    ("软件结构图", "用带编号的模块框和调用箭头表示系统层次、模块调用及选择/循环调用的图。"),
    ("DFD", "数据流图（Data Flow Diagram），用加工、数据流、数据存储和外部实体描述系统逻辑模型。"),
    ("变换流", "数据沿主通路从输入端经若干加工逐步变换为输出，可划分传入、变换中心和传出三部分。"),
    ("事物流", "数据到达事务中心后按类型分派到若干动作路径之一，需要建立调度和分派结构。"),
    ("变换中心", "变换流中把输入数据转换为输出数据的核心加工集合。"),
    ("事务中心", "事物流中接收事务、鉴别类型并选择处理路径的加工。"),
    ("传入/传出边界", "变换分析中划分输入处理、变换中心和输出处理的边界；本设计记为 B1、B2。"),
    ("模块", "具有独立功能、可被调用和独立测试的软件单元；本设计用 M0～M5.5 编号。"),
    ("扇入/扇出", "扇入指一个模块被多少个上级模块调用；扇出指一个模块直接调用多少个下级模块。"),
    ("作用域/控制域", "作用域是模块影响的范围；控制域是模块及其下级模块的集合，作用域应落在控制域内。"),
    ("高内聚/低耦合", "模块内部职责集中、模块之间依赖少；本设计用控制模块和适配模块实现。"),
    ("选择调用", "上级模块按条件选择调用某个下级模块，结构图中用菱形标记。"),
    ("循环调用", "上级模块在条件满足时重复调用下级模块；本设计用 M5.4 回到 M0 的重新规划回路表示。"),
]
add_table(doc, ["术语", "说明"], terms, [3.4, 12.4], font_size=9.5, center_cols=[0])

add_heading(doc, "1.4 参考资料", 2)
for text in [
    "（1）第 9 组.《TravelMind 智能旅行规划系统可行性研究报告》. 2026 年 10 月.",
    "（2）第 9 组.《TravelMind 智能旅行规划系统项目开发计划书》. 2026 年 10 月 30 日.",
    "（3）第 9 组.《TravelMind 智能旅行规划系统需求规格说明书》V1.1. 2026 年 11 月 13 日.",
    "（4）《软件工程综合实验——第四次实验任务说明》及课程实验指导书. 2026 年 11 月.",
    "（5）GB/T 8567—2006《计算机软件文档编制规范》.",
    "（6）《软件工程》课程教材中结构化分析与结构化设计章节（变换分析、事务分析、启发式规则）.",
    "（7）高德开放平台 Web 服务 API 文档：地点搜索、路径规划、天气查询、静态地图.",
]:
    add_ref(doc, text)


# ---------------------------------------------------------------------------
# 2 总体设计
# ---------------------------------------------------------------------------
add_heading(doc, "2 总体设计", 1)
add_heading(doc, "2.1 需求概述", 2)
add_body(
    doc,
    "《需求规格说明书》V1.1 定义了 FR-01～FR-22 共 22 项功能需求。按数据流和处理职责可归为六组：输入与校验、候选与基础数据、行程编排、路线天气与费用、结果输出、版本管理。主要输入是目的地、日期、人数、预算、偏好和每日限制；主要输出是逐日行程、路线、天气、四类费用、预算差额、未知项、静态顺序图和方案版本。",
)
add_caption(doc, "表 2-1  功能需求分组与设计覆盖")
req_groups = [
    ("输入与校验", "FR-01～FR-07", "城市、日期、天数、人数、预算、兴趣、时间窗、步行上限 → 已校验条件或字段级错误", "M1 输入与候选控制；M1.1 条件校验"),
    ("候选与基础数据", "FR-08、FR-09、FR-21、FR-22", "城市/POI/票价/开放时间 → 候选集、维护结果和状态", "M1.2～M1.5；M1.4 数据维护"),
    ("行程编排", "FR-10、FR-11、FR-20", "候选集、天数和硬约束 → 逐日草案、违规/部分/空状态", "M2 行程编排控制；M2.1～M2.4"),
    ("路线天气与费用", "FR-12～FR-14", "相邻景点、日期、人数、预算 → 路线、天气、四类费用和预算差额", "M3 路线与费用控制；M3.1～M3.4"),
    ("结果输出", "FR-15～FR-17", "完整方案 → 逐日结果、静态图、来源/状态和未知项", "M4 结果输出控制；M4.1～M4.3"),
    ("版本管理", "FR-18、FR-19", "待保存方案、修改后的条件 → 版本记录、历史版本、新版本", "M5 版本事务调度；M5.1～M5.5"),
]
add_table(doc, ["需求组", "功能需求", "主要输入 → 输出", "设计承接"], req_groups, [3.0, 4.1, 5.4, 3.5], font_size=8.5, center_cols=[0])

add_body(
    doc,
    "本设计对这 22 项需求逐项建立承接关系，覆盖对照见 3.8 节表 3-10。设计没有新增需求，也没有把订票、支付、导航、跨城交通、AI 规划等范围外能力写成模块；FR-21、FR-22 的数据维护和重点核验只作为受控的数据准备入口，不作为普通旅行者界面功能。",
)

add_heading(doc, "2.2 设计目标与约束", 2)
add_caption(doc, "表 2-2  设计目标、约束及落点")
goals = [
    ("可追踪", "每个模块能追溯到 DFD 加工或数据流，每项功能有模块承接", "表 3-6、表 3-9、表 3-10；结构图编号与模块表一致"),
    ("高内聚", "同一模块围绕一个数据处理职责，不混合输入校验、外部调用和展示", "M1～M5 按处理阶段划分；M3.3 单独隔离外部服务"),
    ("低耦合", "模块间只传递领域结果和状态，不传递外部原始响应", "M1.5、M3.3、M5.5 作为访问/适配边界"),
    ("扇出适中", "一般 3～5，最多不超过 7～9", "最终结构最大扇出 5；初始结构 M0 扇出 6 被合并"),
    ("故障隔离", "路线、天气、静态图、保存失败互不拖垮整单", "M3.3/M4.2/M4.3 保留 failed/unknown 状态"),
    ("可测试", "控制模块和功能模块边界清楚，可分别构造输入输出", "模块说明表的输入/输出作为测试接口依据"),
    ("周期与人力", "8 周课程周期，3 人，约 288 人时；本次实验 90 分钟完成框架和初稿", "结构不超过三级，模块数量控制在 30 个以内"),
    ("运行环境", "Python 3.11/FastAPI 后端，Vue 3/TypeScript 前端，PostgreSQL/PostGIS，高德 Web 服务", "外部服务只经 M3.3，数据库只经 M1.5/M5.5"),
    ("范围约束", "单城市 1～5 天；不做账号、支付、库存、导航和跨城交通", "不设置用户/支付/库存模块；版本操作只做保存、查看、重新生成"),
]
add_table(doc, ["目标/约束", "具体要求", "对设计的落点"], goals, [3.2, 6.4, 6.2], font_size=8.8, center_cols=[0])

add_heading(doc, "2.3 系统总体结构概述", 2)
add_body(
    doc,
    "系统采用“总控—控制—功能”三层结构，共 27 个模块。M0 行程规划总控负责按阶段调度；第一层设 M1 输入与候选控制、M2 行程编排控制、M3 路线与费用控制、M4 结果输出控制、M5 版本事务调度五个控制模块。M1～M4 构成规划主链路的变换型部分，M5 构成版本操作的事务型部分。",
)
add_caption(doc, "表 2-3  系统结构层次")
levels = [
    ("总控层", "M0", "接收已校验请求，按输入与候选、编排、路线费用、结果输出顺序调度；接收版本操作结果", "1"),
    ("控制层", "M1～M5", "分别控制输入候选、行程编排、路线费用、结果输出和版本事务，承担扇出和异常汇总", "5"),
    ("功能层", "M1.1～M5.5", "完成具体校验、检索、分配、计算、组装、保存和查询；不直接跨层调用外部服务", "21"),
]
add_table(doc, ["层次", "模块", "职责", "数量"], levels, [2.6, 3.0, 8.6, 1.6], font_size=9, center_cols=[0, 1, 3])
add_body(
    doc,
    "初始结构图（图 3-2）有 24 个模块，第一层为 6 个控制模块；精化后合并输入校验与候选检索，补充基础数据访问、外部服务适配、缓存、状态标注和事务分支，净增 3 个模块，形成 27 个模块的最终结构（图 3-3）。结构图、精化记录表和模块说明表使用同一套 M 编号。",
)


# ---------------------------------------------------------------------------
# 3 软件结构设计
# ---------------------------------------------------------------------------
add_heading(doc, "3 软件结构设计", 1)
add_heading(doc, "3.1 数据流图复审与精化", 2)
add_heading(doc, "3.1.1 复审范围与结论", 3)
add_body(
    doc,
    "复审对象是实验三的 0 层数据流图及 P3 的 1 层图。复审逐项核对每个加工的输入、输出是否与数据字典一致，检查是否存在把物理步骤、界面动作或数据库读写混入逻辑加工的表述，并检查外部服务失败、未知状态和版本操作是否有明确的数据流。复审不改变需求范围，只做设计级精化。",
)
add_caption(doc, "表 3-1  数据流图复审问题与处理")
review_rows = [
    ("P1/P2 接口", "原图只标“已校验条件”“候选”，未体现校验错误和数据状态", "F2/F3 补充校验错误、来源和状态；候选检索只读 D1，不直接写数据", "M1.1～M1.5"),
    ("P2/D1 数据访问", "POI、票价、开放时间的读取分散在多个加工说明中", "统一由 D1 经 M1.5 访问，P2 只接收结构化候选记录", "M1.5"),
    ("P3.4/P3.5 往返", "校验与调整之间接口多、每次违规都跨模块往返", "设计层合并为 M2.4，DFD 仍保留 P3.4/P3.5 以便追踪", "M2.4"),
    ("P4/高德", "请求、结果、缓存和失败状态混在一条外部数据流中", "F5 明确请求/结果，F12 明确缓存读写；失败由 M3.3 转成 failed/unknown", "M3.3、M3.4"),
    ("P5 静态图", "静态图失败与结果输出的边界不清，失败可能被当成空结果", "F7 允许图片或有序列表；M4.2 返回失败状态，M4.3 统一标注", "M4.2、M4.3"),
    ("P6 版本操作", "保存、查看、重新生成缺少统一入口，事务路径无法从图中看出", "补充 F13 版本操作请求，P6 作为事务中心；T1/T2/T3 分别处理保存、查看、重新生成", "M5.1～M5.4"),
    ("D2 历史版本", "D2→P5 的“历史”与 P6 的查询职责重叠", "D2 只经 M5.5 访问；历史版本由 M5.3 读取后交 M4.1 展示", "M5.3、M5.5"),
]
add_table(doc, ["复审项", "原图问题", "精化处理", "对应模块"], review_rows, [2.8, 4.8, 5.6, 2.8], font_size=8.5, center_cols=[0])

add_heading(doc, "3.1.2 复审后的数据流图", 3)
add_picture(doc, ASSETS / "dfd_refined.png", width_cm=15.8)
add_figure_caption(doc, "图 3-1  复审后的 0 层数据流图（含传入、变换、传出和事务边界）")
add_body(
    doc,
    "复审后的 0 层图保留 P1～P6、D1～D3 和三个外部实体，新增 F13“版本操作请求”以及 F8“待保存方案”到 P6 的路径。图中用虚线框和底色标出四段：传入部分（P1、P2、D1）、变换中心（P3、P4、D3）、传出部分（P5）和事务型部分（P6、D2）。B1 是 P2 到 P3 的传入边界，B2 是 P4 到 P5 的传出边界。",
)
doc.add_page_break()
add_caption(doc, "表 3-2  设计视图中的主要数据流")
flows = [
    ("F1、F2", "出行条件、已校验条件", "旅行者 → P1 → P2", "城市、日期、人数、预算、偏好、每日限制；校验错误单列"),
    ("F3", "候选景点集", "P2 → P3", "POI 编号、名称、坐标、开放状态、票价状态、兴趣标签"),
    ("F4", "初步逐日行程", "P3 → P4", "日期、景点顺序、预计时段、步行距离、违规/未知说明"),
    ("F5", "外部请求/结果", "P4 ↔ 高德", "路线、天气、静态图；带 source、status、失败原因"),
    ("F6、F7", "完整方案、行程结果", "P4 → P5 → 旅行者", "逐日行程、费用、预算差额、未知项、静态图或降级列表"),
    ("F8、F9、F10", "待保存方案、版本记录、历史版本", "P5/P6 ↔ D2", "条件快照、结果、版本号、生成时间；旧版本不覆盖"),
    ("F11", "核验记录", "官方数据/人工维护 → D1", "票价、开放时间、预约要求、来源、核验日期"),
    ("F12", "缓存数据", "P4 ↔ D3", "路线、天气、静态图结果、请求键、TTL、状态"),
    ("F13", "版本操作请求", "旅行者 → P6", "操作类型（保存/查看/重新生成）、版本号、修改后的条件"),
]
add_table(doc, ["数据流", "名称", "来源 → 去向", "主要内容"], flows, [2.2, 3.7, 4.2, 5.7], font_size=8.5, center_cols=[0])

add_heading(doc, "3.2 数据流类型判定", 2)
add_body(
    doc,
    "复审后的图不是纯变换流，也不是纯事物流。用户提交出行条件后，数据沿 P1→P2→P3→P4→P5 的主通路逐步从原始条件变为完整方案，这一段是变换流；方案生成后，用户对版本执行保存、查看或重新生成，P6 按操作类型分派到不同动作路径，这一段是事物流。因此本系统采用“变换分析为主、事务分析补充”的混合映射策略。",
)
add_caption(doc, "表 3-3  数据流类型划分")
flow_types = [
    ("传入部分", "P1、P2、D1", "变换流的传入段", "B1 之前；输入从原始条件变为带状态的候选集，尚未产生行程结构"),
    ("变换中心", "P3、P4、D3", "变换流的核心", "B1～B2；P3 产生逐日结构，P4 补全真实路线、天气和费用"),
    ("传出部分", "P5", "变换流的传出段", "B2 之后；把完整方案转换为逐日结果、静态图和状态标签"),
    ("事务部分", "P6、D2", "事物流（版本操作）", "接收 F13 后按 T1/T2/T3 分派；F8 是保存路径的输入，不在主通路上"),
]
add_table(doc, ["部分", "范围", "流型", "划分依据"], flow_types, [2.7, 3.2, 4.2, 5.9], font_size=9, center_cols=[0, 1])
add_body(
    doc,
    "主通路约占总处理量的绝大部分，因此以变换分析为主；版本操作只发生在方案生成之后，不改变主通路的数据形态，因此单独作为一个事务型子系统。P6 不仅保存方案，还鉴别保存、查看和重新生成三种操作，所以它是事务中心而不是单纯的数据存取模块。",
)

add_heading(doc, "3.3 事务分析", 2)
add_body(
    doc,
    "事务中心 P6 接收 F13 版本操作请求，先由事务鉴别模块解析操作类型、版本号和条件，再选择保存、查看或重新生成路径。保存路径同时接收 F8 待保存方案；查看路径只读 D2；重新生成路径把修改后的条件交回 M0，形成循环调用，旧版本保留。",
)
add_caption(doc, "表 3-4  事务路径与导出模块")
transactions = [
    ("T1 保存", "用户点击保存，F8 到达 P6", "M5.1 → M5.2 → M5.5 → D2", "版本记录、版本号、保存状态", "失败时回滚，不产生半成品"),
    ("T2 查看", "用户选择历史版本", "M5.1 → M5.3 → M5.5 → D2", "版本列表、条件快照、历史结果", "版本不存在时返回未找到"),
    ("T3 重新生成", "用户修改条件后重新规划", "M5.1 → M5.4 → M0（循环）", "新规划请求、新版本", "旧版本保留，新版本条件可追溯"),
    ("T0 非法操作", "操作类型缺失或版本号非法", "M5.1 → 错误出口", "字段级错误", "不进入保存/查询/重规划"),
]
add_table(doc, ["事务路径", "触发", "处理链", "输出", "约束"], transactions, [2.4, 4.2, 4.6, 3.0, 1.8], font_size=8.5, center_cols=[0])
add_body(
    doc,
    "顶层调度结构为 M5 版本事务调度，下设 M5.1 事务鉴别、M5.2 版本保存、M5.3 版本查询、M5.4 重新生成调度、M5.5 版本数据访问。M5.1 到 M5.2/M5.3/M5.4 是选择调用，在最终结构图中用菱形标记；M5.4 回到 M0 是循环调用，用虚线回边标记。",
)

add_heading(doc, "3.4 变换分析", 2)
add_heading(doc, "3.4.1 一级分解", 3)
add_body(
    doc,
    "按变换分析，先在总控 M0 下设置输入控制、变换控制和输出控制。由于 P3 的“行程结构生成”和 P4 的“路线/天气/费用补全”是两类内聚性不同的变换，本设计把变换控制拆为 M2 行程编排控制和 M3 路线与费用控制，避免一个控制模块扇出过大；P6 的事务部分单独形成 M5。这样第一层为 5 个控制模块，符合扇出 3～5 的要求。",
)
add_caption(doc, "表 3-5  一级分解：DFD 加工到控制模块")
first_level = [
    ("P1、P2", "需求录入与校验、候选检索与筛选", "M1 输入与候选控制", "输入控制；统一处理输入、候选和基础数据访问"),
    ("P3", "多日行程编排（P3.1～P3.5）", "M2 行程编排控制", "核心变换控制；把候选集变成逐日结构"),
    ("P4", "路线、天气、费用计算", "M3 路线与费用控制", "变换后处理；补全外部数据和费用"),
    ("P5", "结果展示与静态图", "M4 结果输出控制", "输出控制；组装结果、静态图和状态"),
    ("P6", "方案保存与版本管理", "M5 版本事务调度", "事务控制；保存、查看、重新生成"),
]
add_table(doc, ["DFD 加工", "加工名称", "控制模块", "映射理由"], first_level, [2.5, 4.6, 4.2, 4.7], font_size=8.8, center_cols=[0])

add_heading(doc, "3.4.2 二级分解", 3)
add_body(
    doc,
    "二级分解把每个 DFD 加工映射为控制模块的下级功能模块。P3.4 约束校验和 P3.5 调整/裁剪在 DFD 中保留为两个加工，以便说明“校验—回退调整”的逻辑；在设计中合并为 M2.4，因为二者共享同一组约束和同一份逐日草案，分开会增加往返接口。",
)
add_caption(doc, "表 3-6  二级分解：加工到功能模块")
second_level = [
    ("P1 需求录入与校验", "M1.1 条件校验", "字段级和跨字段校验，生成条件快照"),
    ("P2 候选检索与筛选", "M1.2 候选检索、M1.3 开放与票价筛选、M1.5 基础数据访问", "检索候选、按开放/票价过滤、统一读取 D1"),
    ("官方数据/人工维护（外部实体）", "M1.4 基础数据维护、M1.5 基础数据访问", "校验并更新城市/POI/票价/开放时间"),
    ("P3.1 候选池整理", "M2.1 候选池整理", "去重、按日期/兴趣/区域整理候选"),
    ("P3.2 逐日分配", "M2.2 逐日分配", "按天数、上限、预算和区域分配到各天"),
    ("P3.3 顺序与时间", "M2.3 顺序与时间编排", "排序、时段、用餐块、缓冲和步行估算"),
    ("P3.4 约束校验、P3.5 调整/裁剪", "M2.4 约束校验与调整", "检查硬约束，违规时裁剪/替换并回退重排"),
    ("P4 路线/天气", "M3.1 路线天气获取、M3.3 外部服务适配、M3.4 缓存管理", "请求真实路线和天气，隔离外部协议和缓存"),
    ("P4 费用核算", "M3.2 费用核算", "四类费用、预算差额和未知项"),
    ("P5 结果展示", "M4.1 结果组装、M4.3 状态与未知项标注", "按日组装结果，统一状态标签"),
    ("P5 静态图", "M4.2 静态图生成", "生成 1→2→3 静态图或降级列表"),
    ("P6 版本事务", "M5.1～M5.5", "事务鉴别、保存、查询、重新生成、版本数据访问"),
]
add_table(doc, ["DFD 加工/外部实体", "功能模块", "职责"], second_level, [4.4, 5.2, 6.2], font_size=8.3, center_cols=[])

add_heading(doc, "3.5 初始软件结构图", 2)
add_body(
    doc,
    "初始结构图是在完成一级、二级分解后得到的草稿，共 24 个模块：M0 下设 M1 输入校验、M2 候选检索、M3 行程编排、M4 路线费用、M5 结果输出、M6 版本管理六个控制模块，其下共 17 个功能模块。该图已经能覆盖主流程，但 M0 扇出为 6，版本管理只有保存/查询两个功能，数据访问和外部服务适配尚未独立，需要按启发式规则精化。",
)
new_section(doc, landscape=True)
add_picture(doc, ASSETS / "structure_initial.png", width_cm=25.0)
add_figure_caption(doc, "图 3-2  初始软件结构图（24 个模块，第一层 6 个控制模块）")
new_section(doc, landscape=False)
add_body(
    doc,
    "初始图中的 M1/M2 分设输入校验和候选检索，导致 M0 直接管理 6 个分支；M3.4/M3.5 的校验与调整之间需要反复传递逐日草案；P4 的高德调用和 D3 缓存没有独立模块承接。这些问题在 3.6 节逐项处理。",
)

add_heading(doc, "3.6 结构图精化", 2)
add_body(
    doc,
    "精化按高内聚、低耦合、扇出适中、扇入较大、作用域落在控制域内、降低接口复杂度六条启发式规则进行。精化不改变需求范围，只调整模块边界、层次和调用关系；每一次调整都记录在表 3-7，最终结构图见图 3-3。",
)
add_caption(doc, "表 3-7  结构图精化记录")
refinements = [
    ("扇出", "M0 直接调用 6 个控制模块，超过建议的 3～5", "合并 M1 输入校验和 M2 候选检索为 M1 输入与候选控制；M0 扇出降为 5", "输入校验与候选检索都围绕“准备可排候选”这一职责，合并后内聚更高，总控更稳定"),
    ("内聚/接口", "M3.4 约束校验与 M3.5 调整裁剪反复传递逐日草案", "合并为 M2.4 约束校验与调整，内部完成“校验—回退—重排”", "两者共享同一组约束和同一份草案，合并减少跨模块接口和重复数据"),
    ("公共数据", "POI/票价/开放时间的读取散落在候选检索和筛选中", "新增 M1.5 基础数据访问，统一封装 D1；M1.2/M1.3/M1.4 只调用 M1.5", "公共数据由专门模块管理，降低对存储结构的耦合，便于替换数据来源"),
    ("外部耦合", "P4 直接面向高德协议、鉴权、超时和错误码", "新增 M3.3 外部服务适配；M3.1 只接收领域结果和状态", "把外部协议隔离在一个适配模块内，路线/天气逻辑不被供应商细节污染"),
    ("缓存", "D3 的读写没有独立模块，容易与路线/天气逻辑混在一起", "新增 M3.4 缓存管理，按请求键和 TTL 读写 D3", "缓存策略集中，命中/未命中接口简单，便于测试和替换"),
    ("输出状态", "失败、估算、未知状态分散在各加工中", "新增 M4.3 状态与未知项标注，统一生成 source/status/reason", "状态口径集中，避免同一未知项在不同页面出现不同说法"),
    ("事务", "M6 只有保存/查询，未体现事务鉴别和重新生成", "拆为 M5.1 事务鉴别、M5.2 保存、M5.3 查询、M5.4 重新生成、M5.5 版本数据访问", "事务中心需要先鉴别再分派；重新生成是独立回路，不能混在保存中"),
    ("作用域", "静态图生成在 M5 输出分支，但可能直接调用外部服务/缓存，绕过 M3.3/M3.4", "把 M4.2 放在 M4 输出控制下，规定只经 M3.3/M3.4 访问外部服务和缓存", "静态图作用域在输出控制域内，外部调用仍受适配/缓存模块约束"),
    ("接口复杂度", "输出模块可能接收全部外部原始响应", "M4.1 只接收 M0 汇总后的完整方案；失败以状态字段表达", "降低模块接口复杂度，原始响应留在 M3.3 内部处理"),
]
add_table(doc, ["规则", "问题", "调整", "理由"], refinements, [2.4, 6.0, 4.4, 3.0], font_size=7.9, center_cols=[0])
add_body(
    doc,
    "精化后最终结构为 27 个模块：M0 总控 1 个、第一层控制 5 个、功能模块 21 个。与初始图相比，合并了输入校验/候选检索和约束校验/调整裁剪，新增基础数据访问、外部服务适配、缓存管理、状态标注和事务分支，净增 3 个模块。模块总数仍控制在 30 个以内，结构不超过三级。",
)
add_caption(doc, "表 3-8  最终结构扇出与扇入检查")
fanout = [
    ("M0", "5（M1～M5）", "符合 3～5", "总控只按阶段调用，不直接调用功能模块"),
    ("M1", "5（M1.1～M1.5）", "符合 3～5", "输入、候选、筛选、维护、访问五类职责并列"),
    ("M2", "4（M2.1～M2.4）", "符合 3～5", "候选池、分配、顺序、校验调整"),
    ("M3", "4（M3.1～M3.4）", "符合 3～5", "路线天气、费用、适配、缓存"),
    ("M4", "3（M4.1～M4.3）", "符合 3～5", "组装、静态图、状态标注"),
    ("M5", "5（M5.1～M5.5）", "符合 3～5", "事务鉴别、保存、查询、重生成、版本数据"),
]
add_table(doc, ["模块", "扇出", "检查结果", "说明"], fanout, [2.2, 4.2, 3.4, 6.0], font_size=8.8, center_cols=[0, 1, 2])
add_body(
    doc,
    "扇入方面，M1.5 被 M1.2、M1.3、M1.4 调用，M3.3 被 M3.1 和 M4.2 调用，M5.5 被 M5.2、M5.3 调用，公共访问和适配模块获得较大扇入。作用域检查中，M1.2/M1.3 的候选数据访问都落在 M1 的控制域内；M4.2 的静态图请求经 M3.3/M3.4，不越过 M4 直接访问外部服务；M5.4 的重生成回路回到 M0，仍在总控控制域内。",
)
new_section(doc, landscape=True)
add_picture(doc, ASSETS / "structure_final.png", width_cm=25.0)
add_figure_caption(doc, "图 3-3  精化后的最终软件结构图（27 个模块，含选择调用和循环调用）")
new_section(doc, landscape=False)

add_heading(doc, "3.7 模块说明表", 2)
add_body(
    doc,
    "表 3-9 逐个说明最终结构图中的 27 个模块。编号与图 3-3 一一对应；“调用关系”只写结构调用，不写详细接口参数；“输入/输出”用数据流和领域对象名称描述，字段类型、长度和具体函数签名留待实验五详细设计。",
)
add_caption(doc, "表 3-9  模块说明表")
modules = [
    ("M0", "行程规划总控", "接收已校验请求，按输入候选、行程编排、路线费用、结果输出的顺序调度；接收版本操作结果并汇总最终状态", "M1、M2、M3、M4、M5（按阶段）；M5.4 可循环调用 M0", "已校验请求、各阶段结果/状态", "完整方案、部分/空状态、版本操作结果"),
    ("M1", "输入与候选控制", "统一组织需求校验、候选检索、开放票价筛选和数据维护入口，向 M2 提供带状态的候选集", "M1.1～M1.5；向 M2 输出 F3", "F1 出行条件、D1 数据、维护输入", "F3 候选集、校验错误、维护结果"),
    ("M1.1", "条件校验", "校验城市、日期、天数、人数、预算、偏好、时间窗、步行上限及跨字段约束，生成条件快照", "由 M1 调用；错误交 M0", "原始表单/请求", "F2 已校验条件或字段级错误列表"),
    ("M1.2", "候选检索", "按城市、日期、兴趣、预算从 D1 读取 POI，排除城外、重复和无效坐标点，形成候选集", "M1；调用 M1.5", "F2、城市/兴趣/预算", "候选 POI 列表及数据状态"),
    ("M1.3", "开放与票价筛选", "按开放时间、闭馆日、票价状态过滤候选；未知状态保留并标注，不误判为闭馆", "M1；调用 M1.5", "候选 POI、日期、开放/票价记录", "可排候选集 F3、淘汰原因、未知标记"),
    ("M1.4", "基础数据维护", "面向数据维护人员校验城市、POI、坐标、票价、开放时间、来源和核验日期，形成待确认清单", "M1；调用 M1.5", "维护录入/导入数据", "更新结果、冲突/异常清单"),
    ("M1.5", "基础数据访问", "统一封装 D1 的读写，向 M1.2/M1.3/M1.4 提供 POI、票价、开放时间记录，隔离存储细节", "M1.2、M1.3、M1.4；读写 D1", "查询/更新条件", "结构化数据记录、影响行数/状态"),
    ("M2", "行程编排控制", "把候选集分配到各天，安排顺序和时段，进行硬约束校验与调整，输出逐日草案", "M2.1～M2.4；向 M3 输出 F4", "F3 候选集、天数、每日约束", "F4 初步逐日行程、违规/未知说明"),
    ("M2.1", "候选池整理", "按日期、兴趣、区域、开放状态整理候选池，去重并标记不可排项", "由 M2 调用", "F3 候选集", "可排候选池、排除清单"),
    ("M2.2", "逐日分配", "按天数、每日景点上限、预算和区域分布把候选分配到各天，控制跨日重复", "由 M2 调用；可被 M2.4 回退重排", "候选池、天数/每日约束", "逐日候选分组"),
    ("M2.3", "顺序与时间编排", "为每日候选排序，安排开始/结束时间、用餐时间块和缓冲，计算预计步行", "由 M2 调用；可被 M2.4 回退重排", "逐日候选分组、时间窗、节奏", "逐日行程草案（含时段）"),
    ("M2.4", "约束校验与调整", "检查开放时间、时间窗、景点上限、最大步行和跨日去重；违规时裁剪或替换并回退重排，输出可行/部分/空状态", "M2.2/M2.3（回退重排）；向 M0 报状态", "逐日草案、硬约束", "F4 调整后行程、违规原因、部分/空状态"),
    ("M3", "路线与费用控制", "对相邻景点获取真实路线和天气，计算四类费用与预算差额，统一处理外部失败和缓存", "M3.1～M3.4；向 M4 输出 F6", "F4 行程、人数/预算参数", "F6 完整方案的费用/路线/天气、状态"),
    ("M3.1", "路线天气获取", "按相邻景点和日期请求路线与近 4 天天气，记录方式、距离、耗时、费用、来源和失败状态；不填直线距离", "M3；调用 M3.3/M3.4", "相邻景点对、交通偏好、日期", "路线段、天气记录及状态"),
    ("M3.2", "费用核算", "按成人/儿童人数计算门票、市内交通、餐饮、住宿，汇总已知总额、预算差额和未知项", "由 M3 调用；使用 M3.1 结果和候选票价", "路线/天气结果、票价、人数、预算参数", "费用明细、预算差额、未知项清单"),
    ("M3.3", "外部服务适配", "隔离高德 Web 服务协议、鉴权、超时、重试和错误码转换，向上返回领域对象/状态", "M3.1、M4.2；调用高德 Web 服务", "路线/天气/静态图请求", "领域结果、failed/unknown 状态"),
    ("M3.4", "缓存管理", "按请求键管理 D3 的路线/天气/静态图缓存和 TTL，命中返回缓存，未命中交 M3.3", "M3.1、M4.2；读写 D3", "请求键、TTL", "缓存结果/未命中信号"),
    ("M4", "结果输出控制", "把完整方案组装为逐日结果，生成静态顺序图，统一标注 confirmed/estimated/unknown/failed", "M4.1～M4.3；向旅行者输出 F7", "F6 完整方案", "F7 行程结果、静态图/降级列表、状态标签"),
    ("M4.1", "结果组装", "按日组织景点、时间、路线、天气、费用、来源和未知项，形成页面/接口结果结构", "由 M4 调用；调用 M4.2/M4.3", "F6 完整方案", "结构化结果、静态图请求"),
    ("M4.2", "静态图生成", "对每日有序景点生成 1→2→3 编号静态图；失败时返回 map.status=failed 和顺序列表", "M4；调用 M3.3/M3.4", "每日有序景点、坐标", "图片/失败状态、有序列表"),
    ("M4.3", "状态与未知项标注", "统一生成 source/status/reason 标签，汇总未知项和影响范围，避免把失败写成 0 或成功", "由 M4 调用", "各阶段结果/状态", "状态标签、未知项清单、部分结果说明"),
    ("M5", "版本事务调度", "接收保存/查看/重新生成请求，鉴别事务类型并分派；保存与查询经版本数据访问，重生成回到 M0", "M5.1～M5.5；M5.4 循环调用 M0", "F8 待保存方案、F13 版本操作请求", "版本记录、历史版本、重新规划请求"),
    ("M5.1", "事务鉴别", "解析操作类型（保存/查看/重新生成）、版本号和条件，校验请求完整性，选择对应事务路径", "选择调用 M5.2/M5.3/M5.4", "F13 版本操作请求", "事务类型、目标版本、规范化参数或错误"),
    ("M5.2", "版本保存", "为当前方案分配唯一版本号，保存条件快照和结果，保证旧版本不被覆盖", "M5.1；调用 M5.5", "F8 待保存方案、条件快照", "F9 版本记录、版本号/保存状态"),
    ("M5.3", "版本查询", "列出/读取历史版本及条件快照，支持按版本号查看", "M5.1；调用 M5.5", "版本号/查询条件", "F10 历史版本、版本列表、未找到状态"),
    ("M5.4", "重新生成调度", "把修改后的条件交给 M0 发起新一轮规划，旧版本保留；以循环调用表示", "M5.1；循环调用 M0", "修改后的条件、原版本号", "新规划请求/新版本结果"),
    ("M5.5", "版本数据访问", "统一封装 D2 的版本读写，隔离存储细节，向保存/查询提供事务边界", "M5.2、M5.3；读写 D2", "版本记录/查询键", "持久化结果、版本记录/未找到"),
]
add_table(doc, ["编号", "名称", "功能简述", "调用关系", "输入", "输出"], modules, [1.7, 2.9, 4.4, 3.3, 1.9, 1.8], font_size=7.5, header_size=8, center_cols=[0])

add_heading(doc, "3.8 需求覆盖与追踪", 2)
add_body(
    doc,
    "表 3-10 按 FR-01～FR-22 逐项核对承接模块，确保每项功能至少有一个模块负责，且没有模块脱离需求。一个功能由多个模块共同完成时，列出主责模块和协作模块；覆盖说明只写到职责层，不展开接口参数。",
)
add_caption(doc, "表 3-10  功能需求—模块覆盖对照")
coverage = [
    ("FR-01", "城市选择", "M1.1", "校验福州/北京及不支持城市的提示"),
    ("FR-02", "日期与天数", "M1.1", "日期连续性和 1～5 天范围"),
    ("FR-03", "人数", "M1.1、M3.2", "成人/儿童范围与票种计算"),
    ("FR-04", "预算与费用参数", "M1.1、M3.2", "预算、餐饮/住宿参数校验和汇总"),
    ("FR-05", "偏好与节奏", "M1.1、M2.3", "兴趣/节奏/交通偏好进入候选和排程"),
    ("FR-06", "每日时间与限制", "M1.1、M2.4", "时间窗、景点数、步行上限作为硬约束"),
    ("FR-07", "输入校验", "M1.1", "字段级和跨字段错误一次汇总"),
    ("FR-08", "候选景点检索", "M1.2、M1.5", "按城市/日期/兴趣/预算检索，排除无效点"),
    ("FR-09", "开放时间与门票检查", "M1.3", "已知闭馆淘汰，未知保留并标注"),
    ("FR-10", "多日行程编排", "M2.1、M2.2", "候选分日，跨日不重复"),
    ("FR-11", "硬约束校验", "M2.3、M2.4", "逐类检查并回退调整，不用评分补偿"),
    ("FR-12", "路线获取", "M3.1、M3.3", "真实路线，失败不填直线距离"),
    ("FR-13", "天气获取与影响", "M3.1、M3.3", "近 4 天预报，超出/失败标 unknown"),
    ("FR-14", "费用核算", "M3.2", "四类费用、预算差额、未知项"),
    ("FR-15", "结果展示", "M4.1、M4.3", "按日组装，来源/状态可见"),
    ("FR-16", "静态顺序图", "M4.2", "1→2→3 静态图，失败降级为列表"),
    ("FR-17", "未知与失败标注", "M4.3、M3.3", "统一 status/source/reason"),
    ("FR-18", "方案保存", "M5.2、M5.5", "唯一版本号，保存后重载一致"),
    ("FR-19", "版本查看与重新生成", "M5.3、M5.4", "旧版本保留，新版本条件可追溯"),
    ("FR-20", "空/部分结果", "M2.4、M4.3", "返回空/部分状态和原因，不硬凑"),
    ("FR-21", "城市与 POI 数据维护", "M1.4、M1.5", "校验完整性、坐标、重复点和来源"),
    ("FR-22", "重点景点核验", "M1.4", "每城 5 个重点景点的票价/开放时间记录"),
]
add_table(doc, ["编号", "功能", "承接模块", "覆盖说明"], coverage, [1.9, 4.2, 3.4, 6.5], font_size=8.2, center_cols=[0])

add_heading(doc, "3.9 与详细设计的边界", 2)
add_body(
    doc,
    "本阶段只确定模块组成、层次、调用关系和总体输入输出。下列内容不在本说明书中展开，留待实验五详细设计：",
)
for text in [
    "数据库表结构、字段类型、长度、索引、约束和迁移脚本；",
    "模块间详细接口参数、函数签名、错误码、序列化格式和协议字段；",
    "页面布局、组件拆分、样式、交互细节和前端路由；",
    "排程评分权重、候选排序算法、约束求解步骤、缓存淘汰算法和代码实现；",
    "详细出错处理流程、重试次数、超时时间和具体日志字段。",
]:
    add_bullet(doc, text)
add_body(
    doc,
    "上述边界与第四次实验任务说明的“特别提醒”一致。结构图只使用数据流名称和领域对象名称，不写数据库表名、字段名或代码类名，避免把概要设计写成详细设计。",
)


# ---------------------------------------------------------------------------
# 4 出错处理设计
# ---------------------------------------------------------------------------
add_heading(doc, "4 出错处理设计", 1)
add_heading(doc, "4.1 出错处理概要", 2)
add_body(
    doc,
    "出错处理遵循“先隔离、再标注、后降级”的总体策略：输入错误在进入规划前一次性返回；外部服务失败不伪造数据，只把受影响部分标为 failed/unknown；单个路线、天气或静态图失败不阻塞整单；保存失败回滚，不写半成品；任何降级都在结果中保留原因和影响范围。具体的重试次数、超时和异常类在实验五展开。",
)
add_caption(doc, "表 4-1  主要出错类别与总体处理")
errors = [
    ("E1 输入非法", "M1.1 校验", "不进入规划，字段级错误一次汇总", "指出字段、合法范围和修正建议"),
    ("E2 城市/POI 缺失", "M1.2/M1.5", "返回空/部分候选及原因，不硬凑行程", "提示暂不支持或暂无可排景点"),
    ("E3 高德路线失败", "M3.1/M3.3", "路线状态 failed，距离/耗时为空，不填直线距离", "该路段“路线待确认”，允许部分结果"),
    ("E4 天气超出/失败", "M3.1/M3.3", "天气状态 unknown，按中性处理，不猜测", "“暂无可靠预报”，不声称已按天气优化"),
    ("E5 静态图失败", "M4.2", "map.status=failed，返回有序列表", "“地图暂不可用，按列表查看顺序”"),
    ("E6 无可行行程", "M2.4", "返回 partial/empty 和违规原因，不返回 500", "提示可调整天数、预算、步行或时间窗"),
    ("E7 版本保存失败", "M5.2/M5.5", "事务回滚，不产生半成品，返回可重试提示", "“保存失败，请稍后重试”"),
    ("E8 版本不存在", "M5.3/M5.5", "返回未找到状态，不读出其他版本", "提示版本不存在或已删除"),
    ("E9 高德配额/Key 异常", "M3.3", "停止外部调用并标 failed，记录审计事件", "说明外部服务暂不可用，不暴露密钥"),
    ("E10 数据冲突", "M1.4", "官方来源优先，保留冲突记录和核验时间", "显示来源和核验日期，不静默覆盖"),
]
add_table(doc, ["错误类别", "检测/处理模块", "总体处理", "用户提示"], errors, [3.0, 3.4, 5.2, 4.4], font_size=8.5, center_cols=[0])

add_heading(doc, "4.2 安全与保密概要", 2)
add_body(
    doc,
    "首版是单用户课程 Demo，不提供注册登录、用户级权限和多租户隔离。系统只区分“普通使用者”和“部署管理员”两类操作环境：普通使用者通过浏览器提交行程条件、查看结果；部署管理员控制服务启停、环境变量、备份和高德 Key 轮换。这个安排与需求规格说明书 3.6.1 的安全要求一致，不把账号体系写成已实现能力。",
)
add_caption(doc, "表 4-2  安全要求与设计安排")
security = [
    ("密钥保护", "高德 Key 只存在后端环境配置，不进入前端、日志、截图和仓库", "M3.3 读取环境变量；错误信息不返回 Key；提交前检查 .env 忽略规则"),
    ("输入安全", "所有用户输入做类型、范围、枚举和跨字段校验", "M1.1 统一校验；非法输入不进入 M2"),
    ("数据访问", "数据库访问参数化，避免注入；数据维护受控", "M1.5/M5.5 统一访问；M1.4 只接受授权维护输入"),
    ("传输安全", "部署时使用 HTTPS，浏览器与服务端之间不裸传敏感配置", "部署层配置；前端不保存 Key"),
    ("日志安全", "日志记录请求标识、外部调用状态和耗时，不记录 Key、完整请求体和个人信息", "M3.3/M0 统一记录；错误信息脱敏"),
    ("数据最小化", "只保存行程条件、结果和版本，不收集账号、支付和身份信息", "M5.2 只保存条件快照和结果；不做用户画像"),
    ("权限边界", "首版无用户登录；管理员与普通使用者通过部署环境区分", "不实现账号模块；后续如增加账号，另立需求变更"),
]
add_table(doc, ["安全要求", "总体安排", "设计落点"], security, [3.2, 7.4, 5.2], font_size=8.5, center_cols=[0])


# ---------------------------------------------------------------------------
# 5 概要设计评审记录
# ---------------------------------------------------------------------------
add_heading(doc, "5 概要设计评审记录", 1)
add_heading(doc, "5.1 小组讨论与评审过程", 2)
add_body(
    doc,
    "小组在 2026 年 11 月 27 日完成三次集中讨论，分别处理 DFD 复审、流型判定与初始结构、结构精化与评审。讨论结论作为本说明书 V1.1 的修改依据。",
)
add_caption(doc, "表 5-1  小组讨论记录")
discussions = [
    ("2026-11-27 09:00—09:40", "吴梓豪、杨诗哲、方伟明", "复审实验三 0 层 DFD，核对 P1～P6 的输入输出和数据字典", "确认补充 F13 版本操作请求；P6 作为事务中心；D2 只经版本数据访问模块读写"),
    ("2026-11-27 10:00—11:20", "吴梓豪、杨诗哲、方伟明", "判定变换流/事物流，完成一级、二级分解和初始结构图", "主链路采用变换分析，版本操作采用事务分析；初始图 24 个模块，M0 扇出 6"),
    ("2026-11-27 14:00—15:00", "吴梓豪、杨诗哲、方伟明", "按启发式规则精化，核对扇入扇出、作用域和功能覆盖", "合并输入/候选与校验/调整；新增数据访问、适配、缓存、状态和事务分支；最终 27 个模块，最大扇出 5"),
]
add_table(doc, ["时间", "参加人员", "讨论主题", "结论"], discussions, [3.5, 4.0, 5.0, 3.5], font_size=8.5, center_cols=[0])

doc.add_page_break()
add_heading(doc, "5.2 评审信息", 2)
add_caption(doc, "表 5-2  评审信息")
review_info = [
    ("评审时间", "2026 年 11 月 27 日 15:00—16:30"),
    ("评审地点", "线上会议"),
    ("参加人员", "吴梓豪、杨诗哲、方伟明"),
    ("主持人", "吴梓豪"),
    ("记录人", "方伟明"),
    ("评审材料", "《概要设计说明书》V1.0、实验三 0 层 DFD、初始/最终结构图、模块说明表"),
]
add_table(doc, ["项目", "内容"], review_info, [3.2, 12.6], font_size=9, center_cols=[0])

add_heading(doc, "5.3 评审问题与修改", 2)
add_caption(doc, "表 5-3  评审问题与修改记录")
issues = [
    ("1", "初始结构图 M0 直接调用 6 个控制模块，扇出偏大", "合并输入校验与候选检索为 M1，M0 扇出降为 5", "吴梓豪"),
    ("2", "P3.4 约束校验与 P3.5 调整裁剪分成两个模块，接口往返过多", "合并为 M2.4，内部完成校验—回退—重排", "杨诗哲"),
    ("3", "POI、票价、开放时间的读取分散，容易绕过统一数据入口", "新增 M1.5 基础数据访问，M1.2/M1.3/M1.4 只调用它", "方伟明"),
    ("4", "外部服务失败状态分散，路线/天气/静态图口径可能不一致", "新增 M3.3 适配和 M4.3 状态标注，统一 failed/unknown", "方伟明"),
    ("5", "版本管理只写保存/查询，缺少事务鉴别和重新生成回路", "拆出 M5.1、M5.4、M5.5，并在结构图标注选择/循环调用", "吴梓豪"),
    ("6", "结构图模块编号与模块说明表初稿不一致", "以最终结构图为准统一 M0～M5.5 编号，逐行复核", "杨诗哲"),
    ("7", "模块说明表初稿写了字段类型和函数参数，超出概要设计范围", "改为领域数据流和职责描述，详细参数留实验五", "吴梓豪"),
]
add_table(doc, ["序号", "发现的问题", "修改情况", "负责人"], issues, [1.7, 6.6, 5.6, 2.1], font_size=8.5, center_cols=[0, 3])

doc.add_page_break()
add_heading(doc, "5.4 一致性检查", 2)
add_caption(doc, "表 5-4  结构图、模块表与需求覆盖检查")
checks = [
    ("DFD 覆盖", "P1～P6 每个加工是否有控制/功能模块承接", "P1/P2→M1，P3→M2，P4→M3，P5→M4，P6→M5；P3.4/P3.5 合并为 M2.4 并在表中说明", "通过"),
    ("需求覆盖", "FR-01～FR-22 是否逐项有模块承接", "表 3-10 逐项列出主责/协作模块，无遗漏", "通过"),
    ("扇出扇入", "控制模块扇出是否在 3～5，公共模块扇入是否较大", "M0/M1/M5 扇出 5，M2/M3 扇出 4，M4 扇出 3；M1.5、M3.3、M5.5 扇入较大", "通过"),
    ("作用域", "功能模块的作用域是否落在其控制域内", "M4.2 只经 M3.3/M3.4 访问外部；M5.4 回路回到 M0", "通过"),
    ("编号一致", "结构图、精化记录、模块说明表编号是否一致", "统一使用图 3-3 的 M0～M5.5，共 27 个", "通过"),
    ("范围边界", "是否写入数据库表结构、详细接口、界面、算法或代码", "正文只写模块职责和领域输入输出；越界内容列入 3.9 节排除项", "通过"),
]
add_table(doc, ["检查项", "检查内容", "检查结果", "结论"], checks, [2.2, 5.4, 6.5, 1.9], font_size=8.4, center_cols=[0, 3])

add_heading(doc, "5.5 评审结论与修订记录", 2)
add_body(
    doc,
    "评审结论：最终结构图能够从实验三 0 层 DFD 逐条追踪，27 个模块覆盖 FR-01～FR-22；第一层 5 个控制模块，最大扇出 5；基础数据、外部服务、缓存和版本数据均有独立访问/适配模块；版本保存、查看和重新生成形成完整事务分支。文档通过组内评审，作为实验五详细设计的输入。",
)
add_body(
    doc,
    "遗留事项：模块间详细接口参数、数据库表结构、排程算法、页面布局和详细出错处理流程不在本阶段展开，留待实验五；如果后续需求变更，先更新需求规格说明书，再按变更流程调整本说明书和结构图。",
)
add_caption(doc, "表 5-5  修订记录")
revisions = [
    ("V1.0", "2026-11-27", "初稿：完成 DFD 复审、流型判定、事务/变换分析、初始与最终结构图、模块说明表和出错处理概要", "第9组"),
    ("V1.1", "2026-11-27", "根据组内评审意见合并输入/候选模块、新增数据访问与适配模块、补充事务回路和需求覆盖表，统一模块编号", "吴梓豪"),
    ("V1.2", "2026-11-27", "按实验四模板复核版式、页码、表格跨页与图表题注；统一 DFD、结构图、模块表和需求覆盖口径", "吴梓豪"),
]
add_table(doc, ["版本号", "修订日期", "修订内容", "修订人"], revisions, [2.0, 3.2, 8.6, 2.0], font_size=9, center_cols=[0, 1, 3])

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(18)
run = p.add_run("—— 本说明书完 ——")
set_run_font(run, size=10.5, bold=True)

doc.save(OUT)
print(OUT)
