"""CEPA rules engine. Every rate, rule and document comes from the fixed tables in data/.

No AI and no network here: the same input always gives the same answer.
"""
from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from pathlib import Path

import pandas as pd
from rapidfuzz import fuzz, utils

DATA = Path(__file__).resolve().parent / "data"
IN_OM, OM_IN = "IN-OM", "OM-IN"
AS_OF = "16 December 2026"

SRC_2B = "CEPA Annex 2B, Oman's tariff schedule (basic rate as on 1 April 2022)"
SRC_2A = "CEPA Annex 2A, India's tariff schedule (basic rate as on 1 April 2022)"
URL = {
    "2A": "https://www.commerce.gov.in/files/2025-12/17062025_Final-Updated_2A-India-Goods-Schedule-Cleanv2-uploaded.pdf",
    "2B": "https://www.commerce.gov.in/files/2025-12/17062025_Final-2B-Oman-Goods-Schedule-Clean-uploaded.pdf",
    "3": "https://www.commerce.gov.in/files/2025-12/7.-Chapter-3-Rules-Of-Origin.pdf",
    "3B": "https://www.commerce.gov.in/files/2025-12/9.-Annex-3B-Product-Specific-Rules.pdf",
    "8A": "https://www.commerce.gov.in/files/2025-12/17062025-Final-8A-India-Service-Schedule-Clean-uploaded.pdf",
    "8B": "https://www.commerce.gov.in/files/2025-12/17062025-Final-8B-Oman-Services-Schedule-Clean-uploaded.pdf",
    "CEPA": "https://www.commerce.gov.in/files/2025-12/1.-Table-of-Content.pdf",
    "NOTIF_ADVISORY": "https://chennaicustoms.gov.in/wp-content/uploads/2026/08/ICES-Advisory-33_2026-Implementation-of-India-Oman-CEPA-in-Customs-EDI-Systems-%E2%80%93-reg.pdf",
}
NOTIF = "Notification No. 20/2026-Customs dated 31 May 2026"


@lru_cache(maxsize=1)
def tables() -> dict[str, pd.DataFrame]:
    names = {"oman": "oman_tariff_2b", "india": "india_tariff_2a", "exports": "top100_exports", "imports": "top100_imports",
             "psr": "psr", "docs": "documents", "svc_oman": "services_oman", "svc_india": "services_india", "syn": "synonyms", "notif": "notif20_2026", "alias": "aliases"}
    return {k: pd.read_csv(DATA / f"{v}.csv", dtype=str, encoding="utf-8", keep_default_na=False) for k, v in names.items()}


def digits(text: str) -> str:
    return re.sub(r"\D", "", str(text or ""))


def is_code(text: str) -> bool:
    """True when the input is an HS code (digits, dots, spaces only), 4 to 10 digits long."""
    s = str(text or "").strip()
    return bool(re.fullmatch(r"[\d .]+", s)) and 4 <= len(digits(s)) <= 10


def schedule(direction: str) -> pd.DataFrame:
    """The importing country's schedule."""
    return tables()["oman" if direction == IN_OM else "india"]


def top100(direction: str) -> pd.DataFrame:
    return tables()["exports" if direction == IN_OM else "imports"]


def lines_for(direction: str, code: str, exact: bool = True) -> pd.DataFrame:
    """Tariff lines of the importing country for an HS code.

    India and Oman use different 7th and 8th digits, so an 8-digit Indian code is matched on its first
    6 digits in Oman's schedule. For imports into India an exact 8-digit code returns that line only.
    """
    c = digits(code)
    s = schedule(direction)
    if len(c) < 4:
        return s.iloc[0:0]
    if direction == OM_IN and exact and len(c) >= 8:
        hit = s[s["hs8"] == c[:8]]
        if len(hit):
            return hit
    return s[s["hs8"].str.startswith(c[:6])]


@lru_cache(maxsize=2)
def _corpus(direction: str) -> tuple[tuple[str, str, str], ...]:
    """One entry per HS 6-digit code of the importing schedule: (hs6, label to show, all words for that code)."""
    words: dict[str, list[str]] = {}
    for key in ("exports", "imports"):
        for r in tables()[key].itertuples():
            words.setdefault(r.hs6, []).append(r.product)
    for key in ("oman", "india"):
        for h, d in zip(tables()[key]["hs8"], tables()[key]["description"]):
            words.setdefault(h[:6], []).append(d)
    known = set(schedule(direction)["hs8"].str[:6])
    top = {r.hs6: r.product for r in top100(direction).itertuples()}
    out = []
    for hs6, texts in words.items():
        if hs6 not in known:
            continue
        label = top.get(hs6) or next((t for t in texts if utils.default_process(t) not in ("other", "others")), texts[0])
        out.append((hs6, label.strip(" -:"), utils.default_process(" ".join(texts))))
    return tuple(out)


