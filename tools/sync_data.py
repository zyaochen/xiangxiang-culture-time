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
        "七夕 · 中秋 · 重阳 · 腊八 · 小年 · 除夕 2 · 冬至",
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
        "中华成语馆·父母篇",
        "孔融让梨 · 三人成虎 · 掩耳盗铃 · 班门弄斧 · 对牛弹琴...",
        ["孔融让梨", "三人成虎", "掩耳盗铃", "班门弄斧", "对牛弹琴"],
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

<div class="enc-card">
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

<div class="enc-card">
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

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill>{s["emoji"]}</span>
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

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill>{t["flip_label"].split(" vs ")[0]}</span>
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
    culture["zodiac"]
    culture["idioms"]
    time_cards = culture["time_cards"]
    return """# CULT-00｜想想的中国文化与时间长河馆

> 献给**想想妈妈**和**想想**的 3–6 岁中华传统理解绘本馆：**12 个中华传统节日** + **12 只生肖小动物双面故事** + **30 句中华成语寓言** + **16 张古今对比翻翻卡**，配备护眼零广告的 **[想想的中国传统小宇宙游乐场](playground/)**（节日倒计时转盘 · 生肖排序小游戏 · 横向时间长河轴 · 成语故事抢答 · A4 制作卡打印）。

![想想的中国文化与时间长河馆全景路线](assets/svg/00-culture-time-overview.svg)

## 全书目录（13 篇 · 12 节日 + 12 生肖 + 30 成语 + 16 古今对比）

| 编号 | 分卷 | 章节标题 | 收录 |
|---|---|---|---|
"""

    rows = []
    for fname, code, stage, title, seasons in CHAPTER_SPEC:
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
        elif fname == "05-zodiac-stories.md" or fname == "06-zodiac-stories-2.md":
            cnt = 6
        elif fname.startswith(("07-", "08-", "09-")):
            cnt = 10
        elif fname == "10-time-long-river.md":
            cnt = len(time_cards)
        else:
            cnt = 1
        rows.append(f"| {code} | {stage} | [{title}]({fname}) | {cnt} 件 |")
    return (
        "\n".join(
            [
                """# CULT-00｜想想的中国文化与时间长河馆

> 献给**想想妈妈**和**想想**的 3–6 岁中华传统理解绘本馆：**12 个中华传统节日** + **12 只生肖小动物双面故事** + **30 句中华成语寓言** + **16 张古今对比翻翻卡**，配备护眼零广告的 **[想想的中国传统小宇宙游乐场](playground/)**。

![想想的中国文化与时间长河馆全景路线](assets/svg/00-culture-time-overview.svg)

## 全书目录

| 编号 | 分卷 | 章节标题 | 收录 |
|---|---|---|---|
""",
                *rows,
                "",
                "## 方法、传承与隐私底线",
                "",
                "- **内容是娱教与传承**：本馆采用传说、神话与史书视角，教孩子熟悉传统节日与传统道德；并通过实体制作、生肖追踪、古今对比三者，让孩子体会到「我爱中华」的温柔根基。",
                "- **不强行灌输神话**：所有生肖与成语故事都保留「传说」和「史料」双视角，告诉孩子「这是先人们对世界的温柔想象」，不试图把它当成科学史实来传授。",
                "- **涉及文化膳节**：本馆没有推广任何特定宗教信仰，也没有评价任何触及的家庭或个人的生活习俗。",
                "- **零上传家庭隐私**：想想和妈妈/爸爸的属相是纯粹的趣味编年，不附带任何幸运预测；全部只存自家本机，支持一键导出完整 JSON 备份。",
                "- **护眼舒适阅读**：支持无波点暖纸 / 暖杏护眼 / 柔和暗夜三色温、三档字号、专注阅读模式与 15 分钟温柔护眼提醒。",
                "",
                "## 每日小仪式（睡前 3 分钟）",
                "",
                "1. **看**：今晚是孩子属相的节日？翻开 12 生肖讲解图。",
                "2. **读**：从中华成语馆选一句本周的成语，想象妈妈讲寓言故事。",
                "3. **想**：孩子表演一次属于自己生肖的个性（鼠的机灵、虎的勇气、兔的温柔...）。",
                "",
                "坚持 21 天，孩子会记住你与他们的属相 + 成语精髓，并能用自己的言语解释其文化智慧！",
            ]
        )
        + ""
    )


