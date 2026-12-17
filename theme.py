"""Screen building blocks for CEPA Finder (Option A). Pure presentation: no data, no logic.

Flags are drawn as inline SVG (no emoji, no external images). Text passed in must already be escaped.
"""
from __future__ import annotations

import math


def _chakra(cx: float, cy: float, r: float) -> str:
    spokes = "".join(
        f'<line x1="{cx:.2f}" y1="{cy:.2f}" x2="{cx + r * math.cos(math.radians(i * 15)):.2f}" y2="{cy + r * math.sin(math.radians(i * 15)):.2f}" stroke="#000080" stroke-width=".45"/>'
        for i in range(24))
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#000080" stroke-width=".7"/>{spokes}<circle cx="{cx}" cy="{cy}" r="1" fill="#000080"/>'


def flag_india(h: int = 20) -> str:
    w = round(h * 1.5)
    return (f'<svg class="flag" width="{w}" height="{h}" viewBox="0 0 30 20" role="img" aria-label="Flag of India">'
            '<rect width="30" height="20" fill="#fff"/><rect width="30" height="6.67" fill="#FF9933"/><rect y="13.33" width="30" height="6.67" fill="#138808"/>'
            + _chakra(15, 10, 2.9) + '<rect width="30" height="20" fill="none" stroke="rgba(15,23,42,.18)" stroke-width=".6"/></svg>')


def flag_oman(h: int = 20) -> str:
    w = h * 2
    # white / red / green bands, red hoist band with a simplified white emblem (crossed swords and dagger)
    emblem = ('<g stroke="#fff" stroke-width=".9" stroke-linecap="round" fill="none"><path d="M4 3.2 12 11M12 3.2 4 11"/></g>'
              '<path d="M8 4.6c1.6 0 2.4 1.4 2 3.2-.3 1.2-1.1 2-2 2.6-.9-.6-1.7-1.4-2-2.6-.4-1.8.4-3.2 2-3.2z" fill="#fff"/><circle cx="8" cy="7.2" r=".7" fill="#C8102E"/>')
    return (f'<svg class="flag" width="{w}" height="{h}" viewBox="0 0 40 20" role="img" aria-label="Flag of Oman">'
            '<rect width="40" height="20" fill="#fff"/><rect y="6.67" width="40" height="6.67" fill="#DB161B"/><rect y="13.33" width="40" height="6.67" fill="#008000"/>'
            '<rect width="10" height="20" fill="#DB161B"/>' + emblem +
            '<rect width="40" height="20" fill="none" stroke="rgba(15,23,42,.18)" stroke-width=".6"/></svg>')


COUNTRY = {"en": ("India", "Oman"), "hi": ("भारत", "ओमान"), "ar": ("الهند", "عُمان")}
TAGLINE = {
    "en": "Two nations. One agreement. Every answer in one place.",
    "hi": "दो राष्ट्र। एक समझौता। हर उत्तर एक ही स्थान पर।",
    "ar": "دولتان. اتفاقية واحدة. كل الإجابات في مكان واحد.",
}
# names of the HS code levels; None means "use the screen's own HS code label"
LEVELS = {"en": ("Chapter", "Heading", "Subheading", "Your code"), "hi": ("अध्याय", "शीर्षक", "उपशीर्षक", None), "ar": ("الفصل", "البند", "البند الفرعي", None)}


def _ico(path: str, size: int = 20, width: float = 1.8, color: str = "currentColor") -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true">{path}</svg>')


TICK = _ico('<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.8 2.8L16.5 9.5"/>', 20, 2.4)
ALERT = _ico('<circle cx="12" cy="12" r="9"/><path d="M12 8v5M12 16v.5"/>', 20, 2.4)
ICONS = {
    "book": '<path d="M5 4h11a3 3 0 013 3v13H8a3 3 0 01-3-3z"/><path d="M5 17a3 3 0 013-3h11"/>',
    "box": '<path d="M4 8l8-4 8 4v8l-8 4-8-4z"/><path d="M4 8l8 4 8-4M12 12v8"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "people": '<circle cx="8" cy="9" r="3"/><circle cx="17" cy="10" r="2.5"/><path d="M3 20c0-3 2-5 5-5s5 2 5 5M14 16c3-1 7 0 7 4"/>',
}