def translate_query(query: str) -> str:
    """Common Hindi and Arabic product words to English, from data/synonyms.csv."""
    q = str(query or "")
    s = tables()["syn"]
    for lang in ("hi", "ar"):
        for en, word in sorted(zip(s["en"], s[lang]), key=lambda p: -len(p[1])):
            if word and word in q:
                q = q.replace(word, f" {en} ")
    return q


def _alias(direction: str, query: str) -> list[tuple[str, str]]:
    """Everyday trade words whose tariff wording differs (data/aliases.csv). Whole-query match only."""
    q = " ".join(query.split())
    forms = {q, q[:-1] if q.endswith("s") else q, q[:-2] if q.endswith("es") else q}
    labels = {h: label for h, label, _ in _corpus(direction)}
    out: list[tuple[str, str]] = []
    for r in tables()["alias"].itertuples():
        if r.word in forms:
            out += [(h, r.label or labels[h]) for h in r.hs6.split() if h in labels]
    return out


def search_text(direction: str, query: str, limit: int = 12) -> list[tuple[str, str]]:
    """Words to HS 6-digit candidates from both schedules and both top 100 lists. Returns [(hs6, label)].

    A code must contain the typed words (start of word), so a look-alike spelling cannot slip in.
    Codes holding every word come first; only if none do are partial matches shown.
    """
    q = utils.default_process(translate_query(str(query or "")[:120]))
    chosen = _alias(direction, q)
    stems = [w[:6] for w in q.split() if len(w) > 2 and w.isascii()]
    if not stems:
        return chosen
    patterns = [re.compile(r"\b" + re.escape(w) + (r"(?:s|es)?\b" if len(w) <= 4 else "")) for w in stems]
    top = {r.hs6 for r in top100(direction).itertuples()}
    scored = []
    for hs6, label, blob in _corpus(direction):
        hit = sum(bool(p.search(blob)) for p in patterns)
        if hit:
            in_label = sum(bool(p.search(utils.default_process(label))) for p in patterns)
            scored.append((hit, in_label, hs6 in top, fuzz.token_set_ratio(q, utils.default_process(label)), hs6, label))
    if not scored:
        return chosen[:limit]
    best = max(x[0] for x in scored)
    scored = [x for x in scored if x[0] == best]
    scored.sort(key=lambda x: (-x[1], not x[2], -x[3], x[4]))
    seen = {h for h, _ in chosen}
    return (chosen + [(x[4], x[5]) for x in scored if x[4] not in seen])[:limit]


def number(text: str) -> float | None:
    """A plain percentage such as '5' or '7.5%'. Compound or specific duties return None."""
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*%?\s*", str(text or ""))
    return float(m.group(1)) if m else None


def classify(direction: str, modality: str) -> tuple[str, int | None]:
    """(category, years). Categories: free, phased, reduce, quota, none, prohibited, check."""
    m = modality.strip()
    if direction == IN_OM:
        if m == "A":
            return "free", None
        if m in ("B", "C"):
            return "phased", 5 if m == "B" else 10
        if m.lower() == "prohibited":
            return "prohibited", None
        return "none", None
    up = m.upper()
    years = re.search(r"(\d+)\s*years", m, re.I)
    y = int(years.group(1)) if years else None
    if up == "TEI":
        return "free", None
    if up == "EXC":
        return "none", None
    if "TRQ" in up or "QUOTA" in up:
        return "quota", y
    if up.startswith("TEP"):
        return "phased", y
    if up.startswith("TR"):
        return "reduce", y
    return "check", y


@lru_cache(maxsize=1)
def _notif() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in tables()["notif"].to_dict("records"):
        out.setdefault(r["hs8"], []).append(r)
    return out


def related_items(hs8: str) -> list[str]:
    """Notification tariff items under the same heading that Annex 2A does not have (newer 8-digit splits)."""
    code = str(hs8)
    prefix = code[:6] if code.endswith("00") else code[:7] if code.endswith("0") else code[:6]
    annex = set(tables()["india"]["hs8"])
    return sorted(h for h in _notif() if h.startswith(prefix) and h not in annex)


