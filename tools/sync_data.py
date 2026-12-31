#!/usr/bin/env python3
"""Sync data/culture.json into 18 book/*.md chapters + playground/data.js."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from culture_depth import (
    SOLAR_TERMS_24,
    render_ch01_guide,
    render_ch04_foods,
    render_ch17_solar_terms,
    render_ch18_rituals,
)
from culture_enrich import template_enrichment
from culture_groups import HISTORY_GROUPS, IDIOM_GROUPS, MYTH_GROUPS

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BOOK_DIR = ROOT / "book"
PG_DIR = ROOT / "playground"


def _card_rel(prefix: str, item_id: str) -> str:
    """Prefer upgraded mineral-watercolor WebP when present, else fall back to SVG."""
    webp = BOOK_DIR / "assets" / "cards" / f"{prefix}-{item_id}.webp"
    ext = "webp" if webp.is_file() else "svg"
    return f"assets/cards/{prefix}-{item_id}.{ext}"


IDIOM_GROUP_BLURB = {
    "persistence": "陪孩子感受恒心、担当与勇气。",
    "wisdom": "教孩子看清方向、开阔眼界与换位思考。",
    "character": "教孩子真诚友善、实事求是与谦虚待人。",
    "learning": "陪孩子体会读书的乐趣与勤学的好习惯。",
    "nature": "陪孩子在动物与自然的小故事里学会看世界。",
}

MYTH_GROUP_BLURB = {
    "creation": "从开天辟地到日月星辰，听古人用想象解释世界从哪里来。",
    "heroes": "从治水英雄到八仙过海，听古人把勇气、善良与智慧讲成传说。",
}

HISTORY_GROUP_BLURB = {
    "wisdom": "从曹冲称象到蔡伦造纸，看真实历史里的聪明脑袋怎样解决问题。",
    "courage": "从张骞出使到玄奘西行，看真实历史里的人们怎样勇敢走向远方。",
}


def _display_names(culture: dict) -> dict[str, str]:
    names: dict[str, str] = {}
    for key, field in (
        ("festivals", "name"),
        ("zodiac", "name"),
        ("idioms", "idiom"),
        ("myths", "name"),
        ("history", "title"),
        ("time_cards", "title"),
    ):
        for it in culture[key]:
            names[it["id"]] = it[field]
    return names


def _looks_str(en: dict, names: dict[str, str] | None) -> str:
    looks = en.get("lookalikes") or []
    if not looks:
        return "（本卷内对照待补全）"
    lookup = names or {}
    return "、".join(f"《{lookup.get(x, x)}》" for x in looks)


def _clean_sister_link(raw: str, self_repo: str = "xiangxiang-culture-time") -> str:
    """Drop self-referential links back to this pavilion."""
    if not raw:
        return ""
    kept = [
        part.strip()
        for part in raw.split("｜")
        if part.strip() and f"/{self_repo}/" not in part
    ]
    return " ｜ ".join(kept)


def _ext_note(title: str, lines: list[str]) -> str:
    body = "\n".join(f"    {line}" for line in lines)
    return f'\n??? note "{title}"\n\n{body}'


def _qa_html(en: dict) -> str:
    qa = en.get("parent_qa", {})
    if not (isinstance(qa, dict) and qa.get("options") and len(qa["options"]) == 3):
        return ""
    letters = ["A", "B", "C"]
    ans_idx = qa.get("answer", 0)
    return (
        chr(10)
        + '??? tip "🎯 亲子小问答：'
        + qa["q"]
        + '"'
        + chr(10)
        + "    选项："
        + " ｜ ".join(f"{letters[i]}. {o}" for i, o in enumerate(qa["options"]))
        + chr(10)
        + chr(10)
        + f"    **答案**：**{letters[ans_idx]}. {qa['options'][ans_idx]}** — {qa.get('explain', '')}"
    )


def render_festival(f: dict, names: dict[str, str] | None = None) -> str:
    en = template_enrichment(f, "festival")
    looks_str = _looks_str(en, names)
    qa_html = _qa_html(en)
    ext_lines = [
        f"- **🌏 节日氛围**：{en['habitat']}",
        f"- **📜 时代背景**：{en['era_background']}",
        f"- **✨ 哇！冷知识**：{f['fun_fact']}",
        "- **🔍 放大镜 3 个特征**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 诗与节日**：{en['poem_or_song']}",
        f"- **🛡️ 节日礼仪**：{en['safety_tip']}",
        f"- **👀 同款对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_html = _ext_note("📖 给妈妈的延伸 · 节日典故、古诗与礼仪", ext_lines)
    return f"""## {f["code"]} · {f["name"]}（{f["lunar_date"]}）

