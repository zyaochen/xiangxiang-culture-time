#!/usr/bin/env python3
"""Deterministic storybook card SVG illustrator for all 140 culture-time entries."""

from __future__ import annotations

import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "culture.json"
CARDS_DIR = ROOT / "book" / "assets" / "cards"

FONT = "'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif"


def _clip(text: str, n: int) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"


FESTIVAL_THEMES: dict[str, tuple[str, str, str, str]] = {
    "chinese-new-year": ("#FFF0EB", "#FCD9CC", "#C23616", "lantern"),
    "lantern-festival": ("#FFF5E6", "#FDE0B6", "#D97706", "lantern_moon"),
    "qingming": ("#ECFDF5", "#C7F4DE", "#1F6E4A", "kite_willow"),
    "dragon-boat": ("#EBF8F4", "#BDEADF", "#0F766E", "dragon_boat"),
    "qixi": ("#EEF2FF", "#D5DCFF", "#4338CA", "star_bridge"),
    "mid-autumn": ("#FFFBEB", "#FDE68A", "#B45309", "full_moon"),
    "chongyang": ("#FFF4EC", "#FED7AA", "#C2410C", "autumn_hill"),
    "laba": ("#FEF3EC", "#F9D6BD", "#9A3412", "warm_bowl"),
    "xiaonian": ("#FFF1F2", "#FECDD3", "#BE123C", "hearth_sweet"),
    "new-year-eve": ("#FEF2F2", "#FECACA", "#B91C1C", "firework_home"),
    "lichun": ("#F0FDF4", "#BBF7D0", "#15803D", "spring_sprout"),
    "dongzhi": ("#EFF6FF", "#BFDBFE", "#1D4ED8", "winter_snow"),
}

ZODIAC_BRANCHES: dict[str, tuple[str, str, str, str]] = {
    "rat": ("子", "#FEF3C7", "#B45309", "机灵 · 细心"),
    "ox": ("丑", "#ECFDF5", "#166534", "踏实 · 勤劳"),
    "tiger": ("寅", "#FFF1EC", "#C2410C", "勇敢 · 担当"),
    "rabbit": ("卯", "#FDF2F8", "#BE185D", "温柔 · 敏捷"),
    "dragon": ("辰", "#EFF6FF", "#1D4ED8", "大气 · 梦想"),
    "snake": ("巳", "#F0FDF4", "#15803D", "沉静 · 智慧"),
    "horse": ("午", "#FFF7ED", "#C2410C", "奔放 · 进取"),
    "ram": ("未", "#F0FDFA", "#0F766E", "和善 · 分享"),
    "monkey": ("申", "#FEFCE8", "#A16207", "聪慧 · 好奇"),
    "rooster": ("酉", "#FEF2F2", "#B91C1C", "守时 · 自信"),
    "dog": ("戌", "#FFFBEB", "#92400E", "忠诚 · 友善"),
    "pig": ("亥", "#FDF4FF", "#86198F", "宽厚 · 乐天"),
}