def notification(hs8: str) -> dict | None:
    """The Notification 20/2026-Customs entry for an Indian tariff item, or None when the code is not listed.

    A Table III (quota) entry prevails over the other tables. 'split' holds the rates when they differ by description.
    """
    code, moved = str(hs8), []
    rows = _notif().get(code)
    excluded = dict(zip(tables()["india"]["hs8"], tables()["india"]["modality"])).get(code) == "EXC"
    if not rows and code.endswith("0") and not excluded:
        # The tariff item has since been split (e.g. 31021000 into 31021010 and 31021090). Use the new items only if they all agree.
        moved = related_items(code)
        found = [r for h in moved for r in _notif()[h]]
        if found and len({(r["table"], r["bcd"], r["aidc"], r["quota_qty"]) for r in found}) == 1:
            rows = found[:1]
    if not rows:
        return None
    rows = [r for r in rows if r["table"] == "III"] or rows
    first = rows[0]
    bcd = sorted({float(r["bcd"]) for r in rows})
    return {"moved": moved, "table": first["table"], "bcd": bcd[0] if len(bcd) == 1 else None, "aidc": float(first["aidc"]),
            "quota_qty": first["quota_qty"], "description": first["description"],
            "split": [(r["description"], float(r["bcd"])) for r in rows] if len(bcd) > 1 else []}


def line_result(direction: str, row) -> dict:
    cat, years = classify(direction, row["modality"])
    mfn = number(row["mfn"])
    cepa = 0.0 if cat == "free" else mfn if cat == "none" else None
    notif = notification(row["hs8"]) if direction == OM_IN else None
    if notif and notif["table"] == "III":
        # A tariff rate quota applies, even where Annex 2A marks the line for immediate elimination (dates).
        cat = "quota"
        cepa = None
    elif notif and cat in ("phased", "reduce", "check", "quota"):
        cepa = notif["bcd"]
    if notif and notif["split"]:
        cepa = None
    return {"notif": notif,"sno": row["sno"], "hs8": row["hs8"], "description": re.sub(r"^[-\s]+", "", row["description"]).strip() or row["description"], "mfn_text": row["mfn"], "mfn": mfn,
            "modality": row["modality"], "category": cat, "years": years, "cepa": cepa}


def assess(direction: str, code: str, exact: bool = True) -> dict:
    """Everything the screens need for one HS code."""
    c = digits(code)
    rows = [line_result(direction, r) for _, r in lines_for(direction, c, exact).iterrows()]
    top = top100(direction)
    t = top[top["hs6"] == c[:6]]
    if len(c) >= 8 and "hs8_india" in top.columns and (top["hs8_india"] == c[:8]).any():
        t = top[top["hs8_india"] == c[:8]]
    cats = sorted({r["category"] for r in rows})
    note = None
    if len(t):
        first = t.iloc[0]
        note = {"rank": first["rank"], "product": first["product"], "fy2526": first["fy2526_usd_mn"], "fy2425": first["fy2425_usd_mn"],
                "notification": first.get("notif20_2026", ""), "correction": first.get("correction", "")}
    return {"direction": direction, "code": c, "hs6": c[:6], "lines": rows, "found": bool(rows),
            "headline": "notfound" if not rows else cats[0] if len(cats) == 1 else "mixed", "top": note,
            "rule": origin_rule(c), "documents": documents(direction, c, rows)}


def origin_rule(code: str) -> dict:
    c = digits(code)
    p = tables()["psr"]
    table = dict(zip(p["code"], zip(p["rule"], p["note"])))
    for n in (6, 4, 2):
        if len(c) >= n and c[:n] in table:
            rule, note = table[c[:n]]
            return {"rule": rule, "note": note, "level": {6: "Subheading", 4: "Heading", 2: "Chapter"}[n], "matched": c[:n]}
    return {"rule": "", "note": "No rule found for this chapter in Annex 3B.", "level": "", "matched": ""}


def documents(direction: str, code: str, lines: list[dict] | None = None) -> list[dict]:
    c = digits(code)
    has_trq = any(r["category"] == "quota" for r in (lines or []))
    out = []
    for r in tables()["docs"].to_dict("records"):
        if r["direction"] != direction and not (r["direction"] == "BOTH" and direction in (IN_OM, OM_IN)):
            continue
        if r["when"] == "trq" and not has_trq:
            continue
        prefixes = r["match"].split()
        if prefixes and not any(c.startswith(p) for p in prefixes):
            continue
        out.append(r)
    order = {"export": 0, "origin": 1, "import": 2}
    return sorted(out, key=lambda r: (order.get(r["stage"], 3), r["id"]))