def render_ch01() -> str:
    return """# CULT-01｜指南｜3–6 岁认识中华文化是「传承，更是爱的样子」

> 「妈妈，为什么我们每年过年要剪红纸？」「因为这是我们对新年的祝福，也是中华民族几千年的文化故事！」——最好的中华文化启蒙，不是让孩子背诵诗句，而是让孩子每天吃完饭后妈妈读一个寓言，并告诉自己：「这片大地，爱了你 4,000 余年。」

![引导页](assets/svg/00-culture-time-overview.svg)

## 1. 三岁、四岁、五六岁怎么学这套馆？

- **3在前走最简单的**：每天只看 2 张节日卡，是最温柔的小手指识。指着灯笼说「灯笼」，指着月亮说「月亮」，不需要读。
- **4岁每个人的道德**：可以听 5 个生肖故事（鼠牛虎兔龙）+ 简单寓言，明白「鼠很机灵，牛很勤劳，虎很勇敢」。「妈妈，我属狗！」
- **5–6 岁理解时空与文化**：能明白古今对比的差异（书 vs 屏），被想到相关成语记在心里（「爸爸要相信『三人成虎』，我们要看事实！」）。「妈妈，你真好，就像那个老爷爷一样懂得『塞翁失马』！」

## 2. 这套馆的「5 条家长使用原则」

1. **从具象开始**：每念一句节日卡或生肖故事，先请孩子指出图案：兔子、月饼、灯笼、龙等等。
2. **不强迫拼写汉字**：每天 15 分钟之内，不要求 3-6 岁孩子记忆生辰八字或 5,000 个汉字。
3. **温柔地传递传说**：告诉孩子每一个故事都是先人们对世界的解读，永远不要像讲解确切科学一样传授神话。
4. **善用诗句与成语**：每天最多 3 个新诗或 5 个成语；成语不能牵强地“行为纠正”，而是让孩子初步感知「爷爷对我说『矛盾』，矛盾其实是人、行动和环境的三角形」。
5. **做一个中华父母**：仪式感 dinners、温柔故事、知识启蒙，都应该与孩子一同完成。这套馆是献礼的，本质在于：与孩子的连接是中华文明最核心、最重要的家人传承！

![节日小月历](assets/svg/01-festival-calendar.svg)

## 3. 今晚 3 分钟中华小仪式

1. **看**：今晚是孩子属相的节日？翻开 12 生肖讲解图。
2. **读**：从中华成语馆选一句本周的成语，想象妈妈讲寓言故事。
3. **想**：孩子表演一次属于自己生肖的个性（鼠的机灵、虎的勇气、兔的温柔...）。

坚持 21 天，孩子会记住你与他们的属相 + 成语精髓，并能用自己的言语解释其文化智慧！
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
        f"> 本章收录 **{len(spring_summer)} 个春夏天节日**，与孩子一起：贴对联、看灯笼、祭悼祖先、赛龙舟、吃春卷！\n\n"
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

    # 07-09 idiom chapters: 25 idioms split as 9/8/8 (after deduping 7 fabricated entries)
    idioms_1 = idioms[:9]
    idioms_2 = idioms[9:17]
    idioms_3 = idioms[17:]
    outputs[BOOK_DIR / "07-idioms-persistence.md"] = (
        "# CULT-07｜中华成语馆·坚持篇｜愚公移山、精卫填海、女娲补天、夸父追日\n\n"
        "![25 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        "> 本章收录 **前 9 句成语故事**（愚公移山 · 塞翁失马 · 南辕北辙 · 井底之蛙 · 叶公好龙 · 画蛇添足 · 亡羊补牢 · 指鹿为马 · 掩耳盗铃），围绕「坚持」、「责任」与「诚实」。\n\n"
        + "\n".join(render_idiom(s) for s in idioms_1)
    )
    outputs[BOOK_DIR / "08-idioms-wisdom.md"] = (
        "# CULT-08｜中华成语馆·智慧篇｜望梅止渴、背水一战、对牛弹琴、盲人摸象\n\n"
        "![25 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        "> 本章收录 **中段 8 句成语故事**（望梅止渴 · 背水一战 · 对牛弹琴 · 班门弄斧 · 三人成虎 · 盲人摸象 · 画龙点睛），教孩子方向、勇气、谦虚与灵感。\n\n"
        + "\n".join(render_idiom(s) for s in idioms_2)
    )
    outputs[BOOK_DIR / "09-idioms-family.md"] = (
        "# CULT-09｜中华成语馆·家庭篇｜打草惊蛇、杯水车薪、狗尾续貂、孔融让梨\n\n"
        "![25 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        "> 本章收录 **后段 8 句成语故事**（打草惊蛇 · 杯水车薪 · 狗尾续貂 · 沐猴而冠 · 厚此薄彼 · 孔融让梨），教孩子谨慎、能力、诚实、谦虚与礼让。\n\n"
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
        "# CULT-12｜中华文化小仪式｜每月 1 个小小的「家庭种植」\n\n> 本章每月 1 个 5 分钟小仪式：从节气小种植、春联小字写、生肖小追踪到成语小表演。让生活在 length 中加上中华文化的体温。\n\n## 🗓️ 12 个月的小仪式\n\n| 月份 | 节气 / 节日 | 家庭小仪式 |\n|---|---|---|\n| 1 月 | 大寒·腊八 | 熬一碗腊八粥，孩子说「腊八蒜 · 腊八醋 · 一碗粥」 |\n| 2 月 | 立春·春节 | 写一副小春联（上联 / 下联 / 横批），贴在卧室 |\n| 3 月 | 惊蛰·清明 | 门前种一棵青菜；清明时给祖先寄一封信 |\n| 4 月 | 谷雨·立夏 | 摘一片茶叶；画一幅「夏天的脸」 |\n| 5 月 | 小满·端午 | 包一只粽子；酿一罐五色线蛋茶 |\n| 6 月 | 夏至·小暑 | 与爸妈去河畔赏夕阳 |\n| 7 月 | 大暑·立秋 | 自制一杯冰糖茶，喝一口感恩夏天 |\n| 8 月 | 处暑·白露 | 摘一颗番茄，教孩子说「谢谢你」 |\n| 9 月 | 秋分·中秋 | 与爷爷奶奶一起看月亮，讲嫦娥奔月 |\n| 10 月 | 寒露·重阳 | 爬山拜高；给爷爷写一封「我爱您」的信 |\n| 11 月 | 立冬·小雪 | 吃一顿水饺 + 一碗热汤；挂一盏小灯笼 |\n| 12 月 | 大雪·冬至 | 包一顿饺子 + 一只汤圆；与爸妈看窗上霜花 |\n\n---\n\n## 💌 中华父母小诗句（每晚 1 分钟）\n\n睡前 1 分钟，与爸爸妈妈一起念：\n\n> 「春眠不觉晓，处处闻啼鸟。」\n> 「海上生明月，天涯共此时。」\n> 「锄禾日当午，汗滴禾下土。」\n\n> 这些诗句不在于「背诵」，而在于「温柔地成为 4,000 年文明的一小部分」。\n\n## 🎁 生肖小追踪（用 12 年来观察）\n\n把孩子的出生日加入家庭小日历，每 12 年是一个大循环。每一年全家：\n\n1. 春节时挂孩子属相的小灯笼（如果鼠年，挂小老鼠灯笼）。\n2. 年底给孩子讲一个 ta 属相的故事。\n3. 告诉孩子：「每一次 12 年过去，就是又长大了一轮」。\n\n---\n\n## 21 天中华文化小收成（每月底）\n\n每月最后一天的晚上，与爸爸妈妈围坐在一起，互相分享：\n\n- 我这个月完成了哪个小仪式？\n- 我最喜欢的一句节气歌谣是什么？\n- 下个月我想跟爸妈一起做什么？\n\n> 这就是传承 —— 不严肃的，但每晚上 3 分钟持续 21 天的温柔陪伴。"
    )

    # playground/data.js
    svg_assets = [
        f"../assets/svg/{p.name}"
        for p in sorted((BOOK_DIR / "assets" / "svg").glob("*.svg"))
    ]
    payload = {
        "version": "1.0",
        "festivals": festivals,
        "zodiac": zodiac,
        "idioms": idioms,
        "time_cards": time_cards,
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
