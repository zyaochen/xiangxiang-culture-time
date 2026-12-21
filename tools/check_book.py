#!/usr/bin/env python3
"""Integrity & privacy checks for 《想想的中国文化与时间长河馆》."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK_DIR = ROOT / "book"
DATA_DIR = ROOT / "data"

IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
FORBIDDEN_PATTERNS = (
    re.compile(r"byted\.org|bytedance\.net", re.IGNORECASE),
    re.compile(r"/Users/[a-zA-Z0-9._-]+/"),
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    parser.parse_args()

    errs: list[str] = []
    culture = json.loads((DATA_DIR / "culture.json").read_text(encoding="utf-8"))
    if len(culture["festivals"]) != 12:
        errs.append(f"Expected 12 festivals, got {len(culture['festivals'])}")
    if len(culture["zodiac"]) != 12:
        errs.append(f"Expected 12 zodiac stories, got {len(culture['zodiac'])}")
    if len(culture["idioms"]) != 25:
        errs.append(f"Expected 25 idioms, got {len(culture['idioms'])}")
    if len(culture["time_cards"]) != 16:
        errs.append(f"Expected 16 time cards, got {len(culture['time_cards'])}")

    md_files = sorted(BOOK_DIR.glob("*.md"))
    if len(md_files) != 13:
        errs.append(f"Expected 13 markdown files in book/, got {len(md_files)}")

    for md in md_files:
        txt = md.read_text(encoding="utf-8")
        for m in IMG_RE.finditer(txt):
            target = m.group(1)
            if target.startswith(("http://", "https://")):
                errs.append(f"{md.name}: external image URL forbidden: {target}")
            elif not (md.parent / target).exists():
                errs.append(f"{md.name}: broken image ref: {target}")
        for pat in FORBIDDEN_PATTERNS:
            if pat.search(txt):
                errs.append(f"{md.name}: forbidden internal pattern matched")

    if errs:
        for e in errs:
            print("CHECK FAIL:", e, file=sys.stderr)
        return 1
    print(
        f"OK: all {len(md_files)} chapters, {len(culture['festivals'])} festivals, "
        f"{len(culture['zodiac'])} zodiac stories, {len(culture['idioms'])} idioms, "
        f"{len(culture['time_cards'])} time cards, images, and privacy checks passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