# ------------------------------------------------------------------ origin check
def _d(x) -> Decimal:
    return Decimal(str(x or 0))


def value_addition(price: float, non_originating: float) -> float:
    """Build-down method: (FOB or ex-works price - value of non-originating materials) / price.

    Raises ValueError when the figures cannot be right.
    """
    p, n = _d(price), _d(non_originating)
    if p <= 0:
        raise ValueError("price")
    if n < 0 or n > p:
        raise ValueError("non_originating")
    return float((p - n) / p * 100)


def value_addition_build_up(price: float, originating: float, labour: float, overhead: float) -> float:
    """Build-up method: (originating materials + direct labour + direct overhead) / price.

    Raises ValueError when the figures cannot be right.
    """
    p, parts = _d(price), [_d(originating), _d(labour), _d(overhead)]
    if p <= 0:
        raise ValueError("price")
    if any(x < 0 for x in parts) or sum(parts) > p:
        raise ValueError("build_up")
    return float(sum(parts) / p * 100)


def is_textile(code: str) -> bool:
    c = digits(code)
    return len(c) >= 2 and 50 <= int(c[:2]) <= 63


def check_origin(code: str, *, wholly_obtained: bool | None = None, shift_done: bool | None = None, va_percent: float | None = None,
                 method: str = "down", not_shifted_share: float | None = None, not_shifted_weight: float | None = None, direct: bool | None = None,
                 minimal_only: bool | None = None, traded_only: bool | None = None) -> dict:
    """Returns {'result': 'pass' | 'fail' | 'incomplete' | 'manual', 'reasons': [...]} against Annex 3B and Chapter 3."""
    rule = origin_rule(code)["rule"]
    fails, gaps, oks = [], [], []
    if traded_only:
        return {"result": "fail", "rule": rule,
                "reasons": ["Goods bought from outside India and Oman and shipped on as they are do not originate (Article 3.3)."]}
    if direct is None:
        gaps.append("Direct consignment is not answered.")
    elif not direct:
        fails.append("Goods are not consigned directly and do not meet the transit conditions (Article 3.12).")
    # Article 3.3(a): wholly obtained goods originate whatever the product rule, so no other test arises for them.
    if wholly_obtained:
        if direct is None:
            return {"result": "incomplete", "rule": rule, "reasons": gaps}
        ok = ["Wholly obtained or produced in the exporting country (Article 3.3(a) and 3.4)."]
        return {"result": "fail" if fails else "pass", "rule": rule, "reasons": fails or ok}
    if minimal_only is None:
        gaps.append("The minimal-operations question is not answered.")
    elif minimal_only:
        fails.append("Only minimal operations were carried out, which never confer origin (Article 3.6).")

    if not rule or "See Annex" in rule or "Melt and pour" in rule or " to " in rule or " or " in rule:
        result = "fail" if fails else "manual"
        return {"result": result, "rule": rule, "reasons": fails + [f"This rule ({rule or 'none'}) must be checked against the Annex 3B text by a person."]}

    if rule == "WO":
        if wholly_obtained is None:
            gaps.append("Say whether the goods are wholly obtained.")
        elif not_shifted_share is not None and not_shifted_share <= 10:
            oks.append("Non-originating content is within the 10% de minimis allowed for wholly obtained goods.")
        else:
            fails.append("The rule requires wholly obtained goods (10% de minimis only).")
    else:
        shift = re.search(r"\b(CC|CTH|CTSH)\b", rule)
        need = re.search(r"VA\s*([\d.]+)%", rule)
        if shift:
            if shift_done is None:
                gaps.append(f"Say whether all non-originating materials changed classification ({shift.group(1)}).")
            elif shift_done:
                oks.append(f"Tariff change {shift.group(1)} is met.")
            elif not_shifted_share is not None and not_shifted_share <= 10:
                oks.append(f"Tariff change {shift.group(1)} is covered by the 10% de minimis.")
            elif is_textile(code) and not_shifted_weight is not None and not_shifted_weight < 10:
                oks.append(f"Tariff change {shift.group(1)} is covered by the textile de minimis: under 10% by weight (Article 3.5).")
            else:
                fails.append(f"Tariff change {shift.group(1)} is not met.")
        if need:
            required = float(need.group(1))
            if method == "up":
                required = required - 5  # Annex 3B: build-up threshold is five points lower
            if required <= 0:
                reasons = fails + ["The build-up threshold would be zero or less for this rule. Use build-down, or confirm with the issuing authority."]
                return {"result": "fail" if fails else "manual", "rule": rule, "reasons": reasons}
            if va_percent is None:
                gaps.append(f"Enter the values so that value addition can be compared with {required:g}%.")
            elif va_percent + 1e-9 >= required:
                oks.append(f"Value addition {va_percent:.2f}% meets the minimum of {required:g}%.")
            else:
                fails.append(f"Value addition {va_percent:.2f}% is below the minimum of {required:g}%.")
    result = "fail" if fails else "incomplete" if gaps else "pass"
    return {"result": result, "rule": rule, "reasons": fails + gaps + oks}