def icon_tile(name: str) -> str:
    return f'<div class="libico">{_ico(ICONS[name], 22, 1.8, "#0E7C86")}</div>'


def brand(logo: str, app: str, lang: str, sub: str) -> str:
    a, b = COUNTRY[lang]
    return f'<div class="brand">{logo}<div><div class="name">{app} <b>{a} ⇄ {b}</b></div><div class="sub">{sub}</div></div></div>'


def hero(lang: str, description: str, inforce: str) -> str:
    a, b = COUNTRY[lang]
    route = ('<svg viewBox="0 0 220 60" preserveAspectRatio="xMidYMid meet" aria-hidden="true"><path d="M4 46Q110-10 216 46" fill="none" stroke="#E9C36A" stroke-width="1.6" stroke-dasharray="3 6" stroke-linecap="round"/>'
             '<circle cx="4" cy="46" r="4" fill="#F59A23"/><circle cx="216" cy="46" r="4" fill="#E03A4E"/><path transform="translate(96 4)" d="M2 14h26l-4 8H7zM9 14V8h10v6M14 8V3" fill="none" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>')
    return (f'<div class="hero"><div class="row"><div class="words"><h1>{TAGLINE[lang]}</h1><p>{description}</p>'
            f'<div class="meta"><span>Annex 2A · 2B · 3B · 8A · 8B</span><span>English · हिन्दी · العربية</span></div><div class="only-phone"><i></i>{inforce}</div></div>'
            f'<div class="corridor"><div>{flag_india(44)}<span>{a}</span></div>{route}<div>{flag_oman(44)}<span>{b}</span></div></div></div></div>')


def way(india_to_oman: bool, label: str, rtl: bool) -> str:
    a, b = (flag_india, flag_oman) if india_to_oman else (flag_oman, flag_india)
    return f'<div class="way">{a(22)}<span aria-hidden="true">{"←" if rtl else "→"}</span>{b(22)}<span>{label}</span></div>'


def ladder(code: str, lang: str, hs_label: str) -> str:
    """Chapter, heading and subheading of the code, then the code itself."""
    names = LEVELS[lang]
    cells = [(names[0], code[:2])]
    if len(code) > 4:
        cells.append((names[1], code[:4]))
    if len(code) > 6:
        cells.append((names[2], f"{code[:4]}.{code[4:6]}"))
    cells.append((names[3] or hs_label, code))
    return '<div class="ladder">' + "".join(f'<div><span>{k}</span><b dir="ltr">{v}</b></div>' for k, v in cells) + "</div>"


def rate_panel(tone: str, basic_label: str, basic: str, now_label: str, now: str, status: str, strike: bool) -> str:
    size = "xl" if len(now) <= 5 else "l" if len(now) <= 14 else "m"
    was = f'<s class="was" dir="auto">{basic}</s>' if strike else f'<span class="was" dir="auto">{basic}</span>'
    return (f'<div class="rate {tone}"><div class="line"><span class="k">{basic_label}</span>{was}</div>'
            f'<div class="line"><b>{now_label}</b><span class="now {size}" dir="auto">{now}</span></div>'
            f'<div class="status">{TICK if tone == "g" else ALERT}<span>{status}</span></div></div>')


def top_list(title: str, rows: list[tuple[int, str, str, float]]) -> str:
    """rows: rank, product (escaped), HS code, trade value."""
    most = max((r[3] for r in rows), default=0) or 1
    body = "".join(f'<div class="r"><span class="n">{rank}</span><div class="nm" title="{name}"><div dir="auto">{name}</div><small>HS {code}</small></div>'
                   f'<div class="bar"><i style="width:{value / most * 100:.1f}%"></i></div><span class="v">{value:,.2f}</span></div>' for rank, name, code, value in rows)
    return f'<div class="toplist"><h3>{title}</h3>{body}</div>'


def share_bar(parts: list[tuple[int, str]]) -> str:
    """A thin bar picturing counts that are printed beside it."""
    total = sum(n for n, _ in parts) or 1
    return '<div class="share">' + "".join(f'<i style="width:{n / total * 100:.2f}%;background:{c}"></i>' for n, c in parts) + "</div>"