def _festival_scene(motif: str, accent: str) -> str:
    if motif == "lantern":
        return (
            '<path d="M40,56 Q220,76 400,56" fill="none" stroke="#B91C1C" stroke-width="2.5"/>'
            '<g transform="translate(115,62)">'
            '<rect x="-26" y="10" width="52" height="60" rx="24" fill="#DC2626" stroke="#991B1B" stroke-width="2"/>'
            '<rect x="-12" y="4" width="24" height="8" rx="3" fill="#F59E0B"/>'
            '<rect x="-12" y="68" width="24" height="8" rx="3" fill="#F59E0B"/>'
            '<line x1="0" y1="76" x2="0" y2="96" stroke="#F59E0B" stroke-width="3"/>'
            '<ellipse cx="0" cy="40" rx="12" ry="28" fill="none" stroke="#FCA5A5" stroke-width="1.5"/>'
            "</g>"
            '<g transform="translate(325,62)">'
            '<rect x="-26" y="10" width="52" height="60" rx="24" fill="#EF4444" stroke="#991B1B" stroke-width="2"/>'
            '<rect x="-12" y="4" width="24" height="8" rx="3" fill="#F59E0B"/>'
            '<rect x="-12" y="68" width="24" height="8" rx="3" fill="#F59E0B"/>'
            '<line x1="0" y1="76" x2="0" y2="96" stroke="#F59E0B" stroke-width="3"/>'
            "</g>"
            '<circle cx="220" cy="116" r="44" fill="#FFFDF8" stroke="#DC2626" stroke-width="2.5" opacity="0.95"/>'
        )
    if motif == "lantern_moon":
        return (
            '<circle cx="348" cy="64" r="32" fill="#FDE047" opacity="0.9"/>'
            '<circle cx="348" cy="64" r="42" fill="#FDE047" opacity="0.22"/>'
            '<path d="M50,180 Q220,152 390,180 L390,210 L50,210 Z" fill="#FDE68A" opacity="0.45"/>'
            '<circle cx="110" cy="112" r="24" fill="#F97316" opacity="0.88"/>'
            '<line x1="110" y1="82" x2="110" y2="88" stroke="#9A3412" stroke-width="3"/>'
            '<line x1="110" y1="136" x2="110" y2="152" stroke="#F59E0B" stroke-width="2.5"/>'
            '<circle cx="220" cy="116" r="44" fill="#FFFDF8" stroke="#D97706" stroke-width="2.5"/>'
        )
    if motif == "kite_willow":
        return (
            '<path d="M44,186 Q150,145 270,174 T396,162 L396,208 L44,208 Z" fill="#86EFAC" opacity="0.55"/>'
            '<path d="M62,40 Q88,92 72,155" fill="none" stroke="#15803D" stroke-width="3"/>'
            '<ellipse cx="78" cy="82" rx="10" ry="4" transform="rotate(-25 78 82)" fill="#22C55E"/>'
            '<ellipse cx="80" cy="112" rx="10" ry="4" transform="rotate(20 80 112)" fill="#22C55E"/>'
            '<polygon points="344,54 370,80 344,106 318,80" fill="#FB923C" stroke="#C2410C" stroke-width="2"/>'
            '<path d="M344,106 Q334,132 350,152" fill="none" stroke="#C2410C" stroke-width="1.8" stroke-dasharray="4 3"/>'
            '<circle cx="220" cy="116" r="44" fill="#FFFDF8" stroke="#1F6E4A" stroke-width="2.5"/>'
        )
    if motif == "dragon_boat":
        return (
            '<path d="M34,174 Q95,160 155,174 T280,174 T406,174 L406,208 L34,208 Z" fill="#5EEAD4" opacity="0.55"/>'
            '<path d="M76,168 Q220,192 364,168 L348,154 Q220,172 92,154 Z" fill="#0F766E"/>'
            '<polygon points="338,108 370,126 338,142" fill="#22C55E" stroke="#15803D" stroke-width="2"/>'
            '<circle cx="220" cy="112" r="44" fill="#FFFDF8" stroke="#0F766E" stroke-width="2.5"/>'
        )
    if motif == "star_bridge":
        return (
            '<rect x="20" y="34" width="400" height="176" rx="14" fill="#1E1B4B" opacity="0.1"/>'
            '<path d="M40,172 Q220,96 400,172" fill="none" stroke="#6366F1" stroke-width="4" stroke-dasharray="8 6" opacity="0.7"/>'
            '<circle cx="96" cy="74" r="5" fill="#F59E0B"/>'
            '<circle cx="132" cy="58" r="3.5" fill="#6366F1"/>'
            '<circle cx="348" cy="72" r="5.5" fill="#F59E0B"/>'
            '<circle cx="312" cy="56" r="3.5" fill="#6366F1"/>'
            '<circle cx="220" cy="116" r="44" fill="#FFFDF8" stroke="#4338CA" stroke-width="2.5"/>'
        )
    if motif == "full_moon":
        return (
            '<circle cx="344" cy="78" r="38" fill="#FDE047" opacity="0.92"/>'
            '<circle cx="344" cy="78" r="49" fill="#FDE047" opacity="0.22"/>'
            '<path d="M44,186 Q140,152 240,178 T396,170 L396,208 L44,208 Z" fill="#FCD34D" opacity="0.35"/>'
            '<ellipse cx="96" cy="88" rx="34" ry="12" fill="#FFFDF8" opacity="0.85"/>'
            '<circle cx="220" cy="116" r="44" fill="#FFFDF8" stroke="#B45309" stroke-width="2.5"/>'
        )
    if motif == "autumn_hill":
        return (
            '<path d="M32,190 Q125,118 220,166 T408,144 L408,208 L32,208 Z" fill="#FDBA74" opacity="0.6"/>'
            '<path d="M32,196 Q160,150 280,182 T408,172 L408,208 L32,208 Z" fill="#FB923C" opacity="0.45"/>'
            '<circle cx="96" cy="78" r="16" fill="#F59E0B" opacity="0.85"/>'
            '<circle cx="346" cy="74" r="14" fill="#EA580C" opacity="0.75"/>'
            '<circle cx="220" cy="116" r="44" fill="#FFFDF8" stroke="#C2410C" stroke-width="2.5"/>'
        )
    if motif == "winter_snow":
        return (
            '<path d="M32,184 Q150,154 260,176 T408,168 L408,208 L32,208 Z" fill="#DBEAFE" opacity="0.85"/>'
            '<g stroke="#60A5FA" stroke-width="2" stroke-linecap="round">'
            '<line x1="94" y1="68" x2="94" y2="96"/><line x1="80" y1="82" x2="108" y2="82"/>'
            '<line x1="346" y1="64" x2="346" y2="92"/><line x1="332" y1="78" x2="360" y2="78"/>'
            "</g>"
            '<circle cx="220" cy="116" r="44" fill="#FFFDF8" stroke="#1D4ED8" stroke-width="2.5"/>'
        )
    # Default warm motif (warm_bowl, hearth_sweet, firework_home, spring_sprout)
    return (
        f'<path d="M32,186 Q150,150 265,178 T408,166 L408,208 L32,208 Z" fill="{accent}" opacity="0.16"/>'
        f'<circle cx="102" cy="82" r="20" fill="{accent}" opacity="0.15"/>'
        f'<circle cx="340" cy="82" r="24" fill="{accent}" opacity="0.15"/>'
        f'<circle cx="220" cy="116" r="44" fill="#FFFDF8" stroke="{accent}" stroke-width="2.5"/>'
    )