# ------------------------------------------------------------------ money
def money(x) -> Decimal:
    return _d(x).quantize(Decimal("0.01"), ROUND_HALF_UP)


def duty_saving(value: float, mfn_pct: float, cepa_pct: float) -> Decimal:
    return money(_d(value) * (_d(mfn_pct) - _d(cepa_pct)) / 100)


def landed_india(cif: float, bcd: float, aidc: float, sws_on_bcd: float, igst: float) -> dict:
    """Import into India. SWS is computed on basic customs duty; IGST on CIF plus all customs duties."""
    c = _d(cif)
    duty = money(c * _d(bcd) / 100)
    cess = money(c * _d(aidc) / 100)
    sws = money(duty * _d(sws_on_bcd) / 100)
    tax = money((c + duty + cess + sws) * _d(igst) / 100)
    return {"Assessable value (CIF)": money(c), "Basic customs duty": duty, "AIDC": cess, "Social welfare surcharge": sws,
            "IGST": tax, "Landed cost": money(c + duty + cess + sws + tax)}


def landed_oman(cif: float, duty_pct: float, vat_pct: float) -> dict:
    """Import into Oman. VAT is computed on CIF plus customs duty. Excise, if any, is not included."""
    c = _d(cif)
    duty = money(c * _d(duty_pct) / 100)
    vat = money((c + duty) * _d(vat_pct) / 100)
    return {"Customs value (CIF)": money(c), "Customs duty": duty, "VAT": vat, "Landed cost": money(c + duty + vat)}


def invoice_totals(items: list[dict], tax_rate: float, places: int = 2) -> dict:
    """Invoice arithmetic. Each item: qty, price, discount (amount). Rounded per line; OMR uses 3 decimals."""
    q = Decimal(1).scaleb(-places)
    cut = lambda x: _d(x).quantize(q, ROUND_HALF_UP)  # noqa: E731
    lines = []
    for it in items:
        value = cut(_d(it.get("qty") or 0) * _d(it.get("price") or 0))
        discount = cut(it.get("discount") or 0)
        if value < 0 or discount < 0 or discount > value:
            raise ValueError("discount")
        lines.append({"value": value, "discount": discount, "taxable": value - discount})
    total = sum((x["value"] for x in lines), cut(0))
    discount = sum((x["discount"] for x in lines), cut(0))
    taxable = total - discount
    tax = cut(taxable * _d(tax_rate) / 100)
    return {"lines": lines, "value": total, "discount": discount, "taxable": taxable, "tax": tax, "total": taxable + tax}


def ownership_check(commitment: str, planned: float) -> str:
    """Planned foreign ownership against the mode 3 wording: 'pass', 'fail', 'nocommit' or 'manual'."""
    c = str(commitment).strip()
    if c.startswith("Unbound"):
        return "nocommit"
    if c.startswith("Not allowed"):
        return "fail" if planned > 0 else "pass"
    figures = [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)%", c)]
    if figures and planned > max(figures):
        return "fail"
    if re.fullmatch(r"Up to \d+%", c) or c.startswith("No limit"):
        return "pass"
    return "manual"


def mode_text(value: str) -> str:
    """'None' in a services schedule means no limitation; say so instead of showing the bare word."""
    v = str(value).strip()
    return "None (no limit in the schedule)" if v == "None" else v or "See the annex"


def services(direction: str) -> pd.DataFrame:
    """Commitments of the country where the service is supplied."""
    return tables()["svc_oman" if direction == IN_OM else "svc_india"]
