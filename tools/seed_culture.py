#!/usr/bin/env python3
"""Generate the verified culture-time SSOT for 《想想的中国文化与时间长河馆》.

Outputs data/culture.json with:
  - 12 traditional festivals (春节 / 元宵 / 清明 / 端午 / 七夕 / 中秋 / 重阳 / 腊八 / 小年 / 除夕 / 立春 / 冬至)
  - 12 zodiac animals (鼠牛虎兔龙蛇马羊猴鸡狗猪)
  - 60 idiom stories (成语故事) in five thematic chapters of 12
  - 20 Chinese myth stories (神话故事) in two chapters of 10
  - 20 real Chinese history stories (历史故事) in two chapters of 10
  - 16 from-ancient-to-today flip cards (古今对比翻翻卡)

The base 65 entries live in seed_culture_base.py, the 35 new idioms in
seed_culture_idioms_ext.py, myths in seed_culture_myths.py, history in
seed_culture_history.py. Chapter order comes from culture_groups.py.

All text written specifically for 3–6 year-olds; "mix the old with the new, gently".
"""

from __future__ import annotations

import json
from pathlib import Path

from culture_groups import ALL_HISTORY_IDS, ALL_IDIOM_IDS, ALL_MYTH_IDS
from seed_culture_base import BASE
from seed_culture_history import HISTORY
from seed_culture_idioms_ext import NEW_IDIOMS
from seed_culture_myths import MYTHS

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "culture.json"

IDIOM_KEYS = (
    "id",
    "code",
    "source_dynasty",
    "emoji",
    "idiom",
    "age3_meaning",
    "fable_story",
    "moral_lesson",
    "color_word",
)
MYTH_KEYS = (
    "id",
    "code",
    "source",
    "emoji",
    "name",
    "age3",
    "story",
    "moral_lesson",
    "color_word",
)
HISTORY_KEYS = (
    "id",
    "code",
    "era",
    "emoji",
    "title",
    "age3",
    "story",
    "moral_lesson",
    "color_word",
)


def _row(keys: tuple[str, ...], values: tuple) -> dict:
    assert len(keys) == len(values), f"row length mismatch: {values[0]}"
    return dict(zip(keys, values))


def _ordered(rows: list[dict], ids: list[str], label: str) -> list[dict]:
    by_id = {r["id"]: r for r in rows}
    missing = [i for i in ids if i not in by_id]
    extra = [i for i in by_id if i not in set(ids)]
    assert not missing and not extra, f"{label}: missing={missing} extra={extra}"
    return [by_id[i] for i in ids]


def _build_idioms() -> list[dict]:
    rows = [{k: s[k] for k in IDIOM_KEYS} for s in BASE["idioms"]]
    for row in NEW_IDIOMS:
        rows.append(_row(("id",) + IDIOM_KEYS[2:], row))
    ordered = _ordered(rows, ALL_IDIOM_IDS, "idioms")
    out = []
    for i, r in enumerate(ordered):
        d = {"id": r["id"], "code": f"I{i + 1:02d}"}
        for k in IDIOM_KEYS[2:]:
            d[k] = r[k]
        out.append(d)
    return out


def _build_myths() -> list[dict]:
    rows = [_row(("id",) + MYTH_KEYS[2:], t) for t in MYTHS]
    ordered = _ordered(rows, ALL_MYTH_IDS, "myths")
    out = []
    for i, r in enumerate(ordered):
        d = {"id": r["id"], "code": f"M{i + 1:02d}"}
        for k in MYTH_KEYS[2:]:
            d[k] = r[k]
        out.append(d)
    return out


def _build_history() -> list[dict]:
    rows = [_row(("id",) + HISTORY_KEYS[2:], t) for t in HISTORY]
    ordered = _ordered(rows, ALL_HISTORY_IDS, "history")
    out = []
    for i, r in enumerate(ordered):
        d = {"id": r["id"], "code": f"H{i + 1:02d}"}
        for k in HISTORY_KEYS[2:]:
            d[k] = r[k]
        out.append(d)
    return out


def build_payload() -> dict:
    return {
        "festivals": BASE["festivals"],
        "zodiac": BASE["zodiac"],
        "idioms": _build_idioms(),
        "myths": _build_myths(),
        "history": _build_history(),
        "time_cards": BASE["time_cards"],
    }


def main() -> int:
    payload = build_payload()
    assert len(payload["festivals"]) == 12
    assert len(payload["zodiac"]) == 12
    assert len(payload["idioms"]) == 60
    assert len(payload["myths"]) == 20
    assert len(payload["history"]) == 20
    assert len(payload["time_cards"]) == 16
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"OK: wrote 12 festivals + 12 zodiac + 60 idioms + 20 myths + "
        f"20 history + 16 time cards to {OUT_PATH}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