def render_festival_svg(f: dict) -> str:
    bg, band, accent, motif = FESTIVAL_THEMES.get(
        f["id"], ("#FFF7ED", "#FED7AA", "#C85A32", "lantern")
    )
    scene = _festival_scene(motif, accent)
    title = escape(f["name"].split("（")[0])
    lunar = escape(f["lunar_date"])
    food = escape(f["food"][:20])
    emoji = escape(f["emoji"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" width="440" height="250" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg}"/>
      <stop offset="100%" stop-color="{band}"/>
    </linearGradient>
    <radialGradient id="sunGlow" cx="18%" cy="16%" r="68%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="3" y="3" width="434" height="244" rx="20" fill="url(#bg)" stroke="{accent}" stroke-width="1.8" stroke-opacity="0.48"/>
  <rect x="4" y="4" width="432" height="242" rx="19" fill="url(#sunGlow)"/>
  <rect x="10" y="10" width="420" height="230" rx="15" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity="0.62"/>
  {scene}
  <text x="220" y="131" text-anchor="middle" font-size="44" font-family={FONT!r}>{emoji}</text>
  <rect x="18" y="16" width="128" height="26" rx="13" fill="#FFFDF8" stroke="{accent}" stroke-width="1.3"/>
  <text x="82" y="33" text-anchor="middle" font-size="11.5" font-weight="700" fill="{accent}" font-family={FONT!r}>📅 {lunar}</text>
  <rect x="18" y="184" width="408" height="52" rx="12" fill="{accent}" opacity="0.1"/>
  <rect x="16" y="182" width="408" height="52" rx="12" fill="#FFFDF8" fill-opacity="0.95" stroke="{accent}" stroke-width="1.2" stroke-opacity="0.38"/>
  <text x="220" y="204" text-anchor="middle" font-size="16" font-weight="800" fill="#2B2D3C" font-family={FONT!r}>{title}</text>
  <text x="220" y="224" text-anchor="middle" font-size="11.5" font-weight="600" fill="#5D6475" font-family={FONT!r}>🍽️ 节令味：{food}</text>
</svg>
'''


def render_zodiac_svg(z: dict) -> str:
    branch, tint, accent, traits = ZODIAC_BRANCHES.get(
        z["id"], ("子", "#FFF7ED", "#C23616", "勇敢 · 温暖")
    )
    name = escape(z["name"])
    emoji = escape(z["emoji"])
    years = escape(z["year_cycle"][:26])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" width="440" height="250" role="img" aria-label="{name}">
  <defs>
    <radialGradient id="zodiacGlow" cx="24%" cy="18%" r="76%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="3" y="3" width="434" height="244" rx="20" fill="{tint}" stroke="{accent}" stroke-width="1.8" stroke-opacity="0.5"/>
  <rect x="4" y="4" width="432" height="242" rx="19" fill="url(#zodiacGlow)"/>
  <rect x="10" y="10" width="420" height="230" rx="15" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity="0.65"/>
  <ellipse cx="220" cy="176" rx="52" ry="7" fill="{accent}" opacity="0.13"/>
  <circle cx="220" cy="108" r="68" fill="#FFFDF8" stroke="{accent}" stroke-width="2.4" stroke-dasharray="6 4"/>
  <circle cx="220" cy="108" r="56" fill="{tint}" stroke="{accent}" stroke-width="1.8"/>
  <text x="220" y="126" text-anchor="middle" font-size="52" font-family={FONT!r}>{emoji}</text>
  <rect x="24" y="22" width="44" height="44" rx="10" fill="{accent}"/>
  <text x="46" y="51" text-anchor="middle" font-size="22" font-weight="800" fill="#FFFDF8" font-family={FONT!r}>{branch}</text>
  <rect x="310" y="24" width="106" height="28" rx="14" fill="#FFFDF8" stroke="{accent}" stroke-width="1.4"/>
  <text x="363" y="42" text-anchor="middle" font-size="11.5" font-weight="700" fill="{accent}" font-family={FONT!r}>{traits}</text>
  <rect x="20" y="184" width="404" height="52" rx="12" fill="{accent}" opacity="0.1"/>
  <rect x="18" y="182" width="404" height="52" rx="12" fill="#FFFDF8" stroke="{accent}" stroke-width="1.2" stroke-opacity="0.38"/>
  <text x="220" y="204" text-anchor="middle" font-size="16" font-weight="800" fill="#2B2D3C" font-family={FONT!r}>十二生肖 · {name}</text>
  <text x="220" y="224" text-anchor="middle" font-size="11" font-weight="600" fill="#5D6475" font-family={FONT!r}>🗓️ {years}</text>
</svg>
'''


def render_idiom_svg(s: dict) -> str:
    idiom = escape(s["idiom"])
    emoji = escape(s["emoji"])
    src = escape(s["source_dynasty"][:24])
    moral = escape(_clip(s["age3_meaning"], 26))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" width="440" height="250" role="img" aria-label="{idiom}">
  <defs>
    <linearGradient id="scrollWood" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#B46224"/><stop offset="50%" stop-color="#8A3E12"/><stop offset="100%" stop-color="#6B2F0C"/>
    </linearGradient>
    <radialGradient id="scrollPaper" cx="25%" cy="20%" r="80%">
      <stop offset="0%" stop-color="#FFFDF8"/><stop offset="100%" stop-color="#F7EEDB"/>
    </radialGradient>
  </defs>
  <rect x="3" y="3" width="434" height="244" rx="20" fill="#FAF3E3" stroke="#C8A97E" stroke-width="1.8"/>
  <!-- Scroll rollers with wood sheen -->
  <rect x="18" y="20" width="16" height="210" rx="6" fill="url(#scrollWood)" stroke="#6B2F0C" stroke-width="1.4"/>
  <rect x="406" y="20" width="16" height="210" rx="6" fill="url(#scrollWood)" stroke="#6B2F0C" stroke-width="1.4"/>
  <rect x="36" y="31" width="372" height="194" rx="8" fill="#8A5A2B" opacity="0.1"/>
  <rect x="34" y="28" width="372" height="194" rx="8" fill="url(#scrollPaper)" stroke="#DFC9A4" stroke-width="1.5"/>
  <!-- Subtle ink mountains -->
  <path d="M36,184 Q120,126 210,164 T404,142 L404,220 L36,220 Z" fill="#EFE4CE" opacity="0.58"/>
  <!-- Red seal stamp -->
  <rect x="352" y="42" width="34" height="34" rx="6" fill="#C23616"/>
  <rect x="354" y="44" width="30" height="30" rx="4.5" fill="none" stroke="#FDE2D8" stroke-width="1" opacity="0.65"/>
  <text x="369" y="65" text-anchor="middle" font-size="18" font-weight="800" fill="#FFFDF8" font-family={FONT!r}>典</text>
  <!-- Center emblem & title -->
  <circle cx="116" cy="112" r="40" fill="#FFF4E6" stroke="#C23616" stroke-width="2"/>
  <text x="116" y="127" text-anchor="middle" font-size="40" font-family={FONT!r}>{emoji}</text>
  <text x="176" y="102" font-size="26" font-weight="800" fill="#2B2D3C" font-family={FONT!r}>{idiom}</text>
  <text x="176" y="130" font-size="12" font-weight="700" fill="#9A3412" font-family={FONT!r}>📜 {src}</text>
  <line x1="56" y1="168" x2="384" y2="168" stroke="#E6D5B8" stroke-width="1.4" stroke-dasharray="4 3"/>
  <text x="220" y="198" text-anchor="middle" font-size="12.5" font-weight="700" fill="#4B5563" font-family={FONT!r}>💡 {moral}</text>
</svg>
'''


def render_time_card_svg(t: dict) -> str:
    title = escape(t["title"])
    flip = escape(t["flip_label"])
    parts = [p.strip() for p in t["title"].split("vs")]
    left = escape(parts[0] if parts else t["title"])
    right = escape(parts[1] if len(parts) > 1 else "今天")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" width="440" height="250" role="img" aria-label="{title}">
  <rect x="3" y="3" width="434" height="244" rx="20" fill="#FFFDF8" stroke="#D4C5A9" stroke-width="2"/>
  <!-- Left: Ancient -->
  <rect x="18" y="20" width="184" height="162" rx="14" fill="#FEF3C7" stroke="#D97706" stroke-width="1.8"/>
  <text x="110" y="48" text-anchor="middle" font-size="12" font-weight="800" fill="#92400E" font-family={FONT!r}>⏳ 很久以前</text>
  <text x="110" y="114" text-anchor="middle" font-size="22" font-weight="800" fill="#78350F" font-family={FONT!r}>{left}</text>
  <!-- Right: Modern -->
  <rect x="238" y="20" width="184" height="162" rx="14" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.8"/>
  <text x="330" y="48" text-anchor="middle" font-size="12" font-weight="800" fill="#075985" font-family={FONT!r}>✨ 今天我们</text>
  <text x="330" y="114" text-anchor="middle" font-size="22" font-weight="800" fill="#0C4A6E" font-family={FONT!r}>{right}</text>
  <!-- Center arrow badge -->
  <circle cx="220" cy="101" r="22" fill="#C23616" stroke="#FFFDF8" stroke-width="3"/>
  <text x="220" y="108" text-anchor="middle" font-size="16" font-weight="800" fill="#FFFDF8" font-family={FONT!r}>→</text>
  <!-- Bottom summary -->
  <rect x="18" y="194" width="404" height="38" rx="10" fill="#F6F1E4" stroke="#E5DAC3" stroke-width="1.2"/>
  <text x="220" y="218" text-anchor="middle" font-size="12" font-weight="700" fill="#374151" font-family={FONT!r}>🔄 {flip[:32]}</text>
</svg>
'''


def render_myth_svg(m: dict) -> str:
    name = escape(m["name"])
    emoji = escape(m["emoji"])
    src = escape("✨ 神话 · " + _clip(m["source"], 15))
    moral = escape(_clip(m["moral_lesson"], 26))
    age3 = escape(_clip(m["age3"], 20))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" width="440" height="250" role="img" aria-label="{name}">
  <defs>
    <linearGradient id="mythSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#EEF2FF"/>
      <stop offset="100%" stop-color="#FDF4FF"/>
    </linearGradient>
    <radialGradient id="mythGlow" cx="20%" cy="16%" r="72%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.78"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="3" y="3" width="434" height="244" rx="20" fill="url(#mythSky)" stroke="#7C5DBA" stroke-width="1.8" stroke-opacity="0.52"/>
  <rect x="4" y="4" width="432" height="242" rx="19" fill="url(#mythGlow)"/>
  <rect x="10" y="10" width="420" height="230" rx="15" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity="0.65"/>
  <!-- Cloud sea -->
  <path d="M20,168 Q90,140 160,164 T300,158 T420,166 L420,210 L20,210 Z" fill="#C7D2FE" opacity="0.5"/>
  <circle cx="352" cy="58" r="26" fill="#FDE68A" opacity="0.9"/>
  <circle cx="352" cy="58" r="36" fill="#FDE68A" opacity="0.2"/>
  <circle cx="84" cy="54" r="4" fill="#A78BFA"/>
  <circle cx="118" cy="40" r="3" fill="#A78BFA"/>
  <circle cx="62" cy="88" r="3" fill="#A78BFA"/>
  <!-- Center emblem & title -->
  <circle cx="112" cy="112" r="42" fill="#FFFDF8" stroke="#7C5DBA" stroke-width="2" stroke-dasharray="6 4"/>
  <text x="112" y="128" text-anchor="middle" font-size="42" font-family={FONT!r}>{emoji}</text>
  <text x="172" y="98" font-size="24" font-weight="800" fill="#2B2D3C" font-family={FONT!r}>{name}</text>
  <text x="172" y="126" font-size="11.5" font-weight="700" fill="#5B21B6" font-family={FONT!r}>{src}</text>
  <text x="172" y="148" font-size="10.5" font-weight="600" fill="#6B7280" font-family={FONT!r}>{age3}</text>
  <rect x="18" y="184" width="404" height="48" rx="12" fill="#FFFDF8" fill-opacity="0.94" stroke="#7C5DBA" stroke-width="1.2" stroke-opacity="0.35"/>
  <text x="220" y="212" text-anchor="middle" font-size="12.5" font-weight="700" fill="#4B5563" font-family={FONT!r}>💡 {moral}</text>
</svg>
'''


def render_history_svg(h: dict) -> str:
    title = escape(h["title"])
    emoji = escape(h["emoji"])
    era = escape("📜 历史 · " + _clip(h["era"], 15))
    moral = escape(_clip(h["moral_lesson"], 26))
    age3 = escape(_clip(h["age3"], 20))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 250" width="440" height="250" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="histPaper" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#FFF8E7"/>
      <stop offset="100%" stop-color="#FDE8C8"/>
    </linearGradient>
    <radialGradient id="histGlow" cx="20%" cy="16%" r="72%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="3" y="3" width="434" height="244" rx="20" fill="url(#histPaper)" stroke="#B45309" stroke-width="1.8" stroke-opacity="0.52"/>
  <rect x="4" y="4" width="432" height="242" rx="19" fill="url(#histGlow)"/>
  <rect x="10" y="10" width="420" height="230" rx="15" fill="none" stroke="#FFFFFF" stroke-width="1.2" stroke-opacity="0.65"/>
  <!-- Bamboo slips & ink hill -->
  <path d="M24,168 Q110,136 196,160 T416,150 L416,210 L24,210 Z" fill="#FDE68A" opacity="0.45"/>
  <g stroke="#B45309" stroke-width="1.4" opacity="0.45">
    <line x1="46" y1="44" x2="46" y2="70"/>
    <line x1="58" y1="44" x2="58" y2="70"/>
    <line x1="70" y1="44" x2="70" y2="70"/>
    <line x1="40" y1="50" x2="76" y2="50"/>
    <line x1="40" y1="64" x2="76" y2="64"/>
  </g>
  <!-- Red seal stamp -->
  <rect x="378" y="42" width="30" height="30" rx="6" fill="#C23616"/>
  <text x="393" y="63" text-anchor="middle" font-size="15" font-weight="800" fill="#FFFDF8" font-family={FONT!r}>史</text>
  <!-- Center emblem & title -->
  <circle cx="112" cy="112" r="42" fill="#FFFDF8" stroke="#B45309" stroke-width="2"/>
  <text x="112" y="128" text-anchor="middle" font-size="42" font-family={FONT!r}>{emoji}</text>
  <text x="172" y="98" font-size="25" font-weight="800" fill="#2B2D3C" font-family={FONT!r}>{title}</text>
  <text x="172" y="126" font-size="11.5" font-weight="700" fill="#92400E" font-family={FONT!r}>{era}</text>
  <text x="172" y="148" font-size="10.5" font-weight="600" fill="#6B7280" font-family={FONT!r}>{age3}</text>
  <rect x="18" y="184" width="404" height="48" rx="12" fill="#FFFDF8" fill-opacity="0.94" stroke="#B45309" stroke-width="1.2" stroke-opacity="0.35"/>
  <text x="220" y="212" text-anchor="middle" font-size="12.5" font-weight="700" fill="#4B5563" font-family={FONT!r}>💡 {moral}</text>
</svg>
'''


def build_all_cards(check: bool = False) -> list[str]:
    culture = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    jobs: list[tuple[str, str]] = []
    for f in culture["festivals"]:
        jobs.append((f"festival-{f['id']}.svg", render_festival_svg(f)))
    for z in culture["zodiac"]:
        jobs.append((f"zodiac-{z['id']}.svg", render_zodiac_svg(z)))
    for s in culture["idioms"]:
        jobs.append((f"idiom-{s['id']}.svg", render_idiom_svg(s)))
    for m in culture["myths"]:
        jobs.append((f"myth-{m['id']}.svg", render_myth_svg(m)))
    for h in culture["history"]:
        jobs.append((f"history-{h['id']}.svg", render_history_svg(h)))
    for t in culture["time_cards"]:
        jobs.append((f"time-{t['id']}.svg", render_time_card_svg(t)))

    stale: list[str] = []
    for fname, svg in jobs:
        dest = CARDS_DIR / fname
        if check:
            if not dest.exists() or dest.read_text(encoding="utf-8") != svg:
                stale.append(fname)
        else:
            dest.write_text(svg, encoding="utf-8")
    return stale, len(jobs)


if __name__ == "__main__":
    import argparse
    import sys

    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    bad, total = build_all_cards(check=args.check)
    if bad:
        print("CARD SVG STALE:", ", ".join(bad[:10]), file=sys.stderr)
        sys.exit(1)
    print(f"OK: {total} culture-time card SVGs verified.")