<div class="enc-card" markdown="1">
![{f["name"]}]({_card_rel("festival", f["id"])})

<div class="enc-meta">
  <span class="enc-pill">🏮 {f["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">📅 {f["lunar_date"]}</span>
  <span class="enc-pill">🍽️ {f["food"]}</span>
</div>

- **👶 3 岁指着看**：{f["age3"]}
- **🤔 4 岁为什么**：{f["age4"]}
- **🔬 5–6 岁小科学家**：{f["age5"]}
- **🎨 亲子手工**：{en["hands_on"]}
</div>
{ext_html}
{qa_html}
"""


def render_zodiac(z: dict, names: dict[str, str] | None = None) -> str:
    en = template_enrichment(z, "zodiac")
    looks_str = _looks_str(en, names)
    qa_html = _qa_html(en)
    ext_lines = [
        f"- **🌏 生肖氛围**：{en['habitat']}",
        f"- **📜 时代背景**：{en['era_background']}",
        f"- **✨ 哇！冷知识**：{z['fun_fact']}",
        "- **🔍 放大镜 3 个特征**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 诗与生肖**：{en['poem_or_song']}",
        f"- **🛡️ 生肖礼仪**：{en['safety_tip']}",
        f"- **👀 同款对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_lines.append(f"- *出生年份参考：{z['year_cycle']}*")
    ext_html = _ext_note("📖 给妈妈的延伸 · 生肖典故、诗词与年份", ext_lines)
    return f"""## {z["code"]} · {z["name"]}（{z["emoji"]}）

<div class="enc-card" markdown="1">
![{z["name"]}]({_card_rel("zodiac", z["id"])})

<div class="enc-meta">
  <span class="enc-pill">{z["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">🌈 {z["color_word"]}</span>
</div>

- **👶 3 岁指着看**：{z["age3"]}
- **🤔 4 岁为什么**：{z["age4"]}
- **🔬 5–6 岁小科学家**：{z["age5"]}
- **🧠 成长启发**：{z["moral_lesson"]}
- **🎨 亲子手工**：{en["hands_on"]}
</div>
{ext_html}
{qa_html}
"""


def render_idiom(s: dict, names: dict[str, str] | None = None) -> str:
    en = template_enrichment(s, "idiom")
    looks_str = _looks_str(en, names)
    qa_html = _qa_html(en)
    ext_lines = [
        f"- **📜 典籍与时代**：{en['era_background']}",
        "- **🔍 放大镜 3 个看点**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 诗与成语**：{en['poem_or_song']}",
        f"- **🛡️ 使用小提醒**：{en['safety_tip']}",
        f"- **👀 同款对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_html = _ext_note("📖 给妈妈的延伸 · 出处、诗句与对照", ext_lines)
    return f"""## {s["code"]} · {s["idiom"]}（{s["source_dynasty"]}）

<div class="enc-card" markdown="1">
![{s["idiom"]}]({_card_rel("idiom", s["id"])})

<div class="enc-meta">
  <span class="enc-pill">{s["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">📜 出自{s["source_dynasty"]}</span>
</div>

- **👶 一句话画面**：{s["age3_meaning"]}
- **📖 寓言小故事**：{s["fable_story"]}
- **🧠 温柔启发**：{s["moral_lesson"]}
- **🎨 亲子游戏**：{en["hands_on"]}
</div>
{ext_html}
{qa_html}
"""


def render_myth(m: dict, names: dict[str, str] | None = None) -> str:
    en = template_enrichment(m, "myth")
    looks_str = _looks_str(en, names)
    qa_html = _qa_html(en)
    ext_lines = [
        f"- **📜 典籍与时代**：{en['era_background']}",
        "- **🔍 放大镜 3 个看点**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 诗与神话**：{en['poem_or_song']}",
        f"- **🛡️ 讲述小提醒**：{en['safety_tip']}",
        f"- **👀 同款对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_html = _ext_note("📖 给妈妈的延伸 · 典籍、诗句与对照", ext_lines)
    return f"""## {m["code"]} · {m["name"]}（{m["source"]}）

<div class="enc-card" markdown="1">
![{m["name"]}]({_card_rel("myth", m["id"])})

<div class="enc-meta">
  <span class="enc-pill">{m["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">📖 出自{m["source"]}</span>
  <span class="enc-pill">🌈 {m["color_word"]}</span>
</div>

- **👶 一句话画面**：{m["age3"]}
- **📖 神话小故事**：{m["story"]}
- **🧠 温柔启发**：{m["moral_lesson"]}
- **🎨 亲子游戏**：{en["hands_on"]}
</div>
{ext_html}
{qa_html}
"""


def render_history(h: dict, names: dict[str, str] | None = None) -> str:
    en = template_enrichment(h, "history")
    looks_str = _looks_str(en, names)
    qa_html = _qa_html(en)
    ext_lines = [
        f"- **📜 时代背景**：{en['era_background']}",
        "- **🔍 放大镜 3 个看点**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 诗与历史**：{en['poem_or_song']}",
        f"- **🛡️ 讲述小提醒**：{en['safety_tip']}",
        f"- **👀 同款对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_html = _ext_note("📖 给妈妈的延伸 · 时代背景、诗句与对照", ext_lines)
    return f"""## {h["code"]} · {h["title"]}（{h["era"]}）

<div class="enc-card" markdown="1">
![{h["title"]}]({_card_rel("history", h["id"])})

<div class="enc-meta">
  <span class="enc-pill">{h["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">🏯 {h["era"]}</span>
  <span class="enc-pill">🌈 {h["color_word"]}</span>
</div>

- **👶 一句话画面**：{h["age3"]}
- **📖 历史小故事**：{h["story"]}
- **🧠 温柔启发**：{h["moral_lesson"]}
- **🎨 亲子游戏**：{en["hands_on"]}
</div>
{ext_html}
{qa_html}
"""


def render_time_card(t: dict, names: dict[str, str] | None = None) -> str:
    en = template_enrichment(t, "time_card")
    looks_str = _looks_str(en, names)
    qa_html = _qa_html(en)
    ext_lines = [
        f"- **📜 演变背景**：{en['era_background']}",
        "- **🔍 放大镜 3 个看点**：",
        *[f"    - {x}" for x in en.get("magnifier_3", [])],
        f"- **🎵 诗与古今**：{en['poem_or_song']}",
        f"- **🛡️ 古今文明**：{en['safety_tip']}",
        f"- **👀 同款对照**：{looks_str}",
    ]
    sister = _clean_sister_link(en.get("sister_link", ""))
    if sister:
        ext_lines.append(f"- **📚 姐妹馆互链**：{sister}")
    ext_html = _ext_note("📖 给妈妈的延伸 · 演变背景与古诗", ext_lines)
    return f"""## {t["code"]} · {t["title"]}（{t["flip_label"]}）

<div class="enc-card" markdown="1">
![{t["title"]}]({_card_rel("time", t["id"])})

<div class="enc-meta">
  <span class="enc-pill">{t["flip_label"].split(" vs ")[0]}</span>
  <span class="enc-pill enc-pill-warm">{t["flip_label"].split(" vs ")[1]}</span>
</div>

{t["description"]}

- **🎨 亲子手工**：{en["hands_on"]}
</div>
{ext_html}
{qa_html}
"""


def _chapter_toc(culture: dict) -> list[tuple[str, str, str, str, int]]:
    festivals = culture["festivals"]
    spring_summer = [
        f
        for f in festivals
        if f["name"].startswith(("春节", "元宵", "清明", "端午", "立春"))
    ]
    rows: list[tuple[str, str, str, str, int]] = [
        (
            "02-festivals-spring.md",
            "CULT-02",
            "中华节日与美食",
            "春夏天节日：春节 · 元宵 · 清明 · 端午 · 立春",
            len(spring_summer),
        ),
        (
            "03-festivals-autumn-winter.md",
            "CULT-03",
            "中华节日与美食",
            "秋冬天节日：七夕 · 中秋 · 重阳 · 腊八 · 小年 · 除夕 · 冬至",
            len(festivals) - len(spring_summer),
        ),
        (
            "04-festival-foods.md",
            "CULT-04",
            "中华节日与美食",
            "12 个节日的中华美食故事",
            len(festivals),
        ),
        (
            "05-zodiac-stories.md",
            "CULT-05",
            "中国生肖馆",
            "生肖小动物鼠牛虎兔龙蛇的双面故事",
            6,
        ),
        (
            "06-zodiac-stories-2.md",
            "CULT-06",
            "中国生肖馆",
            "生肖小动物马羊猴鸡狗猪的双面故事",
            6,
        ),
    ]
    for g in IDIOM_GROUPS:
        rows.append(
            (
                g["file"],
                g["code"],
                g["stage"],
                f"{g['title']}（{len(g['ids'])} 句成语）",
                len(g["ids"]),
            )
        )
    for g in MYTH_GROUPS:
        rows.append(
            (
                g["file"],
                g["code"],
                g["stage"],
                f"{g['title']}（{len(g['ids'])} 个神话）",
                len(g["ids"]),
            )
        )
    for g in HISTORY_GROUPS:
        rows.append(
            (
                g["file"],
                g["code"],
                g["stage"],
                f"{g['title']}（{len(g['ids'])} 个历史故事）",
                len(g["ids"]),
            )
        )
    rows.extend(
        [
            (
                "16-time-long-river.md",
                "CULT-16",
                "时间长河与节气",
                "16 张时间长河翻翻卡",
                len(culture["time_cards"]),
            ),
            ("17-year-cycle.md", "CULT-17", "时间长河与节气", "24 节气的小小年华", 24),
            (
                "18-today-cut.md",
                "CULT-18",
                "时间长河与节气",
                "每月小种植：节日纪念 · 生肖追踪 · 早安成语",
                12,
            ),
        ]
    )
    return rows


def render_readme(culture: dict) -> str:
    idioms = culture["idioms"]
    myths = culture["myths"]
    history = culture["history"]
    time_cards = culture["time_cards"]
    rows = [
        "| CULT-01 | 指南 | [3–6 岁认识中华文化是「传承，更是爱的样子」](01-how-to-chinese-culture.md) | 方法论 |",
    ]
    for fname, code, stage, title, cnt in _chapter_toc(culture):
        rows.append(f"| {code} | {stage} | [{title}]({fname}) | {cnt} 件 |")
    total_chapters = 1 + len(_chapter_toc(culture))
    return "\n".join(
        [
            f"""# CULT-00｜想想的中国文化与时间长河馆

> 献给**想想妈妈**和**想想**的 3–6 岁中华文化启蒙知识库（**电子书给父母查典故与方法，游乐场给孩子直接玩**）：**12 个传统节日** + **12 只生肖双面故事** + **{len(idioms)} 句经典成语寓言** + **{len(myths)} 个中华神话故事** + **{len(history)} 个真实历史趣味故事** + **{len(time_cards)} 张古今对比翻翻卡**，配备护眼零广告的 **[想想的中国传统小宇宙游乐场](playground/)**（节日速览 · 生肖年份店 · 横向时间长河轴 · 成语故事抢答 · **3 步复述练表达** · A4 打印中心）。

![想想的中国文化与时间长河馆全景路线](assets/svg/00-culture-time-overview.svg)

!!! tip "🗺️ 本馆在「幼儿园 3 年学前规划」中的专属担当"
    - **语文表达输出（小班下→大班）**：60 个成语 + 20 个神话 + 20 个历史故事，每篇都配「3 步复述小脚手架」，把每天绘本/故事输入自然转化成口头表达。
    - **品格与社交底色（中班巩固）**：借《孔融让梨》《曾子杀猪》等故事，潜移默化滋养「尊老爱幼、真诚善良、不欺凌弱小」。
    - **大班古诗与节气衔接**：24 节气与节日古诗童谣，和大班「小学一二年级必背古诗」自然呼应。

## 全书目录（{total_chapters} 篇 · 12 节日 + 12 生肖 + {len(idioms)} 成语 + {len(myths)} 神话 + {len(history)} 历史 + {len(time_cards)} 古今对比）

| 编号 | 分卷 | 章节标题 | 收录 |
|---|---|---|---|""",
            *rows,
            "",
            "## 方法、传承与隐私底线",
            "",
            "- **寓教于乐与温柔传承**：本馆从典籍原典、民间传说与历史故事三重视角出发，陪孩子熟悉传统节日、生肖故事、经典成语、中华神话与历史趣事，在陪伴里体会中华文化的温度。",
            "- **尊重想象与科学边界**：神话与传说作为先民对自然与世界的美好想象来讲述，既保护孩子的想象力，也分清故事与科学常识；历史故事则来自真实典籍与人物。",
            "- **尊重多元生活习惯**：本馆聚焦传统岁时节令与典籍寓言，不强加特定观念，温柔尊重每个家庭的过节习惯。",
            "- **零上传家庭隐私**：想想和爸爸妈妈的属相与收藏记录全部只存自家本机（`localStorage`），支持随时离线打开。",
            "- **护眼舒适阅读**：支持无波点暖纸 / 暖杏护眼 / 柔和暗夜三色温、三档字号、专注阅读模式与 15 分钟温柔护眼提醒。",
            "",
            "## 每日小仪式（睡前 3 分钟）",
            "",
            "1. **看**：这个月最接近哪个传统节日或节气？一起看看它的节令美食与手工。",
            "2. **读**：从中华成语馆、中华神话馆或中华历史故事馆选 1 个故事，讲完 1 分钟小故事再答 1 道亲子小问答。",
            "3. **演**：请孩子表演一个小动物生肖动作（小老鼠的机灵、小老虎的勇敢、小兔子的温柔……）。",
            "",
            "坚持 21 天，孩子会记住全家人的属相与几十个经典成语、神话和历史故事，还能用自己的话复述给爷爷奶奶听！",
        ]
    )


def render_ch01() -> str:
    return """# CULT-01｜指南｜3–6 岁认识中华文化是「传承，更是爱的样子」

> 「妈妈，为什么我们每年过年都要贴红红的窗花和春联？」「因为这是我们对新年的祝福，也是代代相传了几千年的家庭仪式！」——最好的中华文化启蒙，不是让孩子死记硬背，而是每天睡前共读 1 个温暖小故事，在饭桌与节令里感受爱与传承。

![引导页](assets/svg/00-culture-time-overview.svg)

## 1. 三岁、四岁、五六岁怎么用这套馆？

- **3 岁（从具象与画面开始）**：每天只看 2 张节日或生肖卡，指着灯笼说「灯笼」、指着月亮说「月亮」、指着汤圆说「汤圆」，先爱上热闹温暖的氛围。
- **4 岁（听故事与认属相）**：开始听 12 生肖双面故事和简短的成语寓言，记住爸爸妈妈和自己的属相，懂得「小牛勤劳、小虎勇敢、小兔温柔」。
- **5–6 岁（理解古今与思考寓意）**：玩一玩「古今对比长廊」（竹简 vs 书本、马车 vs 高铁），再一起聊聊《塞翁失马》《盲人摸象》《三人成虎》里的生活小智慧。

## 2. 这套馆的「5 条家长使用原则」

1. **从具象开始**：每念一张节日卡或成语故事，先和孩子一起找画面里的关键物件——月亮、龙舟、大象、竹简、马车。
2. **不强迫背诵默写**：每天 15 分钟以内，3–6 岁重在听懂故事画面和生活道理，不拿识字量考孩子。
3. **温柔分清传说与常识**：告诉孩子神话与寓言是古人留给我们的想象礼物，既好玩又能带来启发。
4. **把成语用在温柔的日常里**：不用成语来批评说教，而是在拼积木坚持完成时夸一句「哇，像愚公移山一样有恒心！」。
5. **把节日过成全家的温暖记忆**：包一顿饺子、做一盏红纸灯笼、给爷爷奶奶写一张祝福卡——家庭的陪伴本身，就是中华文化最动人的传承。

![节日小月历](assets/svg/01-festival-calendar.svg)

## 3. 今晚 3 分钟中华小仪式

1. **看**：看看今晚靠近哪个传统节日或节气。
2. **读**：从中华成语馆选 1 句经典成语，讲完故事再一起点开亲子小问答。
3. **演**：和孩子一起演一演故事里最有趣的一个小动作。

坚持 21 天，孩子会把传统节日、生肖与成语变成自己最熟悉的童年记忆！
"""


def _group_chapter(
    group: dict,
    items: list[dict],
    renderer,
    names: dict[str, str],
    blurb: str,
    title_field: str,
    image: str,
) -> str:
    lead = " · ".join(x[title_field] for x in items[:4])
    return (
        f"# {group['code']}｜{group['stage']}｜{group['title']}：{lead}\n\n"
        f"![{group['title']}]({image})\n\n"
        f"> 本章收录 **{len(items)} 个{group['title']}故事**（{lead} 等），{blurb}\n\n"
        + "\n".join(renderer(x, names) for x in items)
    )


def render_outputs() -> dict[Path, str]:
    culture = json.loads((DATA_DIR / "culture.json").read_text(encoding="utf-8"))
    names = _display_names(culture)
    festivals = culture["festivals"]
    zodiac = culture["zodiac"]
    idioms = culture["idioms"]
    myths = culture["myths"]
    history = culture["history"]
    time_cards = culture["time_cards"]

    outputs: dict[Path, str] = {
        BOOK_DIR / "README.md": render_readme(culture),
        BOOK_DIR / "01-how-to-chinese-culture.md": render_ch01_guide(),
    }

    # 02-03 festival chapters
    spring_summer = [
        f
        for f in festivals
        if f["name"].startswith(("春节", "元宵", "清明", "端午", "立春"))
    ]
    autumn_winter = [
        f
        for f in festivals
        if not f["name"].startswith(("春节", "元宵", "清明", "端午", "立春"))
    ]
    outputs[BOOK_DIR / "02-festivals-spring.md"] = (
        "# CULT-02｜中华节日与美食｜春夏节日：春节 · 元宵 · 清明 · 端午 · 立春\n\n"
        f"![中华节日](assets/svg/01-festival-calendar.svg)\n\n"
        f"> 本章收录 **{len(spring_summer)} 个春夏天节日**，与孩子一起：贴对联、看灯笼、缅怀祖先、赛龙舟、吃春卷！\n\n"
        + "\n".join(render_festival(f, names) for f in spring_summer)
    )
    outputs[BOOK_DIR / "03-festivals-autumn-winter.md"] = (
        "# CULT-03｜中华节日与美食｜秋冬节日：七夕 · 中秋 · 重阳 · 腊八 · 小年 · 除夕 · 冬至\n\n"
        f"![中华节日](assets/svg/01-festival-calendar.svg)\n\n"
        f"> 本章收录 **{len(autumn_winter)} 个秋冬天节日**，秋：星月相会、重阳爬山；冬：腊月熬粥、冬至饺子、除夕守岁！\n\n"
        + "\n".join(render_festival(f, names) for f in autumn_winter)
    )
    outputs[BOOK_DIR / "04-festival-foods.md"] = render_ch04_foods(festivals)

    # 05-06 zodiac chapters
    z_first = zodiac[:6]
    z_second = zodiac[6:]
    outputs[BOOK_DIR / "05-zodiac-stories.md"] = (
        "# CULT-05｜中国生肖馆｜鼠牛虎兔龙蛇的双面故事\n\n"
        "![12 生肖每一面智慧](assets/svg/02-zodiac-morals.svg)\n\n"
        "> 本章收录 **6 只小动物**（鼠、牛、虎、兔、龙、蛇）的今代双面故事：告诉孩子：「十二生肖教会我们一起成为一个更好的人！」\n\n"
        + "\n".join(render_zodiac(z, names) for z in z_first)
    )
    outputs[BOOK_DIR / "06-zodiac-stories-2.md"] = (
        "# CULT-06｜中国生肖馆｜马羊猴鸡狗猪的双面故事\n\n"
        "![12 生肖每一面智慧](assets/svg/02-zodiac-morals.svg)\n\n"
        "> 本章收录 **6 只小动物**（马、羊、猴、鸡、狗、猪）的今代双面故事：每 12 年，12 个小动物会再次相遇！\n\n"
        + "\n".join(render_zodiac(z, names) for z in z_second)
    )

    # 07-11 idiom chapters, 12-13 myth chapters, 14-15 history chapters
    idiom_by_id = {s["id"]: s for s in idioms}
    myth_by_id = {m["id"]: m for m in myths}
    history_by_id = {h["id"]: h for h in history}
    for g in IDIOM_GROUPS:
        items = [idiom_by_id[i] for i in g["ids"]]
        outputs[BOOK_DIR / g["file"]] = _group_chapter(
            g,
            items,
            render_idiom,
            names,
            IDIOM_GROUP_BLURB[g["key"]],
            "idiom",
            "assets/svg/03-idiom-board.svg",
        )
    for g in MYTH_GROUPS:
        items = [myth_by_id[i] for i in g["ids"]]
        outputs[BOOK_DIR / g["file"]] = _group_chapter(
            g,
            items,
            render_myth,
            names,
            MYTH_GROUP_BLURB[g["key"]],
            "name",
            "assets/svg/00-culture-time-overview.svg",
        )
    for g in HISTORY_GROUPS:
        items = [history_by_id[i] for i in g["ids"]]
        outputs[BOOK_DIR / g["file"]] = _group_chapter(
            g,
            items,
            render_history,
            names,
            HISTORY_GROUP_BLURB[g["key"]],
            "title",
            "assets/svg/00-culture-time-overview.svg",
        )

    # 16-17-18 time chapters
    outputs[BOOK_DIR / "16-time-long-river.md"] = (
        "# CULT-16｜时间长河与节气｜古今对比长廊：16 张时间翻翻卡\n\n"
        "![古今对比长廊](assets/svg/06-time-long-river.svg)\n\n"
        "> 本章收录 **16 张古今对比翻翻卡**（纸 vs 屏、书信 vs 短信、毛笔 vs 键盘），让孩子在手掌上比较古今！\n\n"
        + "\n".join(render_time_card(t, names) for t in time_cards)
    )
    outputs[BOOK_DIR / "17-year-cycle.md"] = render_ch17_solar_terms()
    outputs[BOOK_DIR / "18-today-cut.md"] = render_ch18_rituals()

    # playground/data.js (embed all depth enrichment fields + card_svg + 24 solar terms!)
    prefix_map = {
        "festival": "festival",
        "zodiac": "zodiac",
        "idiom": "idiom",
        "myth": "myth",
        "history": "history",
        "time_card": "time",
    }

    def _attach(items: list[dict], kind: str) -> list[dict]:
        out = []
        pfx = prefix_map[kind]
        for it in items:
            en = template_enrichment(it, kind)
            merged = dict(it)
            merged["card_svg"] = f"../{_card_rel(pfx, it['id'])}"
            for ek in (
                "habitat",
                "era_background",
                "poem_or_song",
                "hands_on",
                "safety_tip",
                "magnifier_3",
                "parent_qa",
                "lookalikes",
            ):
                merged[ek] = en.get(ek)
            out.append(merged)
        return out

    solar_enriched = [
        {
            **t,
            "card_svg": f"../{_card_rel('solar', t['id'])}",
        }
        for t in SOLAR_TERMS_24
    ]

    svg_assets = (
        [
            f"../assets/svg/{p.name}"
            for p in sorted((BOOK_DIR / "assets" / "svg").glob("*.svg"))
        ]
        + [
            f"../assets/cards/{p.name}"
            for p in sorted((BOOK_DIR / "assets" / "cards").glob("*.webp"))
        ]
        + [
            f"../assets/cards/{p.name}"
            for p in sorted((BOOK_DIR / "assets" / "cards").glob("*.svg"))
            if not (BOOK_DIR / "assets" / "cards" / f"{p.stem}.webp").is_file()
        ]
    )
    payload = {
        "version": "4.0",
        "festivals": _attach(festivals, "festival"),
        "zodiac": _attach(zodiac, "zodiac"),
        "idioms": _attach(idioms, "idiom"),
        "myths": _attach(myths, "myth"),
        "history": _attach(history, "history"),
        "time_cards": _attach(time_cards, "time_card"),
        "idiom_groups": [
            {"key": g["key"], "label": g["label"], "ids": g["ids"]}
            for g in IDIOM_GROUPS
        ],
        "myth_groups": [
            {"key": g["key"], "label": g["title"], "ids": g["ids"]} for g in MYTH_GROUPS
        ],
        "history_groups": [
            {"key": g["key"], "label": g["title"], "ids": g["ids"]}
            for g in HISTORY_GROUPS
        ],
        "solar_terms": solar_enriched,
        "svgAssets": svg_assets,
    }
    outputs[PG_DIR / "data.js"] = (
        "// Auto-generated from data/culture.json via tools/sync_data.py — do not hand-edit.\n"
        f"window.CULTURE_DATA = {json.dumps(payload, ensure_ascii=False)};\n"
    )
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = render_outputs()
    if args.check:
        stale = [
            str(path.relative_to(ROOT))
            for path, content in outputs.items()
            if not path.exists() or path.read_text(encoding="utf-8") != content
        ]
        if stale:
            print("sync_data --check FAILED. Stale:", ", ".join(stale), file=sys.stderr)
            return 1
        print(f"OK: synced {len(outputs)} culture-time files in sync.")
        return 0

    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"OK: synced {len(outputs) - 1} book chapters + playground/data.js.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
