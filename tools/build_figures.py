#!/usr/bin/env python3
"""Deterministic warm-paper storybook SVG generator for 《想想的中国文化与时间长河馆》."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SVG_DIR = ROOT / "book" / "assets" / "svg"

FONT = "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Noto Sans CJK SC', -apple-system, sans-serif"
INK = "#2B2D3C"
MUTED = "#5D6475"

TONES = {
    "blue": ("#EFF8FF", "#1D6FA5", "#0C4A6E"),
    "green": ("#ECFDF5", "#1F6E4A", "#065F46"),
    "amber": ("#FFFBEB", "#D97706", "#78350F"),
    "coral": ("#FFF1EC", "#C85A32", "#9A3412"),
    "purple": ("#F5F3FF", "#7C4DBA", "#4C1D95"),
    "teal": ("#ECFEFF", "#0891B2", "#155E75"),
}


class CultureCanvas:
    def __init__(
        self,
        fig_id: str,
        w: int = 860,
        h: int = 500,
        title: str = "",
        subtitle: str = "",
    ) -> None:
        self.fig_id = fig_id
        self.w = w
        self.h = h
        self.elems: list[str] = []
        self.text_boxes: list[tuple[float, float, float, float, str]] = []
        self.defs = [
            '<linearGradient id="paperBg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#FFFDF8"/><stop offset="55%" stop-color="#FAF3E3"/><stop offset="100%" stop-color="#F2E6CE"/></linearGradient>',
            '<radialGradient id="sunWashFine" cx="14%" cy="10%" r="62%"><stop offset="0%" stop-color="#FFF9E6" stop-opacity="0.9"/><stop offset="60%" stop-color="#FFF4D6" stop-opacity="0.22"/><stop offset="100%" stop-color="#FFF4D6" stop-opacity="0"/></radialGradient>',
            '<linearGradient id="skyWash" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#E0F2FE"/><stop offset="100%" stop-color="#BAE6FD"/></linearGradient>',
        ]
        self.elems.append(
            f'<rect x="0" y="0" width="{w}" height="{h}" rx="20" fill="url(#paperBg)" stroke="#D6C5A3" stroke-width="2"/>'
        )
        self.elems.append(
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="19" fill="url(#sunWashFine)"/>'
        )
        self.elems.append(
            f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" rx="14" fill="none" stroke="#E2D2B4" stroke-width="1.1" stroke-dasharray="6 4"/>'
        )
        if title:
            self.text(
                w / 2, 38, title, size=20, weight="800", fill="#9A3412", anchor="middle"
            )
        if subtitle:
            self.text(
                w / 2,
                62,
                subtitle,
                size=12.5,
                weight="500",
                fill=MUTED,
                anchor="middle",
            )

    def raw(self, svg: str) -> None:
        self.elems.append(svg)

    def card(
        self, x: float, y: float, w: float, h: float, tone: str = "blue", rx: int = 14
    ) -> None:
        bg, bd, _ = TONES[tone]
        self.elems.append(
            f'<rect x="{x + 2.5:.1f}" y="{y + 3.5:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="#7C5338" opacity="0.09"/>'
        )
        self.elems.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{bg}" stroke="{bd}" stroke-width="1.5"/>'
        )
        self.elems.append(
            f'<path d="M{x + rx:.1f},{y + 1.4:.1f} H{x + w - rx:.1f}" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round" opacity="0.78"/>'
        )

    def pill(
        self, cx: float, cy: float, label: str, tone: str = "blue", size: float = 12
    ) -> None:
        bg, bd, fg = TONES[tone]
        est_w = sum(size * (0.98 if ord(ch) > 127 else 0.56) for ch in label) + 22
        ph = size + 12
        self.elems.append(
            f'<rect x="{cx - est_w / 2:.1f}" y="{cy - ph / 2:.1f}" width="{est_w:.1f}" height="{ph:.1f}" '
            f'rx="{ph / 2:.1f}" fill="{bg}" stroke="{bd}" stroke-width="1.4"/>'
        )
        self.text(
            cx,
            cy + size * 0.35,
            label,
            size=size,
            weight="700",
            fill=fg,
            anchor="middle",
        )

    def text(
        self,
        x: float,
        y: float,
        s: str,
        size: float = 12,
        weight: str = "500",
        fill: str = INK,
        anchor: str = "start",
    ) -> None:
        self.elems.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family={FONT!r} font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>'
        )
        width_units = sum(1.02 if ord(ch) > 127 else 0.56 for ch in s) * size
        x2 = x + width_units
        if anchor == "middle":
            x1 = x - width_units / 2
            x2 = x + width_units / 2
        elif anchor == "end":
            x1 = x - width_units
            x2 = x
        else:
            x1 = x
        self.text_boxes.append((x1, y - size, x2, y + size * 0.35, s))

    def footer(self, s: str) -> None:
        self.text(
            self.w / 2,
            self.h - 18,
            s,
            size=10.5,
            weight="600",
            fill=MUTED,
            anchor="middle",
        )

    def lint(self) -> list[str]:
        errs = []
        for x1, y1, x2, y2, label in self.text_boxes:
            if x1 < -2 or x2 > self.w + 2 or y1 < -2 or y2 > self.h + 2:
                errs.append(f"text out of bounds: {label!r}")
        return errs

    def to_svg(self) -> str:
        defs = "".join(f"<defs>{d}</defs>" for d in self.defs) if self.defs else ""
        body = "".join(self.elems)
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img">{defs}{body}</svg>'


def fig_00_overview() -> CultureCanvas:
    c = CultureCanvas(
        "00-culture-time-overview",
        860,
        516,
        "想想的中国文化与时间长河馆全景路线",
        "12 节日 · 12 生肖 · 60 成语 · 20 神话 · 20 历史 · 16 古今对比",
    )
    rows = [
        (
            "🏮 中华节日馆",
            "12 个传统大节",
            "春节 · 元宵 · 清明 · 端午 · 中秋...",
            "coral",
        ),
        (
            "🐭 中国生肖馆",
            "12 个生肖小故事",
            "鼠 · 牛 · 虎 · 兔 · 龙 · 蛇 · 马 · 羊...",
            "amber",
        ),
        (
            "📜 中华成语馆",
            "60 句成语小故事",
            "愚公移山 · 塞翁失马 · 叶公好龙...",
            "purple",
        ),
        (
            "✨ 中华神话馆",
            "20 个神话小故事",
            "盘古 · 女娲 · 后羿 · 嫦娥 · 大禹...",
            "blue",
        ),
        (
            "📖 中华历史故事馆",
            "20 个真实历史趣事",
            "曹冲称象 · 司马光砸缸 · 张衡...",
            "green",
        ),
        (
            "⏳ 古今对比长廊",
            "16 张时间长河翻翻卡",
            "纸 vs 屏 · 毛笔 vs 键盘 · 书信...",
            "teal",
        ),
    ]
    for idx, (t, cap, desc, tone) in enumerate(rows):
        x = 36 + (idx % 2) * 400
        y = 84 + (idx // 2) * 136
        c.card(x, y, 384, 120, tone=tone)
        c.text(x + 18, y + 32, t, size=16, weight="800", fill=TONES[tone][2])
        c.text(x + 18, y + 56, cap, size=12, weight="600", fill=MUTED)
        c.text(x + 18, y + 82, desc, size=11.5, fill=INK)
    c.footer(
        "妈妈和孩子一起看 1 个节日、读 1 个生肖、讲 1 个故事，就是与中华文化温柔相遇"
    )
    return c


def fig_01_calendar() -> CultureCanvas:
    c = CultureCanvas(
        "01-festival-calendar",
        860,
        470,
        "12 个中国节日的「家庭小月历」",
        "每个月都有一个中华重要节日，标记起来，让孩子一年认识 12 个传统节！",
    )
    festivals = [
        ("🌱 立春", "2.3 或 2.4", "春回大地"),
        ("🧧 春节", "农历正月初一", "全家团圆"),
        ("🏮 元宵", "农历正月十五", "赏灯猜谜"),
        ("🌸 清明", "4.4 或 4.5", "缅怀祖先"),
        ("🐉 端午", "农历五月初五", "粽子龙舟"),
        ("🌌 七夕", "农历七月七日", "牛郎织女"),
        ("🥮 中秋", "农历八月十五", "好看月饼月亮"),
        ("🏔️ 重阳", "农历九月九日", "爬山送祝福"),
        ("🐟 立冬", "农历 9 月 22 或 23", "大地安静"),
        ("🍚 腊八", "农历腊月初八", "熬腊八粥"),
        ("❄️ 冬至", "12.21 或 22", "饺子团聚"),
        ("🎉 小年", "农历腊月 23 或 24", "大扫除"),
    ]
    for idx, (fest, date, word) in enumerate(festivals):
        col = idx % 4
        row = idx // 4
        x = 36 + col * 200
        y = 96 + row * 124
        c.card(x, y, 178, 108, tone=["coral", "amber", "purple", "teal"][row % 4])
        c.text(
            x + 89,
            y + 38,
            fest,
            size=13.5,
            weight="800",
            fill=TONES["coral"][2],
            anchor="middle",
        )
        c.text(x + 89, y + 62, date, size=11, fill=MUTED, anchor="middle")
        c.text(x + 89, y + 86, word, size=11, fill=INK, anchor="middle")
    c.footer("让想想找到她今年的「属相节日」，开始她与祖先的温柔相遇！")
    return c


def fig_02_solid_morals() -> CultureCanvas:
    c = CultureCanvas(
        "02-zodiac-morals",
        860,
        470,
        "12 生肖：每一个动物都把一个小智慧送给孩子",
        "从鼠的机灵到猪的归宿，12 个生肖教给孩子 12 件最温柔的事情！",
    )
    zodiac_data = [
        ("🐭 鼠", "智慧与灵巧"),
        ("🐮 牛", "诚实与勤劳"),
        ("🐯 虎", "勇气与小责任心"),
        ("🐰 兔", "优雅与温柔爱护"),
        ("🐉 龙", "伟大的文化图腾"),
        ("🐍 蛇", "细腻与敏锐"),
        ("🐴 马", "勇气与忠于追求"),
        ("🐑 羊", "温柔团结与分享"),
        ("🐵 猴", "智慧与小淘气"),
        ("🐔 鸡", "勤劳与小感恩"),
        ("🐶 狗", "诚实与忠诚"),
        ("🐷 猪", "知足与常乐"),
    ]
    for idx, (animal, moral) in enumerate(zodiac_data):
        col = idx % 4
        row = idx // 4
        x = 36 + col * 200
        y = 96 + row * 124
        c.card(x, y, 178, 108, tone=["amber", "coral", "purple", "teal"][row % 4])
        c.text(
            x + 89,
            y + 38,
            animal,
            size=13.5,
            weight="800",
            fill=TONES["amber"][2],
            anchor="middle",
        )
        c.text(x + 89, y + 70, moral, size=11.5, fill=INK, anchor="middle")
    c.footer("找到想想的属相并和他/她讨论：这个小生肖教给我们最大的智慧是什么？")
    return c


def fig_03_idiom_line() -> CultureCanvas:
    c = CultureCanvas(
        "03-idiom-board",
        860,
        470,
        "60 句经典成语的智慧故事面板",
        "由愚公移山到叶公好龙，每一句典籍成语都教给孩子人生的秘诀！",
    )
    idioms = [
        ("锲而不舍", "⛰️", "挖山不止"),
        ("塞翁失马", "🐴", "坏事潜藏好事"),
        ("南辕北辙", "🦊", "方向错误路没有"),
        ("井底之蛙", "🐸", "骄傲与渺小"),
        ("守株待兔", "🐰", "好运不会天天来"),
        ("亡羊补牢", "🚪", "及时阻止出错"),
        ("画龙点睛", "🐉", "重要的小事让生命生动"),
        ("掩耳盗铃", "👂", "欺骗自己的内心无效"),
        ("对牛弹琴", "🐮", "对象错误也不能成功"),
        ("三人成虎", "🐯", "见多不一定真"),
        ("孔融让梨", "🍐", "为父母舍弃"),
        ("背水一战", "🌊", "绝境奋战"),
    ]
    for idx, (idiom, emoji, moral) in enumerate(idioms):
        col = idx % 4
        row = idx // 4
        x = 36 + col * 200
        y = 96 + row * 124
        c.card(x, y, 178, 108, tone=["purple", "coral", "amber", "teal"][row % 4])
        c.text(
            x + 89,
            y + 36,
            f"{emoji} {idiom}",
            size=13,
            weight="800",
            fill=TONES["purple"][2],
            anchor="middle",
        )
        c.text(x + 89, y + 70, moral, size=11, fill=INK, anchor="middle")
    c.footer(
        "和爸爸妈妈一起完成：今天选一句成语，给爸爸妈妈讲一个人生故事并把它带出生活！"
    )
    return c


def fig_04_chinese_year() -> CultureCanvas:
    c = CultureCanvas(
        "04-chinese-year-circle",
        860,
        470,
        "中国式的一年：4 个季节和 24 个节气",
        "从立春到大寒，用一幅图带孩子看懂一年的时间走行！",
    )
    seasons = [
        ("🌸 春季（立春 – 雨水）", "立春 · 雨水 · 惊蛰 · 春分 · 清明 · 谷雨", "green"),
        ("☀️ 夏季（立夏 – 大暑）", "立夏 · 小满 · 芒种 · 夏至 · 小暑 · 大暑", "amber"),
        ("🍂 秋季（立秋 – 霜降）", "立秋 · 处暑 · 白露 · 秋分 · 寒露 · 霜降", "coral"),
        ("❄️ 冬季（立冬 – 大寒）", "立冬 · 小雪 · 大雪 · 冬至 · 小寒 · 大寒", "blue"),
    ]
    for idx, (season, jieqi, tone) in enumerate(seasons):
        col = idx % 2
        row = idx // 2
        x = 36 + col * 400
        y = 96 + row * 160
        c.card(x, y, 384, 144, tone=tone)
        c.text(x + 18, y + 34, season, size=15, weight="800", fill=TONES[tone][2])
        c.text(x + 18, y + 70, jieqi[:24], size=12, fill=INK)
        c.text(x + 18, y + 90, jieqi[24:], size=12, fill=INK)
    c.card(36, 404, 788, 60, tone="teal")
    c.text(
        430,
        440,
        "二十四节气是中华传统的天气预报，也是中华 2000 多年农业科学的证明！",
        size=13.5,
        weight="800",
        fill="#155E75",
        anchor="middle",
    )
    c.footer(
        "每年 24 个日子，妈妈和孩子可以一起看看今天的节气名，从一片菜叶里读懂中国的温柔！"
    )
    return c


def fig_05_celebration_time() -> CultureCanvas:
    c = CultureCanvas(
        "05-chinese-food-story",
        860,
        470,
        "12 个节日的中华美食故事",
        "每一个节日都有一样美食，把中国祖先的味道传给下一代！",
    )
    pairs = [
        ("饺子", "鲜肉白菜", "暖白", "春节"),
        ("汤圆", "黑芝麻馅", "雪白", "元宵"),
        ("青团", "艾草豆沙", "青绿", "清明"),
        ("粽子", "糯米红枣", "竹青", "端午"),
        ("月饼", "莲蓉豆沙", "金黄", "中秋"),
        ("重阳糕", "红枣核桃", "暖棕", "重阳"),
        ("腊八粥", "八宝谷物", "红润", "腊八"),
        ("糖瓜粘", "麦芽芝麻", "琥珀", "小年"),
    ]
    for idx, (name, ingredients, color, festival) in enumerate(pairs):
        col = idx % 4
        row = idx // 4
        x = 36 + col * 200
        y = 96 + row * 168
        c.card(x, y, 178, 152, tone=["coral", "amber", "purple", "teal"][col % 4])
        c.text(
            x + 89,
            y + 38,
            name,
            size=14,
            weight="800",
            fill=TONES["coral"][2],
            anchor="middle",
        )
        c.text(x + 89, y + 70, ingredients[:10], size=11, fill=INK, anchor="middle")
        c.text(x + 89, y + 90, ingredients[10:20], size=11, fill=INK, anchor="middle")
        c.text(x + 89, y + 122, f"🏮 {festival}", size=11, fill=MUTED, anchor="middle")
    c.footer("让孩子一起闻香、揉面、品尝节日味道，味蕾记住的温暖会陪伴她一生！")
    return c


def fig_06_time_axis() -> CultureCanvas:
    c = CultureCanvas(
        "06-time-long-river",
        860,
        470,
        "古今对比长廊：16 张时间长河翻翻卡",
        "一张纸盖住电子屏，让孩子亲手触摸中华文化的时间感与礼仪对比！",
    )
    cards = [
        ("纸 📜", "屏 📱"),
        ("针线 🧵", "耳机 🎧"),
        ("毛笔 🖊️", "键盘 ⌨️"),
        ("油灯 🕯️", "电灯 💡"),
        ("走路 🚶", "汽车 🚗"),
        ("马车 🐎", "高铁 🚄"),
        ("手洗 🧺", "洗衣机 🌀"),
        ("柴火 🔥", "煤气 💨"),
        ("书信 📜", "短信 💬"),
        ("木弓 🏹", "步枪 🔫"),
        ("算盘 🧮", "计算器 📱"),
        ("烽火 🚩", "卫星 🛰️"),
    ]
    for idx, (ancient, modern) in enumerate(cards):
        col = idx % 4
        row = idx // 4
        x = 36 + col * 200
        y = 96 + row * 118
        c.card(x, y, 178, 96, tone=["purple", "coral", "amber", "teal"][row % 4])
        c.text(
            x + 89,
            y + 32,
            ancient,
            size=13,
            weight="800",
            fill=TONES["coral"][2],
            anchor="middle",
        )
        c.text(
            x + 89,
            y + 62,
            modern,
            size=13,
            weight="800",
            fill=TONES["blue"][2],
            anchor="middle",
        )
    c.footer(
        "通过古今对比翻开卡片，孩子不仅认识到中华文化的源流，更理解到发展的意义与价值感！"
    )
    return c


def fig_07_zodiac_shop() -> CultureCanvas:
    c = CultureCanvas(
        "07-zodiac-year-shop",
        860,
        470,
        "生肖小店铺：寻找想想和妈妈 / 爸爸的属相",
        "从下表找你和妈妈的生肖，然后和他们在家庭里拥抱这一天！",
    )
    zodiacs = [
        "鼠 2020",
        "牛 2021",
        "虎 2022",
        "兔 2023",
        "龙 2024",
        "蛇 2025",
        "马 2026",
        "羊 2027",
        "猴 2028",
        "鸡 2029",
        "狗 2030",
        "猪 2031",
    ]
    for idx, z in enumerate(zodiacs):
        col = idx % 4
        row = idx // 4
        x = 36 + col * 200
        y = 96 + row * 108
        c.card(x, y, 178, 92, tone=["amber", "coral", "purple", "teal"][row % 4])
        c.text(
            x + 89,
            y + 36,
            z,
            size=13,
            weight="800",
            fill=TONES["amber"][2],
            anchor="middle",
        )
        c.text(x + 89, y + 64, "（出生年）", size=10.5, fill=MUTED, anchor="middle")
    c.footer("找到想想、妈妈、爸爸的属相！它的特征是什么？")
    return c


def fig_08_dream_year() -> CultureCanvas:
    c = CultureCanvas(
        "08-year-dream-lantern",
        860,
        470,
        "春节是中国人最大的「温柔跨年仪式」",
        "一起来一夜间看春晚、点品牌、收压岁钱，让全家的爱都可以归结!",
    )
    acts = [
        ("🧧 除夕（夜晚）", "年夜饭 + 看春晚", "全家人团聚一起"),
        ("🌟 初一（亮白天）", "给爷爷拜年 + 收压岁钱", "第一时刻给孩子送礼"),
        ("🏮 初七（亮白天）", "放烟花 + 吃汤圆", "扫除新年的光芒"),
        ("🦉 十五（亮黑夜）", "点花灯 + 看灯谜", "对家里的小朋友有缘"),
    ]
    for idx, (day, acts_str, core) in enumerate(acts):
        col = idx % 2
        row = idx // 2
        x = 36 + col * 400
        y = 96 + row * 160
        c.card(x, y, 384, 144, tone=["coral", "amber", "purple", "teal"][idx])
        c.text(x + 18, y + 32, day, size=15, weight="800", fill=TONES["coral"][2])
        c.text(x + 18, y + 66, acts_str, size=12.5, fill=INK)
        c.text(x + 18, y + 96, core, size=12, fill=MUTED)
    c.footer("让孩子参与每一个做蛋糕的习俗！")
    return c


def fig_09_tonight_heritage() -> CultureCanvas:
    c = CultureCanvas(
        "09-family-heritage",
        860,
        470,
        "今晚 3 分钟中华文化奇妙夜",
        "睡前 15 分钟，让孩子与爸爸妈妈一同探索中华文化的根脉！",
    )
    steps = [
        ("1️⃣ 第 1 分钟", "看：今晚是孩子属相的节日？翻开 12 生肖讲解图", "teal"),
        ("2️⃣ 第 2 分钟", "读：从 FIG 03 选一句本周的成语，想象妈妈讲寓言故事", "coral"),
        (
            "3️⃣ 第 3 分钟",
            "想：孩子表演一次属于自己生肖属相的个性（鼠的机灵、虎的勇气...）",
            "purple",
        ),
    ]
    for idx, (step, desc, tone) in enumerate(steps):
        y = 96 + idx * 92
        c.card(36, y, 788, 84, tone=tone)
        c.text(56, y + 30, step, size=14.5, weight="800", fill=TONES[tone][2])
        c.text(56, y + 60, desc, size=12.5, fill=INK)
    c.card(36, 396, 788, 60, tone="amber")
    c.text(
        430,
        432,
        "坚持 21 天，孩子会记住名字相关生肖成语，并能讲述其内藏的文化智慧！",
        size=13.5,
        weight="800",
        fill="#78350F",
        anchor="middle",
    )
    c.footer("每天 3 分钟，让孩子从心里爱上中华的根！")
    return c


BUILDERS = [
    ("00-culture-time-overview.svg", fig_00_overview),
    ("01-festival-calendar.svg", fig_01_calendar),
    ("02-zodiac-morals.svg", fig_02_solid_morals),
    ("03-idiom-board.svg", fig_03_idiom_line),
    ("04-chinese-year-circle.svg", fig_04_chinese_year),
    ("05-chinese-food-story.svg", fig_05_celebration_time),
    ("06-time-long-river.svg", fig_06_time_axis),
    ("07-zodiac-year-shop.svg", fig_07_zodiac_shop),
    ("08-year-dream-lantern.svg", fig_08_dream_year),
    ("09-family-heritage.svg", fig_09_tonight_heritage),
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    SVG_DIR.mkdir(parents=True, exist_ok=True)
    all_errs: list[str] = []
    stale: list[str] = []
    for fname, fn in BUILDERS:
        canvas = fn()
        all_errs.extend(canvas.lint())
        svg = canvas.to_svg()
        dest = SVG_DIR / fname
        if args.check:
            if not dest.exists() or dest.read_text(encoding="utf-8") != svg:
                stale.append(fname)
        else:
            dest.write_text(svg, encoding="utf-8")
    from build_card_art import build_all_cards

    card_stale, card_total = build_all_cards(check=args.check)
    stale.extend(card_stale)
    if all_errs:
        for e in all_errs:
            print("SVG LINT FAIL:", e, file=sys.stderr)
        return 1
    if stale:
        print("SVG STALE:", ", ".join(stale), file=sys.stderr)
        return 1
    print(
        f"OK: {len(BUILDERS)} culture-time storybook SVGs + {card_total} card SVGs verified with 0 lint issues."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
