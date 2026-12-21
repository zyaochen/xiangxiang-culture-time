#!/usr/bin/env python3
"""Sync data/culture.json into 13 book/*.md chapters + playground/data.js."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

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


def render_festival(f: dict) -> str:
    return f"""## {f["code"]} · {f["name"]}（{f["lunar_date"]}）

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill">🏮 {f["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">📅 {f["lunar_date"]}</span>
  <span class="enc-pill">🌈 {f["color_word"]}</span>
</div>

- **👶 3 岁指着看**：{f["age3"]}
- **🤔 4 岁为什么**：{f["age4"]}
- **🔬 5–6 岁小科学家**：{f["age5"]}
- **🍽️ 这天该吃**：{f["food"]}
- **✨ 哇！冷知识**：{f["fun_fact"]}
- **🎨 亲子互动**：{f["interaction"]}
</div>
"""


def render_zodiac(z: dict) -> str:
    return f"""## {z["code"]} · {z["name"]}（{z["emoji"]}）

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill">{z["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">🌈 {z["color_word"]}</span>
</div>

- **👶 3 岁指着看**：{z["age3"]}
- **🤔 4 岁为什么**：{z["age4"]}
- **🔬 5–6 岁小科学家**：{z["age5"]}
- **🧠 这是给我的道德启示**：{z["moral_lesson"]}
- **✨ 哇！冷知识**：{z["fun_fact"]}
- *出生年份参考：{z["year_cycle"]}*
</div>
"""


def render_idiom(s: dict) -> str:
    return f"""## {s["code"]} · {s["idiom"]}（{s["source_dynasty"]}）

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill>{s["emoji"]}</span>
  <span class="enc-pill enc-pill-warm">📜 出自{s["source_dynasty"]}</span>
</div>

- **👶 孩子的画面**：{s["age3_meaning"]}
- **📖 寓言小故事**：{s["fable_story"]}
- **🧠 道德启示**：{s["moral_lesson"]}
</div>
"""


def render_time_card(t: dict) -> str:
    return f"""## {t["code"]} · {t["title"]}（{t["flip_label"]}）

<div class="enc-card">
<div class="enc-meta">
  <span class="enc-pill>{t["flip_label"].split(" vs ")[0]}</span>
  <span class="enc-pill enc-pill-warm">{t["flip_label"].split(" vs ")[1]}</span>
</div>

{t["description"]}
</div>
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
        "在本馆的配套「中华美食故事」中，不仅将对应 12 个中华传统节日的代表美食，更通过味道、特色、制作工艺与人们感受茶道及果汁的古代故事，祝福每一个孩子都能理解「中华的胃拥抱中国人的心」。\n\n"
        "> 「吃饭慢下来，美味才会更久」——这句唐朝诗人的教诲，一直传递到今天！"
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

    # 07-09 idiom chapters: 32 idioms split as 11/11/10
    idioms_1 = idioms[:11]
    idioms_2 = idioms[11:22]
    idioms_3 = idioms[22:]
    outputs[BOOK_DIR / "07-idioms-persistence.md"] = (
        "# CULT-07｜中华成语馆·坚持篇｜锲而不舍、精卫填海、女娲补天、夸父追日\n\n"
        "![30 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        "> 本章收录 **前 11 句成语故事**（愚公移山 · 塞翁失马 · 南辕北辙 · 井底之蛙 · 叶公好龙 · 画蛇添足 · 亡羊补牢 · 指鹿为马 · 掩耳盗铃 · 打草惊蛇 · 背水一战），围绕「坚持」、「坚韧」与「责任」。\n\n"
        + "\n".join(render_idiom(s) for s in idioms_1)
    )
    outputs[BOOK_DIR / "08-idioms-wisdom.md"] = (
        "# CULT-08｜中华成语馆·智慧篇｜望梅止渴、夸父追日、精卫填海、女娲补天、对牛弹琴\n\n"
        "![30 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        "> 本章收录 **中段 11 句成语故事**（望梅止渴 · 夸父追日 · 精卫填海 · 女娲补天 · 对牛弹琴 · 班门弄斧 · 三人成虎 · 亡羊得牛 · 盲人摸象），教孩子聪明、方向、真诚、谦卑、补救。\n\n"
        + "\n".join(render_idiom(s) for s in idioms_2)
    )
    outputs[BOOK_DIR / "09-idioms-family.md"] = (
        "# CULT-09｜中华成语馆·父母篇｜画龙点睛、井底蚌精、杯水车薪、狗尾续貂、班门弄斧\n\n"
        "![30 句智慧故事](assets/svg/03-idiom-board.svg)\n\n"
        "> 本章收录 **后段 10 句成语故事**，助孩子与父母互敬互爱，学习尊敬、感恩、聆听、学习与谦虚。\n\n"
        + "\n".join(render_idiom(s) for s in idioms_3)
    )

    # 10-11-12 time chapters
    outputs[BOOK_DIR / "10-time-long-river.md"] = (
        "# CULT-10｜古今对比长廊｜16 张时间长河翻翻卡\n\n"
        "![古今对比长廊](assets/svg/06-time-long-river.svg)\n\n"
        "> 本章收录 **16 张古今对比翻翻卡**（纸 vs 屏、书信 vs 短信、毛笔 vs 键盘），让孩子在手掌上比较古今！\n\n"
        + "\n".join(render_time_card(t) for t in time_cards)
    )
    outputs[BOOK_DIR / "11-year-cycle.md"] = (
        "# CULT-11｜岁月轮回馆｜24 节气的小小年华\n\n"
        "![中国式的一年](assets/svg/04-chinese-year-circle.svg)\n\n"
        "> 本章教孩子通过中华传统的 **二十四节气**，每年 24 个小小的日子，从一片菜叶里时间流转的温柔！"
    )
    outputs[BOOK_DIR / "12-today-cut.md"] = (
        "# CULT-12｜中华文化小仪式｜每月小种植\n\n"
        "> 本章是一个 24 节气年历，每月 2 个节气，由妈妈的双手引导。\n\n"
        "1. **第 1 节气**：出门仰夜色，和孩子看看蒲公英刚刚发芽的图像。\n"
        "2. **第 2 节气**：在田园写一段中华日记，与孩子学习「春夏秋冬」之间的大地鼓音。\n"
        "3. **第 3 节气**：捏一棵剪纸大字，庆祝中华！"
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
