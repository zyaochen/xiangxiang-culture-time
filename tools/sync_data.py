#!/usr/bin/env python3
"""Sync data/culture.json into 13 book/*.md chapters + playground/data.js."""

from __future__ import annotations

import argparse
import functools
import json
import operator
import sys
from pathlib import Path

from culture_enrich import template_enrichment

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BOOK_DIR = ROOT / "book"
PG_DIR = ROOT / "playground"

CHAPTER_SPEC = [
    (
        "02-festivals-spring.md",
        "CULT-02",
        "中华节日馆·春夏篇",
        "春节 · 元宵 · 清明 · 端午 · 立春",
        ["春", "夏"],
    ),
    (
        "03-festivals-autumn-winter.md",
        "CULT-03",
        "中华节日馆·秋冬篇",
        "七夕 · 中秋 · 重阳 · 腊八 · 小年 · 除夕 · 冬至",
        ["秋", "冬"],
    ),
    ("04-festival-foods.md", "CULT-04", "中华美食馆", "12 个节日的中华美食故事", []),
    (
        "05-zodiac-stories.md",
        "CULT-05",
        "中国生肖馆 I",
        "生肖小动物鼠牛虎兔龙蛇的双面故事",
        ["鼠", "牛", "虎", "兔", "龙", "蛇"],
    ),
    (
        "06-zodiac-stories-2.md",
        "CULT-06",
        "中国生肖馆 II",
        "生肖小动物马羊猴鸡狗猪的双面故事",
        ["马", "羊", "猴", "鸡", "狗", "猪"],
    ),
    (
        "07-idioms-persistence.md",
        "CULT-07",
        "中华成语馆·坚持篇",
        "愚公移山 · 精卫填海 · 女娲补天 · 夸父追日...",
        ["锲而不舍", "精卫填海", "女娲补天", "夸父追日", "画龙点睛"],
    ),
    (
        "08-idioms-wisdom.md",
        "CULT-08",
        "中华成语馆·智慧篇",
        "塞翁失马 · 南辕北辙 · 叶公好龙 · 画蛇添足...",
        ["塞翁失马", "南辕北辙", "叶公好龙", "画蛇添足", "亡羊补牢"],
    ),
    (
        "09-idioms-family.md",
        "CULT-09",
        "中华成语馆·家庭篇",
        "孔融让梨 · 指鹿为马 · 掩耳盗铃 · 三人成虎 · 班门弄斧...",
        ["孔融让梨", "指鹿为马", "掩耳盗铃", "三人成虎", "班门弄斧"],
    ),
    (
        "10-time-long-river.md",
        "CULT-10",
        "古今对比长廊",
        "纸 vs 屏 · 书信 vs 短信 · 毛笔 vs 键盘...",
        [],
    ),
    (
        "11-year-cycle.md",
        "CULT-11",
        "岁月轮回馆",
        "24 节气的小小年华 · 354 天春节和 365 天公历",
        [],
    ),
    (
        "12-today-cut.md",
        "CULT-12",
        "中华文化小仪式",
        "每月小种植：节日纪念 · 生肖追踪 · 早安成语",
        [],
    ),
]


