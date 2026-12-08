# -*- coding: utf-8 -*-
"""Draw the DFD refinement and software structure charts for experiment 4."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

ROOT = Path(r"D:\code\python\TravelMind")
OUT = ROOT / "docs" / "第四次实验_assets"
OUT.mkdir(parents=True, exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

INK = (42, 52, 66)
MUTED = (92, 102, 116)
PROC_FILL = (232, 242, 252)
PROC_LINE = (42, 83, 148)
EXT_FILL = (253, 232, 219)
EXT_LINE = (190, 88, 24)
STORE_FILL = (229, 242, 221)
STORE_LINE = (75, 122, 44)
ARROW = (68, 79, 94)
WHITE = (255, 255, 255)

SS = 3


def f(size: float, bold: bool = False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, int(size * SS))


def canvas(w: int, h: int):
    img = Image.new("RGB", (w * SS, h * SS), "white")
    return img, ImageDraw.Draw(img)


def wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: float) -> str:
    lines: list[str] = []
    for raw in text.split("\n"):
        line = ""
        for ch in raw:
            trial = line + ch
            if draw.textlength(trial, font=font) <= max_width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = ch
        lines.append(line)
    return "\n".join(lines)


def label(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    size: float = 18,
    color=INK,
    bold: bool = False,
    anchor: str = "mm",
    max_width: float | None = None,
):
    font = f(size, bold)
    if max_width:
        text = wrap(draw, text, font, max_width * SS)
    draw.multiline_text(
        (xy[0] * SS, xy[1] * SS),
        text,
        font=font,
        fill=color,
        anchor=anchor,
        align="center",
        spacing=4 * SS,
    )


def box(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float, float, float],
    text: str,
    kind: str = "process",
    size: float = 20,
    bold: bool = True,
    max_width: float | None = None,
):
    x1, y1, x2, y2 = [v * SS for v in xy]
    if kind == "process":
        draw.rounded_rectangle(
            (x1, y1, x2, y2),
            radius=14 * SS,
            fill=PROC_FILL,
            outline=PROC_LINE,
            width=3 * SS,
        )
        color = PROC_LINE
    elif kind == "external":
        draw.rectangle((x1, y1, x2, y2), fill=EXT_FILL, outline=EXT_LINE, width=3 * SS)
        color = EXT_LINE
    else:
        draw.rectangle((x1, y1, x2, y2), fill=STORE_FILL, outline=None)
        draw.line((x1, y1, x2, y1), fill=STORE_LINE, width=3 * SS)
        draw.line((x1, y2, x2, y2), fill=STORE_LINE, width=3 * SS)
        draw.line((x1, y1, x1, y1 + 15 * SS), fill=STORE_LINE, width=3 * SS)
        draw.line((x1, y2 - 15 * SS, x1, y2), fill=STORE_LINE, width=3 * SS)
        color = STORE_LINE
    w = (x2 - x1) / SS
    mx = max_width if max_width else w - 18
    label(
        draw,
        ((xy[0] + xy[2]) / 2, (xy[1] + xy[3]) / 2),
        text,
        size=size,
        color=color,
        bold=bold,
        max_width=mx,
    )


def _arrow_head(draw, p1, p2, color=ARROW, size=10):
    (x1, y1), (x2, y2) = p1, p2
    dx, dy = x2 - x1, y2 - y1
    length = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    ah, aw = size * SS, size * 0.52 * SS
    p2p = (x2 - ux * ah + px * aw, y2 - uy * ah + py * aw)
    p3p = (x2 - ux * ah - px * aw, y2 - uy * ah - py * aw)
    draw.polygon([(x2, y2), p2p, p3p], fill=color)


def arrow(draw, pts, color=ARROW, size=10):
    pts = [(x * SS, y * SS) for x, y in pts]
    draw.line(pts, fill=color, width=2 * SS, joint="curve")
    _arrow_head(draw, pts[-2], pts[-1], color=color, size=size)


def double_arrow(draw, pts, color=ARROW, size=10):
    arrow(draw, pts, color=color, size=size)
    _arrow_head(draw, pts[1], pts[0], color=color, size=size)


def tag(draw, xy, text, size=15):
    font = f(size, True)
    tw = draw.textlength(text, font=font) / SS
    th = size * 1.35
    x, y = xy
    draw.rounded_rectangle(
        ((x - tw / 2 - 6) * SS, (y - th / 2) * SS, (x + tw / 2 + 6) * SS, (y + th / 2) * SS),
        radius=5 * SS,
        fill=WHITE,
        outline=(200, 207, 216),
        width=1 * SS,
    )
    label(draw, (x, y), text, size=size, color=MUTED, bold=True)


def dashed_rect(draw, xy, color, width=2, dash=10, gap=7):
    x1, y1, x2, y2 = xy
    for x in range(int(x1), int(x2), dash + gap):
        draw.line((x * SS, y1 * SS, min(x + dash, x2) * SS, y1 * SS), fill=color, width=width * SS)
        draw.line((x * SS, y2 * SS, min(x + dash, x2) * SS, y2 * SS), fill=color, width=width * SS)
    for y in range(int(y1), int(y2), dash + gap):
        draw.line((x1 * SS, y * SS, x1 * SS, min(y + dash, y2) * SS), fill=color, width=width * SS)
        draw.line((x2 * SS, y * SS, x2 * SS, min(y + dash, y2) * SS), fill=color, width=width * SS)


def save(img, name):
    path = OUT / name
    rgb = img.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, "white"))
    bbox = diff.getbbox()
    pad = 26 * SS
    if bbox:
        img = img.crop(
            (
                max(0, bbox[0] - pad),
                max(0, bbox[1] - pad),
                min(img.width, bbox[2] + pad),
                min(img.height, bbox[3] + pad),
            )
        )
    img.save(path, "PNG", dpi=(240, 240))
    print(path)


# ---------------------------------------------------------------------------
# Refined level-0 DFD with transform / transaction boundaries
# ---------------------------------------------------------------------------
def draw_refined_dfd():
    global SS
    SS = 3
    img, d = canvas(1220, 760)

    # boundary regions: draw first so boxes sit on top
    regions = [
        ((190, 115, 515, 520), (235, 244, 253), (92, 132, 190), "传入边界 B_in"),
        ((525, 115, 835, 520), (255, 249, 229), (186, 139, 45), "变换中心 C"),
        ((845, 115, 995, 290), (233, 247, 237), (63, 132, 95), "传出边界 B_out"),
        ((835, 340, 1205, 520), (244, 237, 250), (124, 88, 158), "事务型部分 T"),
    ]
    for rect, fill, line, _ in regions:
        d.rectangle(tuple(v * SS for v in rect), fill=fill)
        dashed_rect(d, rect, line)
    label(d, (352, 130), "传入边界 B_in", 18, (50, 90, 155), True)
    label(d, (680, 130), "变换中心 C", 18, (154, 110, 24), True)
    label(d, (920, 130), "传出边界 B_out", 16, (43, 105, 70), True)
    label(d, (1020, 358), "事务中心 P6", 17, (104, 72, 140), True)

    # external entities and processes
    box(d, (30, 180, 150, 260), "旅行者", "external", 23)
    box(d, (210, 165, 340, 245), "P1 需求录入\n与校验", "process", 19)
    box(d, (370, 165, 500, 245), "P2 候选检索\n与筛选", "process", 19)
    box(d, (530, 165, 660, 245), "P3 多日行程\n编排", "process", 20)
    box(d, (690, 165, 820, 245), "P4 路线 / 天气\n/ 费用计算", "process", 17)
    box(d, (850, 165, 980, 245), "P5 结果展示\n与静态图", "process", 19)
    box(d, (835, 390, 1005, 490), "P6 版本事务调度\nT1 保存  T2 查看\nT3 重新生成", "process", 15)

    # data stores
    box(d, (370, 380, 530, 460), "D1 城市 / POI /\n票价 / 开放时间", "store", 13, False)
    box(d, (1050, 390, 1190, 470), "D2 方案 /\n版本", "store", 16, False)
    box(d, (675, 380, 800, 460), "D3 外部数据\n缓存", "store", 15, False)

    # external services
    box(d, (1030, 600, 1190, 680), "高德 Web 服务", "external", 17)
    box(d, (30, 600, 190, 680), "官方数据 /\n人工维护", "external", 17)

    # main transform flow
    arrow(d, [(150, 222), (210, 222)])
    arrow(d, [(340, 222), (370, 222)])
    arrow(d, [(500, 222), (530, 222)])
    arrow(d, [(660, 222), (690, 222)])
    arrow(d, [(820, 222), (850, 222)])
    # F7: result back to traveler
    arrow(d, [(915, 165), (915, 88), (90, 88), (90, 180)])
    # F8: complete plan to version transaction centre
    arrow(d, [(880, 245), (880, 390)])
    # F13: version request from traveler to P6
    arrow(d, [(90, 260), (90, 720), (915, 720), (915, 490)])
    # F9: version record to D2
    arrow(d, [(1005, 440), (1050, 440)])
    # F10: history from D2 back to result output
    arrow(d, [(1120, 390), (1120, 315), (940, 315), (940, 245)])
    # D1 -> P2
    arrow(d, [(450, 380), (450, 245)])
    # D3 <-> P4
    double_arrow(d, [(750, 380), (750, 245)])
    # P4 <-> Amap (request and result share one path; status travels with result)
    double_arrow(d, [(805, 245), (805, 550), (1110, 550), (1110, 600)])
    # official data -> D1
    arrow(d, [(190, 640), (300, 640), (300, 420), (370, 420)])

    # flow tags
    for x, y, text in [
        (180, 205, "F1"),
        (355, 205, "F2"),
        (515, 205, "F3"),
        (675, 205, "F4"),
        (835, 205, "F6"),
        (590, 78, "F7"),
        (870, 320, "F8"),
        (1027, 420, "F9"),
        (1110, 330, "F10"),
        (300, 560, "F11"),
        (770, 330, "F12"),
        (1118, 565, "F5"),
        (600, 700, "F13"),
    ]:
        tag(d, (x, y), text, 15)

    save(img, "dfd_refined.png")


# ---------------------------------------------------------------------------
# Software structure charts
# ---------------------------------------------------------------------------
def draw_chart(
    filename: str,
    controls: list[tuple[str, str, list[tuple[str, str]]]],
    *,
    final: bool = False,
):
    global SS
    SS = 2
    width = 3600 if final else 3200
    height = 840 if final else 780
    img, d = canvas(width, height)

    margin = 40
    n_leaves = sum(len(children) for _, _, children in controls)
    slot = (width - 2 * margin) / n_leaves
    leaf_y1, leaf_y2 = 600, 730
    ctrl_y1, ctrl_y2 = 300, 430
    m0_y1, m0_y2 = 40, 165
    leaf_w = min(176, slot - 12)
    ctrl_w = 250
    m0_w = 520

    leaves_x: list[float] = []
    leaf_positions: list[list[float]] = []
    cursor = margin
    for _, _, children in controls:
        xs = []
        for _ in children:
            cx = cursor + slot / 2
            xs.append(cx)
            leaves_x.append(cx)
            cursor += slot
        leaf_positions.append(xs)

    ctrl_x = [sum(xs) / len(xs) for xs in leaf_positions]
    m0_x = sum(ctrl_x) / len(ctrl_x)

    # M0
    d.rounded_rectangle(
        ((m0_x - m0_w / 2) * SS, m0_y1 * SS, (m0_x + m0_w / 2) * SS, m0_y2 * SS),
        radius=16 * SS,
        fill=(230, 239, 250),
        outline=PROC_LINE,
        width=4 * SS,
    )
    label(d, (m0_x, (m0_y1 + m0_y2) / 2 - 12), "M0", 31, PROC_LINE, True)
    label(d, (m0_x, (m0_y1 + m0_y2) / 2 + 26), "行程规划总控", 33, INK, True)

    # bus M0 -> controls
    bus_y = 225
    d.line(
        (m0_x * SS, m0_y2 * SS, m0_x * SS, bus_y * SS),
        fill=ARROW,
        width=3 * SS,
    )
    d.line(
        (min(ctrl_x) * SS, bus_y * SS, max(ctrl_x) * SS, bus_y * SS),
        fill=ARROW,
        width=3 * SS,
    )
    for cx in ctrl_x:
        arrow(d, [(cx, bus_y), (cx, ctrl_y1)], size=12)

    # control boxes and child buses
    child_bus_y = 535
    for (code, name, children), cx, xs in zip(controls, ctrl_x, leaf_positions):
        d.rounded_rectangle(
            ((cx - ctrl_w / 2) * SS, ctrl_y1 * SS, (cx + ctrl_w / 2) * SS, ctrl_y2 * SS),
            radius=13 * SS,
            fill=(232, 242, 252),
            outline=PROC_LINE,
            width=3 * SS,
        )
        label(d, (cx, ctrl_y1 + 35), code, 28, PROC_LINE, True)
        label(d, (cx, ctrl_y1 + 85), name, 30, INK, True, max_width=ctrl_w - 18)

        d.line((cx * SS, ctrl_y2 * SS, cx * SS, child_bus_y * SS), fill=ARROW, width=3 * SS)
        d.line(
            (min(xs) * SS, child_bus_y * SS, max(xs) * SS, child_bus_y * SS),
            fill=ARROW,
            width=3 * SS,
        )
        for i, (leaf_code, leaf_name) in enumerate(children):
            lx = xs[i]
            arrow(d, [(lx, child_bus_y), (lx, leaf_y1)], size=11)
            d.rounded_rectangle(
                ((lx - leaf_w / 2) * SS, leaf_y1 * SS, (lx + leaf_w / 2) * SS, leaf_y2 * SS),
                radius=10 * SS,
                fill=WHITE,
                outline=(90, 112, 140),
                width=2 * SS,
            )
            label(d, (lx, leaf_y1 + 35), leaf_code, 24, MUTED, True)
            label(d, (lx, leaf_y1 + 88), leaf_name, 28, INK, True, max_width=leaf_w - 10)

    if final:
        # selection calls from M5.1 to the three action branches
        m5_index = next(i for i, c in enumerate(controls) if c[0] == "M5")
        m5_xs = leaf_positions[m5_index]
        for lx in m5_xs[1:4]:
            pts = [
                (lx - 9, leaf_y1 - 18),
                (lx, leaf_y1 - 28),
                (lx + 9, leaf_y1 - 18),
                (lx, leaf_y1 - 8),
            ]
            d.polygon([(x * SS, y * SS) for x, y in pts], fill=(255, 249, 229), outline=(180, 128, 24))

        # loop call: M5.4 -> M0, routed below the leaf row so it clears M5.5
        loop_leaf_x = m5_xs[3]
        loop_x = width - 22
        loop_y = (m0_y1 + m0_y2) / 2
        loop_pts = [
            (loop_leaf_x, leaf_y2),
            (loop_leaf_x, 780),
            (loop_x, 780),
            (loop_x, loop_y),
            (m0_x + m0_w / 2, loop_y),
        ]
        pts = [(x * SS, y * SS) for x, y in loop_pts]
        # dashed polyline
        for i in range(len(pts) - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            dx, dy = x2 - x1, y2 - y1
            length = max((dx * dx + dy * dy) ** 0.5, 1)
            ux, uy = dx / length, dy / length
            pos = 0
            while pos < length:
                end = min(pos + 14 * SS, length)
                d.line(
                    ((x1 + ux * pos) * 1, (y1 + uy * pos) * 1,
                     (x1 + ux * end) * 1, (y1 + uy * end) * 1),
                    fill=(124, 88, 158),
                    width=3 * SS,
                )
                pos += 24 * SS
        _arrow_head(d, pts[-2], pts[-1], color=(124, 88, 158), size=13)
        label(d, (width - 58, 250), "循环调用\n重新生成", 22, (104, 72, 140), True, anchor="rm")

    if final:
        legend = "── 调用     ◇ 选择调用     ┄┄ 循环调用"
    else:
        legend = "── 调用"
    label(d, (margin, height - 42), legend, 23, MUTED, False, anchor="lm")

    save(img, filename)


def draw_structure_charts():
    initial = [
        ("M1", "输入校验", [("M1.1", "条件校验"), ("M1.2", "条件快照")]),
        ("M2", "候选检索", [("M2.1", "POI读取"), ("M2.2", "开放筛选")]),
        (
            "M3",
            "行程编排",
            [
                ("M3.1", "候选池"),
                ("M3.2", "逐日分配"),
                ("M3.3", "顺序时间"),
                ("M3.4", "约束校验"),
                ("M3.5", "调整裁剪"),
            ],
        ),
        ("M4", "路线费用", [("M4.1", "路线获取"), ("M4.2", "天气获取"), ("M4.3", "费用核算")]),
        ("M5", "结果输出", [("M5.1", "结果组装"), ("M5.2", "静态图"), ("M5.3", "未知项")]),
        ("M6", "版本管理", [("M6.1", "版本保存"), ("M6.2", "版本查询")]),
    ]
    final = [
        (
            "M1",
            "输入与候选控制",
            [
                ("M1.1", "条件校验"),
                ("M1.2", "候选检索"),
                ("M1.3", "开放筛选"),
                ("M1.4", "数据维护"),
                ("M1.5", "数据访问"),
            ],
        ),
        (
            "M2",
            "行程编排控制",
            [
                ("M2.1", "候选池"),
                ("M2.2", "逐日分配"),
                ("M2.3", "顺序时间"),
                ("M2.4", "校验调整"),
            ],
        ),
        (
            "M3",
            "路线与费用控制",
            [
                ("M3.1", "路线天气"),
                ("M3.2", "费用核算"),
                ("M3.3", "服务适配"),
                ("M3.4", "缓存管理"),
            ],
        ),
        (
            "M4",
            "结果输出控制",
            [("M4.1", "结果组装"), ("M4.2", "静态图"), ("M4.3", "状态标注")],
        ),
        (
            "M5",
            "版本事务调度",
            [
                ("M5.1", "事务鉴别"),
                ("M5.2", "版本保存"),
                ("M5.3", "版本查询"),
                ("M5.4", "重生成"),
                ("M5.5", "版本数据"),
            ],
        ),
    ]
    draw_chart("structure_initial.png", initial, final=False)
    draw_chart("structure_final.png", final, final=True)


if __name__ == "__main__":
    draw_refined_dfd()
    draw_structure_charts()
