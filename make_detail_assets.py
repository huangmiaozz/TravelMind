# -*- coding: utf-8 -*-
"""Draw flowcharts and wireframe for the TravelMind detailed design document."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(r"D:\code\python\TravelMind")
ASSETS = ROOT / "docs" / "第五次实验_assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FONT = "C:/Windows/Fonts/msyh.ttc"
FONT_BOLD = "C:/Windows/Fonts/msyhbd.ttc"
BLUE = "#2F5597"
FILL = "#EAF1FB"
GREEN = "#E2F0D9"
RED = "#FBE5E5"
GRAY = "#F2F2F2"


def font(size: int, bold: bool = False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def box(draw, xy, text, fill=FILL, outline=BLUE, size=24, bold=False):
    draw.rounded_rectangle(xy, radius=16, fill=fill, outline=outline, width=3)
    draw.multiline_text(
        ((xy[0] + xy[2]) / 2, (xy[1] + xy[3]) / 2),
        text,
        font=font(size, bold),
        fill="#1F1F1F",
        anchor="mm",
        align="center",
        spacing=8,
    )


def diamond(draw, center, w, h, text, size=21):
    x, y = center
    points = [(x, y - h / 2), (x + w / 2, y), (x, y + h / 2), (x - w / 2, y)]
    draw.polygon(points, fill="#FFF2CC", outline=BLUE)
    draw.line(points + [points[0]], fill=BLUE, width=3)
    draw.multiline_text(
        (x, y), text, font=font(size, True), fill="#1F1F1F", anchor="mm", align="center", spacing=4
    )


def arrow(draw, start, end, label=None, color=BLUE, size=18):
    draw.line([start, end], fill=color, width=3)
    x1, y1 = start
    x2, y2 = end
    dx, dy = x2 - x1, y2 - y1
    length = max(1, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    tip = (x2, y2)
    left = (x2 - ux * 14 + px * 7, y2 - uy * 14 + py * 7)
    right = (x2 - ux * 14 - px * 7, y2 - uy * 14 - py * 7)
    draw.polygon([tip, left, right], fill=color)
    if label:
        draw.text(((x1 + x2) / 2 + 8, (y1 + y2) / 2), label, font=font(size), fill="#7F3F00")


def overall_flow():
    img = Image.new("RGB", (1600, 1180), "white")
    d = ImageDraw.Draw(img)
    d.text((800, 34), "行程规划总控（M0）处理流程", font=font(34, True), fill="#1F1F1F", anchor="mm")
    cx, w, h = 720, 760, 92
    tops = [110, 250, 390, 530, 670, 810, 950]
    texts = [
        "接收请求：城市、日期、天数、人数、预算、偏好、指定/排除景点",
        "M1 条件校验与候选检索",
        "M2 逐日编排与硬约束校验",
        "M3 路线/天气获取与四类费用核算",
        "M4 结果组装、静态图与状态标注",
        "M5 保存新版本（分配 version_no）",
        "返回完整方案、费用拆分与未知项",
    ]
    for y, text in zip(tops, texts):
        box(d, (cx - w / 2, y, cx + w / 2, y + h), text, fill=FILL)
    for i in range(len(tops) - 1):
        arrow(d, (cx, tops[i] + h), (cx, tops[i + 1] - 2))
    # conflict branch
    box(d, (1210, 360, 1540, 500), "存在指定景点冲突？\n是：返回 409\n不保存版本", fill=RED, outline="#C00000", size=20)
    d.line([(cx + w / 2, 436), (1210, 430)], fill="#C00000", width=3)
    d.text((1000, 405), "校验失败", font=font(18), fill="#C00000")
    # regenerate loop
    d.line([(cx - w / 2, 996), (70, 996), (70, 156), (cx - w / 2, 156)], fill="#7030A0", width=3)
    d.text((78, 560), "重新生成", font=font(18), fill="#7030A0")
    arrow(d, (70, 156), (cx - w / 2, 156), color="#7030A0")
    img.save(ASSETS / "flow_m0.png", dpi=(200, 200))


def m24_flow():
    img = Image.new("RGB", (1600, 1260), "white")
    d = ImageDraw.Draw(img)
    d.text((800, 34), "约束校验与调整（M2.4）判定流程", font=font(34, True), fill="#1F1F1F", anchor="mm")
    cx = 640
    box(d, (cx - 360, 90, cx + 360, 170), "按评分排序取下一个候选（指定景点优先）", size=22)
    steps = [
        (210, "该景点当天闭馆？", "是：记 closed_on_date，跳过", "是"),
        (360, "开放窗口与每日时间窗有交集？", "否：记 outside_daily_window", "否"),
        (510, "游玩时长 + 用餐顺延 ≤ 当日窗口？", "否：记 too_long_for_window / does_not_fit_day", "否"),
        (660, "累计步行 ≤ max_walk_km？", "否：换下一个候选", "否"),
        (810, "当日条目数 < max_daily_items？", "否：结束当天排程", "否"),
    ]
    for i, (y, q, no_text, branch) in enumerate(steps):
        diamond(d, (cx, y + 55), 700, 100, q, size=20)
        box(d, (1130, y + 20, 1540, y + 90), no_text, fill=RED, outline="#C00000", size=18)
        d.line([(cx + 350, y + 55), (1130, y + 55)], fill="#C00000", width=3)
        d.text((960, y + 35), branch, font=font(18), fill="#C00000")
        if i < len(steps) - 1:
            arrow(d, (cx, y + 105), (cx, y + 150))
        else:
            arrow(d, (cx, y + 105), (cx, 900))
    box(d, (cx - 360, 900, cx + 360, 980), "接受该景点，写入当天 items/legs，更新步行与时间", fill=GREEN, outline="#548235", size=22)
    arrow(d, (cx, 980), (cx, 1030))
    box(d, (cx - 360, 1030, cx + 360, 1110), "所有指定景点均已排入？", size=22)
    box(d, (1130, 1030, 1540, 1110), "否：返回 409 + 冲突列表", fill=RED, outline="#C00000", size=18)
    d.line([(cx + 360, 1070), (1130, 1070)], fill="#C00000", width=3)
    d.text((960, 1048), "否", font=font(18), fill="#C00000")
    box(d, (cx - 360, 1150, cx + 360, 1225), "是：返回当天可执行行程（时间/路线/步行）", fill=GREEN, outline="#548235", size=20)
    arrow(d, (cx, 1110), (cx, 1150), label="是")
    img.save(ASSETS / "flow_m24.png", dpi=(200, 200))


def m51_flow():
    img = Image.new("RGB", (1700, 900), "white")
    d = ImageDraw.Draw(img)
    d.text((850, 40), "版本事务调度（M5.1）处理流程", font=font(34, True), fill="#1F1F1F", anchor="mm")
    box(d, (620, 110, 1080, 190), "接收版本操作请求（操作类型、版本号、条件）", size=22)
    diamond(d, (850, 300), 620, 120, "操作类型？", size=24)
    arrow(d, (850, 190), (850, 240))
    branches = [
        (120, 500, "保存新版本", "M5.2 版本保存\n分配 version_no\n写 request/plan 快照", GREEN),
        (620, 1000, "查看历史版本", "M5.3 版本查询\n读版本列表/完整方案", FILL),
        (1080, 1460, "重新生成", "M5.4 重新生成调度\n修改条件后回到 M0", "#FFF2CC"),
    ]
    for left, right, label, target, fill in branches:
        box(d, (left, 430, right, 520), label, fill=fill, size=21)
        arrow(d, (850, 360), ((left + right) / 2, 430), label=label[:2])
        box(d, (left, 580, right, 700), target, fill=fill, size=19)
        arrow(d, ((left + right) / 2, 520), ((left + right) / 2, 580))
    d.line([(1270, 700), (1270, 770), (1640, 770), (1640, 150), (1080, 150)], fill="#7030A0", width=3)
    arrow(d, (1110, 150), (1080, 150), color="#7030A0")
    d.text((1290, 735), "循环调用 M0，旧版本保留", font=font(18), fill="#7030A0")
    img.save(ASSETS / "flow_m51.png", dpi=(200, 200))


def result_wireframe():
    img = Image.new("RGB", (1500, 1000), "#F4F7FB")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1500, 70), fill="#0D1820")
    d.text((30, 35), "TravelMind  ·  第9组", font=font(26, True), fill="#E8A33D", anchor="lm")
    d.rectangle((0, 70, 230, 1000), fill="#101C26")
    for i, text in enumerate(["总览", "创建旅行", "我的方案", "住宿推荐"]):
        d.text((40, 140 + i * 70), text, font=font(24), fill="#C9D6DF")
    d.text((270, 110), "福州 · 3 天 · 2026-12-10 → 2026-12-12", font=font(30, True), fill="#14212B")
    d.text((270, 160), "方案 v2 · 完整方案 · 路线与天气来自高德", font=font(20), fill="#5B6B78")
    # summary cards
    for i, (label, value) in enumerate([("预计费用", "¥3,860"), ("预算差额", "¥1,140"), ("天气", "已取到预报"), ("版本", "v2")]):
        x = 270 + i * 300
        d.rounded_rectangle((x, 205, x + 270, 300), radius=12, fill="white", outline="#D7E0E8")
        d.text((x + 18, 225), label, font=font(18), fill="#5B6B78")
        d.text((x + 18, 255), value, font=font(24, True), fill="#14212B")
    # day card
    d.rounded_rectangle((270, 330, 1450, 840), radius=14, fill="white", outline="#D7E0E8")
    d.text((300, 355), "DAY 01  2026-12-10", font=font(22, True), fill="#E8A33D")
    d.rectangle((300, 400, 790, 780), fill="#DDE8E2", outline="#B9CCC1")
    d.text((545, 590), "静态顺序图 1 → 2 → 3", font=font(24), fill="#4A6B5A", anchor="mm")
    for i, (t, name) in enumerate([("09:00–10:30", "三坊七巷"), ("11:10–12:20", "林则徐纪念馆"), ("14:00–16:00", "福建博物院")]):
        y = 420 + i * 110
        d.ellipse((830, y, 866, y + 36), fill="#E8A33D")
        d.text((848, y + 18), str(i + 1), font=font(20, True), fill="#0D1820", anchor="mm")
        d.text((890, y - 4), name, font=font(24, True), fill="#14212B")
        d.text((890, y + 30), t + " · 开放时间已核", font=font(18), fill="#5B6B78")
    # toolbar
    d.rounded_rectangle((270, 870, 1450, 940), radius=10, fill="white", outline="#D7E0E8")
    for i, text in enumerate(["版本历史", "住宿推荐", "重新生成", "调整这天"]):
        d.rounded_rectangle((300 + i * 250, 885, 520 + i * 250, 925), radius=6, outline="#B9C8D4")
        d.text((410 + i * 250, 905), text, font=font(18), fill="#14212B", anchor="mm")
    img.save(ASSETS / "wire_result.png", dpi=(200, 200))


if __name__ == "__main__":
    overall_flow()
    m24_flow()
    m51_flow()
    result_wireframe()
    print("assets written", [p.name for p in ASSETS.glob("*.png")])