def render_festival(f: dict, items_by_id: dict | None = None) -> str:
    en = template_enrichment(f, "festival")
    mag_lines = chr(10).join(f"  - {x}" for x in en.get("magnifier_3", []))
    looks = en.get("lookalikes") or []
    looks_str = (
        "（本卷内对照待补全）" if not looks else "、".join(f"《{x}》" for x in looks)
    )
    qa = en.get("parent_qa", {})
    qa_html = ""
    if isinstance(qa, dict) and qa.get("options") and len(qa["options"]) == 3:
        letters = ["A", "B", "C"]
        ans_idx = qa.get("answer", 0)
        qa_html = (
            chr(10)
            + '??? tip "亲子小问答：'
            + qa["q"]
            + '"'
            + chr(10)
            + "    选项："
            + " ｜ ".join(f"{letters[i]}. {o}" for i, o in enumerate(qa["options"]))
            + chr(10)
            + chr(10)
            + f"    **答案**：**{letters[ans_idx]}. {qa['options'][ans_idx]}** — {qa.get('explain', '')}"
        )
    return f"""## {f["code"]} · {f["name"]}（{f["lunar_date"]}）

<div class="enc-card" markdown="1">
<div class="enc-meta">
  <span class="enc-pill">🏮 {f["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">📅 {f["lunar_date"]}</span>
  <span class="enc-pill">🌈 {f["color_word"]}</span>
</div>

> **🌏 节日氛围**：{en["habitat"]}
> **📜 时代背景**：{en["era_background"]}

- **👶 3 岁指着看**：{f["age3"]}
- **🤔 4 岁为什么**：{f["age4"]}
- **🔬 5–6 岁小科学家**：{f["age5"]}
- **🍽️ 这天该吃**：{f["food"]}
- **✨ 哇！冷知识**：{f["fun_fact"]}
- **🔍 放大镜 3 个特征**：
{mag_lines}
- **🎵 诗与节日**：{en["poem_or_song"]}
- **🎨 亲子手工**：{en["hands_on"]}
- **👀 同款对照**：{looks_str}
- **📚 姐妹馆互链**：{en["sister_link"]}
- **🛡️ 节日礼仪**：{en["safety_tip"]}
</div>
{qa_html}
"""


def render_zodiac(z: dict, items_by_id: dict | None = None) -> str:
    en = template_enrichment(z, "zodiac")
    mag_lines = chr(10).join(f"  - {x}" for x in en.get("magnifier_3", []))
    looks = en.get("lookalikes") or []
    looks_str = (
        "（本卷内对照待补全）" if not looks else "、".join(f"《{x}》" for x in looks)
    )
    qa = en.get("parent_qa", {})
    qa_html = ""
    if isinstance(qa, dict) and qa.get("options") and len(qa["options"]) == 3:
        letters = ["A", "B", "C"]
        ans_idx = qa.get("answer", 0)
        qa_html = (
            chr(10)
            + '??? tip "亲子小问答：'
            + qa["q"]
            + '"'
            + chr(10)
            + "    选项："
            + " ｜ ".join(f"{letters[i]}. {o}" for i, o in enumerate(qa["options"]))
            + chr(10)
            + chr(10)
            + f"    **答案**：**{letters[ans_idx]}. {qa['options'][ans_idx]}** — {qa.get('explain', '')}"
        )
    return f"""## {z["code"]} · {z["name"]}（{z["emoji"]}）

<div class="enc-card" markdown="1">
<div class="enc-meta">
  <span class="enc-pill">{z["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">🌈 {z["color_word"]}</span>
</div>

> **🌏 生肖氛围**：{en["habitat"]}
> **📜 时代背景**：{en["era_background"]}

- **👶 3 岁指着看**：{z["age3"]}
- **🤔 4 岁为什么**：{z["age4"]}
- **🔬 5–6 岁小科学家**：{z["age5"]}
- **🧠 这是给我的道德启示**：{z["moral_lesson"]}
- **✨ 哇！冷知识**：{z["fun_fact"]}
- **🔍 放大镜 3 个特征**：
{mag_lines}
- **🎵 诗与生肖**：{en["poem_or_song"]}
- **🎨 亲子手工**：{en["hands_on"]}
- **👀 同款对照**：{looks_str}
- **📚 姐妹馆互链**：{en["sister_link"]}
- **🛡️ 生肖礼仪**：{en["safety_tip"]}
- *出生年份参考：{z["year_cycle"]}*
</div>
{qa_html}
"""


def render_idiom(s: dict, items_by_id: dict | None = None) -> str:
    en = template_enrichment(s, "idiom")
    mag_lines = chr(10).join(f"  - {x}" for x in en.get("magnifier_3", []))
    looks = en.get("lookalikes") or []
    looks_str = (
        "（本卷内对照待补全）" if not looks else "、".join(f"《{x}》" for x in looks)
    )
    qa = en.get("parent_qa", {})
    qa_html = ""
    if isinstance(qa, dict) and qa.get("options") and len(qa["options"]) == 3:
        letters = ["A", "B", "C"]
        ans_idx = qa.get("answer", 0)
        qa_html = (
            chr(10)
            + '??? tip "亲子小问答：'
            + qa["q"]
            + '"'
            + chr(10)
            + "    选项："
            + " ｜ ".join(f"{letters[i]}. {o}" for i, o in enumerate(qa["options"]))
            + chr(10)
            + chr(10)
            + f"    **答案**：**{letters[ans_idx]}. {qa['options'][ans_idx]}** — {qa.get('explain', '')}"
        )
    return f"""## {s["code"]} · {s["idiom"]}（{s["source_dynasty"]}）

<div class="enc-card" markdown="1">
<div class="enc-meta">
  <span class="enc-pill">{s["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">📜 出自{s["source_dynasty"]}</span>
</div>

> **🌏 成语氛围**：{en["habitat"]}
> **📜 时代背景**：{en["era_background"]}

- **👶 孩子的画面**：{s["age3_meaning"]}
- **📖 寓言小故事**：{s["fable_story"]}
- **🧠 道德启示**：{s["moral_lesson"]}
- **🔍 放大镜 3 个特征**：
{mag_lines}
- **🎵 诗与成语**：{en["poem_or_song"]}
- **🎨 亲子游戏**：{en["hands_on"]}
- **👀 同款对照**：{looks_str}
- **📚 姐妹馆互链**：{en["sister_link"]}
- **🛡️ 成语使用礼仪**：{en["safety_tip"]}
</div>
{qa_html}
"""


def render_time_card(t: dict, items_by_id: dict | None = None) -> str:
    en = template_enrichment(t, "time_card")
    mag_lines = chr(10).join(f"  - {x}" for x in en.get("magnifier_3", []))
    looks = en.get("lookalikes") or []
    looks_str = (
        "（本卷内对照待补全）" if not looks else "、".join(f"《{x}》" for x in looks)
    )
    qa = en.get("parent_qa", {})
    qa_html = ""
    if isinstance(qa, dict) and qa.get("options") and len(qa["options"]) == 3:
        letters = ["A", "B", "C"]
        ans_idx = qa.get("answer", 0)
        qa_html = (
            chr(10)
            + '??? tip "亲子小问答：'
            + qa["q"]
            + '"'
            + chr(10)
            + "    选项："
            + " ｜ ".join(f"{letters[i]}. {o}" for i, o in enumerate(qa["options"]))
            + chr(10)
            + chr(10)
            + f"    **答案**：**{letters[ans_idx]}. {qa['options'][ans_idx]}** — {qa.get('explain', '')}"
        )
    return f"""## {t["code"]} · {t["title"]}（{t["flip_label"]}）

<div class="enc-card" markdown="1">
<div class="enc-meta">
  <span class="enc-pill">{t["flip_label"].split(" vs ")[0]}</span>
  <span class="enc-pill enc-pill-warm">{t["flip_label"].split(" vs ")[1]}</span>
</div>

> **🌏 时间氛围**：{en["habitat"]}
> **📜 时代背景**：{en["era_background"]}

{t["description"]}

- **🔍 放大镜 3 个特征**：
{mag_lines}
- **🎵 诗与古今**：{en["poem_or_song"]}
- **🎨 亲子手工**：{en["hands_on"]}
- **👀 同款对照**：{looks_str}
- **📚 姐妹馆互链**：{en["sister_link"]}
- **🛡️ 古今文明**：{en["safety_tip"]}
</div>
{qa_html}
"""


def render_readme(culture: dict) -> str:
    festivals = culture["festivals"]
    idioms = culture["idioms"]
    time_cards = culture["time_cards"]
    rows = [
        "| CULT-01 | 指南 | [3–6 岁认识中华文化是「传承，更是爱的样子」](01-how-to-chinese-culture.md) | 方法论 |",
    ]
    for fname, code, stage, title, _ in CHAPTER_SPEC:
        if fname == "02-festivals-spring.md":
            cnt = sum(
                1
                for f in festivals
                if f["name"].startswith(("春节", "元宵", "清明", "端午", "立春"))
            )
        elif fname == "03-festivals-autumn-winter.md":
            cnt = len(festivals) - sum(
                1
                for f in festivals
                if f["name"].startswith(("春节", "元宵", "清明", "端午", "立春"))
            )
        elif fname in ("05-zodiac-stories.md", "06-zodiac-stories-2.md"):
            cnt = 6
        elif fname == "07-idioms-persistence.md":
            cnt = 8
        elif fname == "08-idioms-wisdom.md":
            cnt = 9
        elif fname == "09-idioms-family.md":
            cnt = 8
        elif fname == "10-time-long-river.md":
            cnt = len(time_cards)
        elif fname == "04-festival-foods.md":
            cnt = len(festivals)
        elif fname == "11-year-cycle.md":
            cnt = 24
        else:
            cnt = 12
        rows.append(f"| {code} | {stage} | [{title}]({fname}) | {cnt} 件 |")
    return "\n".join(
        [
            f"""# CULT-00｜想想的中国文化与时间长河馆

> 献给**想想妈妈**和**想想**的 3–6 岁中华文化启蒙绘本馆：**12 个传统节日** + **12 只生肖双面故事** + **{len(idioms)} 句经典成语寓言** + **{len(time_cards)} 张古今对比翻翻卡**，配备护眼零广告的 **[想想的中国传统小宇宙游乐场](playground/)**（节日速览 · 生肖年份店 · 横向时间长河轴 · 成语故事抢答 · A4 打印中心）。

![想想的中国文化与时间长河馆全景路线](assets/svg/00-culture-time-overview.svg)

## 全书目录（12 篇 · 12 节日 + 12 生肖 + {len(idioms)} 成语 + {len(time_cards)} 古今对比）

| 编号 | 分卷 | 章节标题 | 收录 |
|---|---|---|---|""",
            *rows,
            "",
            "## 方法、传承与隐私底线",
            "",
            "- **寓教于乐与温柔传承**：本馆从典籍原典、民间传说与日常节俗三重视角出发，陪孩子熟悉传统节日、生肖故事与经典成语，在陪伴里体会中华文化的温度。",
            "- **尊重想象与科学边界**：神话与传说作为先民对自然与世界的美好想象来讲述，既保护孩子的想象力，也分清故事与科学常识。",
            "- **尊重多元生活习惯**：本馆聚焦传统岁时节令与典籍寓言，不强加特定观念，温柔尊重每个家庭的过节习惯。",
            "- **零上传家庭隐私**：想想和爸爸妈妈的属相与收藏记录全部只存自家本机（`localStorage`），支持随时离线打开。",
            "- **护眼舒适阅读**：支持无波点暖纸 / 暖杏护眼 / 柔和暗夜三色温、三档字号、专注阅读模式与 15 分钟温柔护眼提醒。",
            "",
            "## 每日小仪式（睡前 3 分钟）",
            "",
            "1. **看**：这个月最接近哪个传统节日或节气？一起看看它的节令美食与手工。",
            "2. **读**：从中华成语馆选 1 句经典成语，讲完 1 分钟寓言小故事再答 1 道亲子小问答。",
            "3. **演**：请孩子表演一个小动物生肖动作（小老鼠的机灵、小老虎的勇敢、小兔子的温柔……）。",
            "",
            "坚持 21 天，孩子会记住全家人的属相与几十个经典成语故事，还能用自己的话复述给爷爷奶奶听！",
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


def render_outputs() -> dict[Path, str]:
    culture = json.loads((DATA_DIR / "culture.json").read_text(encoding="utf-8"))
    festivals = culture["festivals"]
    zodiac = culture["zodiac"]
    idioms = culture["idioms"]
    time_cards = culture["time_cards"]

    outputs: dict[Path, str] = {
        BOOK_DIR / "README.md": render_readme(culture),
        BOOK_DIR / "01-how-to-chinese-culture.md": render_ch01(),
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
        "# CULT-02｜中华节日馆·春夏篇｜春节 · 元宵 · 清明 · 端午 · 立春\n\n"
        f"![中华节日](assets/svg/01-festival-calendar.svg)\n\n"
        f"> 本章收录 **{len(spring_summer)} 个春夏天节日**，与孩子一起：贴对联、看灯笼、缅怀祖先、赛龙舟、吃春卷！\n\n"
        + "\n".join(render_festival(f) for f in spring_summer)
    )
    outputs[BOOK_DIR / "03-festivals-autumn-winter.md"] = (
        "# CULT-03｜中华节日馆·秋冬篇｜七夕 · 中秋 · 重阳 · 腊八 · 小年 · 除夕 · 冬至\n\n"
        f"![中华节日](assets/svg/01-festival-calendar.svg)\n\n"
        f"> 本章收录 **{len(autumn_winter)} 个秋冬天节日**，秋：星月相会、重阳爬山；冬：腊月熬粥、冬至饺子、除夕守岁！\n\n"
        + "\n".join(render_festival(f) for f in autumn_winter)
    )
    outputs[BOOK_DIR / "04-festival-foods.md"] = (
        "# CULT-04｜中华美食馆｜每一个节日都从味道传承甜心\n\n"
        "![中华美食故事](assets/svg/05-chinese-food-story.svg)\n\n"
        "> 本章收录 **12 个中华传统节日的代表美食**。每一道菜都有自己的故事：饺子的元宝形、粽子的竹香、汤圆的团圆、月饼的思念。\n\n"
        "## 12 节日美食速查表\n\n"
        "| 节日 | 农历日期 | 代表美食 | 美食故事 |\n"
        "|---|---|---|---|\n"
        + "\n".join(
            f"| **{f['name']}** | {f['lunar_date']} | **{f['food']}** | 团圆与祝福 |"
            for f in festivals
        )
        + "\n\n---\n\n"
        + "\n\n".join(
            f"### {f['name']} · {f['food']}\n\n"
            f"> **👶 3 岁指着看**：{f['age3']}\n\n"
            f"> **🎨 亲子手工**：和爸爸妈妈一起做一枚「{f['food']} 手工模型」—— 用黏土 / 橡皮泥捏出，画上表情，并在旁边写下「今年送给爷爷奶奶」的祝福。\n\n"
            f"> **✨ 冷知识**：{f['fun_fact']}"
            for f in festivals[:6]
        )
        + "\n\n---\n\n"
        "## 12 节日美食「孩子能帮忙的 3 步」\n\n"
        "- **👶 3 岁**：洗、撕、摆盘（绝不碰刀不开火）\n"
        "- **🤔 4 岁**：在爸爸妈妈陪同下捏一颗汤圆 / 包一枚小饺子\n"
        "- **🔬 5–6 岁**：跟爸爸妈妈一起购买食材并讲出整道菜的故事\n\n"
        "> 「吃饭慢下来，美味才会更久」—— 每一个节日的团圆味道，都是中华文化最温柔的拥抱！"
    )

    # 05-06 zodiac chapters
    z_first = zodiac[:6]
    z_second = zodiac[6:]
    outputs[BOOK_DIR / "05-zodiac-stories.md"] = (
        "# CULT-05｜中国生肖馆 I｜小动物鼠牛虎兔龙蛇的双面故事\n\n"
        "![12 生肖每一面智慧](assets/svg/02-zodiac-morals.svg)\n\n"
        "> 本章收录 **6 只小动物**（鼠、牛、虎、兔、龙、蛇）的今代双面故事：告诉孩子：「十二生肖教会我们一起成为一个更好的人！」\n\n"
        + "\n".join(render_zodiac(z) for z in z_first)
    )
    outputs[BOOK_DIR / "06-zodiac-stories-2.md"] = (
        "# CULT-06｜中国生肖馆 II｜小动物马羊猴鸡狗猪的双面故事\n\n"
        "![12 生肖每一面智慧](assets/svg/02-zodiac-morals.svg)\n\n"
        "> 本章收录 **6 只小动物**（马、羊、猴、鸡、狗、猪）的今代双面故事：每 12 年，12 个小动物会再次相遇！\n\n"
        + "\n".join(render_zodiac(z) for z in z_second)
    )

    # 07-09 idiom chapters: 25 idioms grouped accurately by theme (8 / 9 / 8)
    persist_ids = {
        "yugong",
        "jingwei",
        "nuxia",
        "kuafu",
        "chishui",
        "caimeng",
        "wanjx",
        "yuechuddn",
    }
    wisdom_ids = {
        "sleon",
        "nanji",
        "jingdiwa",
        "lougenpi",
        "zhangonglong",
        "huaibi",
        "dengdryan",
        "beizhou",
        "aici",
    }
    family_ids = {
        "rangli",
        "shulujx",
        "quanludi",
        "shenjdeng",
        "banjhan",
        "gourohudan",
        "muhuan",
        "houshi",
    }
    idioms_1 = [s for s in idioms if s["id"] in persist_ids]
    idioms_2 = [s for s in idioms if s["id"] in wisdom_ids]
    idioms_3 = [s for s in idioms if s["id"] in family_ids]
    outputs[BOOK_DIR / "07-idioms-persistence.md"] = (
        "# CULT-07｜中华成语馆·坚持篇｜愚公移山、精卫填海、女娲补天、夸父追日\n\n"
        "![25 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        f"> 本章收录 **{len(idioms_1)} 句坚持与志向成语**（愚公移山 · 精卫填海 · 女娲补天 · 夸父追日 · 背水一战 · 望梅止渴 · 亡羊补牢 · 画龙点睛），陪孩子感受恒心、担当与勇气。\n\n"
        + "\n".join(render_idiom(s) for s in idioms_1)
    )
    outputs[BOOK_DIR / "08-idioms-wisdom.md"] = (
        "# CULT-08｜中华成语馆·智慧篇｜塞翁失马、南辕北辙、井底之蛙、盲人摸象\n\n"
        "![25 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        f"> 本章收录 **{len(idioms_2)} 句思辨与智慧成语**（塞翁失马 · 南辕北辙 · 井底之蛙 · 盲人摸象 · 叶公好龙 · 画蛇添足 · 打草惊蛇 · 杯水车薪 · 对牛弹琴），教孩子看清方向、开阔眼界与换位思考。\n\n"
        + "\n".join(render_idiom(s) for s in idioms_2)
    )
    outputs[BOOK_DIR / "09-idioms-family.md"] = (
        "# CULT-09｜中华成语馆·家庭篇｜孔融让梨、指鹿为马、掩耳盗铃、三人成虎\n\n"
        "![25 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        f"> 本章收录 **{len(idioms_3)} 句诚实、谦虚与礼让成语**（孔融让梨 · 指鹿为马 · 掩耳盗铃 · 三人成虎 · 班门弄斧 · 狗尾续貂 · 沐猴而冠 · 厚此薄彼），教孩子真诚友善、实事求是与谦虚待人。\n\n"
        + "\n".join(render_idiom(s) for s in idioms_3)
    )

    # 10-11-12 time chapters
    outputs[BOOK_DIR / "10-time-long-river.md"] = (
        "# CULT-10｜古今对比长廊｜16 张时间长河翻翻卡\n\n"
        "![古今对比长廊](assets/svg/06-time-long-river.svg)\n\n"
        "> 本章收录 **16 张古今对比翻翻卡**（纸 vs 屏、书信 vs 短信、毛笔 vs 键盘），让孩子在手掌上比较古今！\n\n"
        + "\n".join(render_time_card(t) for t in time_cards)
    )
    outputs[BOOK_DIR / "11-year-cycle.md"] = "\n".join(
        [
            "# CULT-11｜岁月轮回馆｜24 节气的小小年华",
            "",
            "![中国式的一年](assets/svg/04-chinese-year-circle.svg)",
            "",
            "> 二十四节气是中华民族 2,000 多年农业文明的科学证明。它不仅是中国古人「跟着太阳计时」的智慧，也是孩子理解「春夏秋冬」的最佳启蒙。",
            "",
            "## 二十四节气 4 季速查卡",
            "",
        ]
        + functools.reduce(
            operator.iadd,
            [
                [f"### {season_name}", ""]
                + ["| 节气 | 公历日期 | 给孩子的一句话 |", "|---|---|---|"]
                + [f"| **{t[0]}** | {t[1]} | {t[2]} |" for t in terms]
                + [""]
                for season_name, terms in [
                    (
                        "🌸 春季（立春 - 谷雨）",
                        [
                            ("立春", "2.3 或 2.4", "春天开始，小草发芽"),
                            ("雨水", "2.18 或 2.19", "春雨增多，大地湿润"),
                            ("惊蛰", "3.5 或 3.6", "春雷惊醒冬眠的小动物"),
                            ("春分", "3.20 或 3.21", "白天和黑夜一样长"),
                            ("清明", "4.4 或 4.5", "扫墓祭祖 + 春游踏青"),
                            ("谷雨", "4.19 或 4.20", "春雨滋润谷物生长"),
                        ],
                    ),
                    (
                        "☀️ 夏季（立夏 - 大暑）",
                        [
                            ("立夏", "5.5 或 5.6", "夏天开始，万物生长"),
                            ("小满", "5.20 或 5.21", "麦类颗粒饱满但未成熟"),
                            ("芒种", "6.5 或 6.6", "有芒作物快速生长"),
                            ("夏至", "6.21 或 6.22", "白天最长，夜晚最短"),
                            ("小暑", "7.6 或 7.7", "天气变得越来越热"),
                            ("大暑", "7.22 或 7.23", "一年中最热的时节"),
                        ],
                    ),
                    (
                        "🍂 秋季（立秋 - 霜降）",
                        [
                            ("立秋", "8.7 或 8.8", "秋天开始，暑热将尽"),
                            ("处暑", "8.22 或 8.23", "暑气完全消除"),
                            ("白露", "9.7 或 9.8", "夜晚出现白色露珠"),
                            ("秋分", "9.22 或 9.23", "白天和黑夜再次一样长"),
                            ("寒露", "10.8 或 10.9", "露水更冷更凉"),
                            ("霜降", "10.23 或 10.24", "大地开始出现霜"),
                        ],
                    ),
                    (
                        "❄️ 冬季（立冬 - 大寒）",
                        [
                            ("立冬", "11.7 或 11.8", "冬天开始，万物闭藏"),
                            ("小雪", "11.22 或 11.23", "第一场雪轻轻落下"),
                            ("大雪", "12.6 或 12.7", "下起厚厚的白雪"),
                            ("冬至", "12.21 或 12.22", "白天最短，夜晚最长"),
                            ("小寒", "1.5 或 1.6", "天更冷但未到最冷"),
                            ("大寒", "1.20 或 1.21", "一年中最冷的时候"),
                        ],
                    ),
                ]
            ],
            [],
        )
        + [
            "---",
            "",
            "## 🌱 24 节气亲子种植小仪式（妈妈 / 爸爸的双手）",
            "",
            "每月选 2 个节气，全家一起完成 1 个小仪式：",
            "",
            "1. **春分前后**：和孩子一起种下小青菜（绿豆或向日葵）。",
            "2. **夏至前后**：观测太阳在中午的位置，理解「太阳不走，影子在变」。",
            "3. **秋分前后**：和孩子出门捡一片颜色最美的落叶，压在书页里。",
            "4. **冬至前后**：做一顿水饺 + 一碗热汤，寓意「冬天回家」。",
            "",
            "## 🎵 节气歌谣",
            "",
            "> 「春雨惊春清谷天，夏满芒夏暑相连。秋处露秋寒霜降，冬雪雪冬小大寒。」",
            "",
            "> 这 24 个字，让孩子念一念，就能记住一年的轮回。",
        ]
    )
    outputs[BOOK_DIR / "12-today-cut.md"] = (
        "# CULT-12｜中华文化小仪式｜每月 1 个小小的「家庭种植」\n\n> 本章每月 1 个 5 分钟小仪式：从节气小种植、写春联、生肖追踪到成语小剧场，让平凡的日子充满中华文化的温柔体温。\n\n## 🗓️ 12 个月的小仪式\n\n| 月份 | 节气 / 节日 | 家庭小仪式 |\n|---|---|---|\n| 1 月 | 大寒 · 腊八 | 熬一碗热腾腾的腊八粥，数一数锅里放了几种谷物和果干 |\n| 2 月 | 立春 · 春节 | 一起贴春联、剪小窗花，向爷爷奶奶说一句吉祥拜年话 |\n| 3 月 | 惊蛰 · 清明 | 窗台种下一盆小绿豆或向日葵；清明时踏青缅怀先人 |\n| 4 月 | 谷雨 · 立夏 | 泡一杯清香春茶闻一闻茶香；画一幅「春末夏初的花园」 |\n| 5 月 | 小满 · 端午 | 一起闻艾草香、系五彩绳、动手包一只迷你小粽子 |\n| 6 月 | 夏至 · 小暑 | 傍晚去公园河畔赏夕阳，观察一年里白昼最长的天色 |\n| 7 月 | 大暑 · 立秋 | 自制一杯冰镇酸梅汤或西瓜汁，感受盛夏里的清凉 |\n| 8 月 | 处暑 · 白露 | 挑一颗饱满红番茄，和孩子聊聊农民伯伯丰收的故事 |\n| 9 月 | 秋分 · 中秋 | 陪爷爷奶奶一起赏圆月、吃月饼，讲玉兔捣药与嫦娥奔月 |\n| 10 月 | 寒露 · 重阳 | 登高看漫山秋叶；给爷爷奶奶和外公外婆画一张祝福贺卡 |\n| 11 月 | 立冬 · 小雪 | 煮一顿热腾腾的水饺，在窗台挂一盏暖黄小纸灯 |\n| 12 月 | 大雪 · 冬至 | 一起包饺子或搓汤圆，看冬日里最短的白天和窗上的雾花 |\n\n---\n\n## 💌 中华父母小诗句（每晚 1 分钟）\n\n睡前 1 分钟，与爸爸妈妈一起轻声念：\n\n> 「春眠不觉晓，处处闻啼鸟。」\n> 「海上生明月，天涯共此时。」\n> 「锄禾日当午，汗滴禾下土。」\n\n> 念诗不在于死记硬背，而在于让优美的韵律温柔地陪伴孩子的童年。\n\n## 🎁 生肖小追踪（用 12 年来观察）\n\n把全家人的生肖标在家庭小日历上，每 12 年正好走完一个大循环：\n\n1. 春节时在家里摆一个小摆件或挂一盏当年值班生肖的小灯笼。\n2. 每年年末给孩子讲一个生肖故事，看看新的一年轮到哪只小动物来值班。\n3. 告诉孩子：「每过 12 年，十二生肖就再次团圆，你也又长大了一整轮！」\n\n---\n\n## 21 天中华文化小收成（每月底）\n\n每月最后一天的晚上，全家围坐在一起，互相分享：\n\n- 我这个月完成了哪个小仪式？\n- 我最喜欢的一句成语故事或节气歌谣是什么？\n- 下个月我想和爸爸妈妈一起做哪件文化小手工？\n\n> 这就是传承——不严肃、不枯燥，而是每晚 3 分钟温柔陪伴里的文化根脉。"
    )

    # playground/data.js (embed all 9 depth enrichment fields!)
    def _attach(items: list[dict], kind: str) -> list[dict]:
        out = []
        for it in items:
            en = template_enrichment(it, kind)
            merged = dict(it)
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

    svg_assets = [
        f"../assets/svg/{p.name}"
        for p in sorted((BOOK_DIR / "assets" / "svg").glob("*.svg"))
    ]
    payload = {
        "version": "2.0",
        "festivals": _attach(festivals, "festival"),
        "zodiac": _attach(zodiac, "zodiac"),
        "idioms": _attach(idioms, "idiom"),
        "time_cards": _attach(time_cards, "time_card"),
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
