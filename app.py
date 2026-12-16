"""CEPA Finder: India-Oman CEPA for goods (HS code) and services, in English, Hindi and Arabic.

Run:  streamlit run app.py
Rates, rules and documents come from the fixed tables in data/ through engine.py. AI only searches and explains.
"""
from __future__ import annotations

import html
import io
import re
from decimal import Decimal

import pandas as pd
import streamlit as st

import ai
import engine as E
import theme
from i18n import IDX, LANGS, T, t
from style import CSS, LOGO, RTL_CSS

st.set_page_config(page_title="CEPA Finder · India-Oman", layout="wide", initial_sidebar_state="collapsed")
st.markdown(CSS, unsafe_allow_html=True)
st.markdown(theme.CSS_V2, unsafe_allow_html=True)
st.markdown("""<style>.tbl{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:.9rem;margin:4px 0 12px 0}
.tbl th{background:#0B1F3A;color:#fff;text-align:start;padding:8px 10px;font-size:.78rem}.tbl td{padding:8px 10px;border-top:1px solid var(--line);vertical-align:top}
.tbl tr:nth-child(even) td{background:#F8FAFC}.tag{display:inline-block;border-radius:999px;padding:2px 9px;font-size:.72rem;font-weight:700;white-space:nowrap}
[data-testid="stHeaderActionElements"]{display:none}.stTabs [data-testid="stTab"]{padding:9px 11px !important}
.tag.o{background:#DCFCE7;color:#166534}.tag.c{background:#FEF3C7;color:#92400E}.wrap{overflow-x:auto}</style>""", unsafe_allow_html=True)

COLOR = {"free": "#15803D", "phased": "#0E7C86", "reduce": "#0E7C86", "quota": "#B45309", "none": "#475569", "prohibited": "#B91C1C",
         "check": "#B45309", "mixed": "#B45309", "notfound": "#B91C1C"}
S = st.session_state
esc = lambda x: html.escape(str(x))  # noqa: E731


def md(x: str) -> None:
    st.markdown(x, unsafe_allow_html=True)


def note(text: str, kind: str = "") -> None:
    md(f'<div class="note {kind}">{esc(text)}</div>')


def link(url: str, label: str) -> str:
    return f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(label)}</a>' if str(url).startswith("http") else ""


def table(headers: list[str], rows: list[list[str]]) -> None:
    """Cells are HTML: escape data before passing it in."""
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    md(f'<div class="wrap"><table class="tbl"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def kpi(label: str, value: str, sub: str = "", cls: str = "") -> str:
    return f'<div class="kpi {cls}"><div class="l">{esc(label)}</div><div class="v">{esc(value)}</div><div class="s">{esc(sub)}</div></div>'


def badge(cat: str) -> str:
    return f'<span class="badge" style="background:{COLOR[cat]}">{esc(t(L, cat))}</span>'


def treatment(line: dict) -> str:
    """One sentence on what the annex says for a tariff line."""
    c, m, y = line["category"], line["modality"], line["years"]
    if c == "free":
        return "Tariff eliminated from 1 June 2026 (immediate)."
    if c == "phased":
        return f"Phased to zero over {y} years ({'category ' + m if m in ('B', 'C') else m})."
    if c in ("reduce", "quota"):
        return f"{m}."
    if c == "prohibited":
        return "Prohibited goods in Oman's schedule."
    if c == "none":
        return "Excluded from CEPA concessions; the applied (MFN) rate applies." if m == "EXC" else f"No tariff elimination. Annex 2B shows: {m}."
    return f"Annex shows: {m}."


def cepa_text(line: dict) -> str:
    if line["category"] == "free":
        return "0%"
    if line["category"] == "none":
        return rate(line["mfn_text"])
    if line["category"] == "prohibited":
        return "-"
    return t(L, "not_stated")


def rate(text: str) -> str:
    return f"{float(text):g}%" if E.number(text) is not None and "%" not in str(text) else str(text)


@st.cache_data(show_spinner=False)
def assess(direction: str, code: str) -> dict:
    return E.assess(direction, code)


def choice(where, label: str, options: list, fmt, key: str, on_change=None, **kw):
    """Radio or select box with translated options. The value lives in S[key] and survives a language change."""
    wkey = f"{key}__{S.lang}"
    S.setdefault(key, options[0])
    if S[key] not in options:
        S[key] = options[0]
    S[wkey] = S[key]

    def keep() -> None:
        S[key] = S[wkey]
        if on_change:
            on_change()

    where(label, options, format_func=fmt, key=wkey, on_change=keep, **kw)
    return S[key]


def code_of(direction: str, row) -> str:
    return row["hs8_india"] if direction == E.IN_OM else row["hs6"]


# ------------------------------------------------------------------ state
S.setdefault("lang", "en")
S.setdefault("direction", E.IN_OM)
S.setdefault("kind", "goods")
S.setdefault("code", code_of(S.direction, E.top100(S.direction).iloc[0]))
S.setdefault("matches", [])
S.setdefault("message", "")


def reset_item() -> None:
    S.code = code_of(S.direction, E.top100(S.direction).iloc[0])
    S.matches, S.message = [], ""
    for k in ("q", "svc_group", "svc_sector", "svc_q", f"top_{S.direction}"):
        S.pop(k, None)


def pick_top() -> None:
    i = S.get(f"top_{S.direction}")
    if i is not None:
        S.code = code_of(S.direction, E.top100(S.direction).iloc[i])
        S.matches, S.message, S.q = [], "", ""


def run_search() -> None:
    q = S.get("q", "").strip()
    S.matches, S.message = [], ""
    if not q:
        return
    S[f"top_{S.direction}"] = None
    if E.is_code(q):
        S.code = E.digits(q)[:8]
        return
    found = E.search_text(S.direction, q)
    if not found:
        words = ai.search_words(q, ai.get_key())
        if words:
            found = E.search_text(S.direction, words)
            if found:
                S.message = f"{t(S.lang, 'ai_used')}: {words}"
    S.matches = found
    S.code = found[0][0] if found else ""
    S.pop("match", None)


def pick_match() -> None:
    S.code = S.match


# ------------------------------------------------------------------ header
b1, b2 = st.columns([5, 1])
with b2:
    st.selectbox("Language · भाषा · اللغة", list(LANGS), format_func=LANGS.get, key="lang", label_visibility="collapsed")
L = S.lang
with b1:
    md(f'<div class="brandbar">{LOGO}<div><div class="name">{esc(t(L, "app"))} <span style="color:var(--teal)">·</span> {theme.country_title(L, False)}</div>'
       f'<div class="sub">{esc(t(L, "sub"))}</div></div></div>')
if L == "ar":
    md(RTL_CSS)

md(f"""<div class="hero"><div class="grid-tex"></div>{theme.WAVES}{theme.ROUTE}
<div class="flagplate">{theme.flag_india(22)}{theme.flag_oman(22)}<div class="lbl">{theme.COUNTRY[L][0].title()} · {theme.COUNTRY[L][1].title()}<small>{esc(t(L, 'inforce'))}</small></div></div>
<h1 class="app">{esc(t(L, 'app'))}</h1>{theme.country_title(L)}
<div class="tag">{theme.TAGLINE[L]}</div><p>{esc(t(L, 'tagline'))}</p>
<div class="chips"><span class="chip">{theme.ICONS['shield']}{esc(t(L, 'inforce'))}</span><span class="chip">{theme.ICONS['doc']}Annex 2A · 2B · 3B · 8A · 8B</span>
<span class="chip">{theme.ICONS['globe']}English · हिन्दी · العربية</span></div></div>""")

# ------------------------------------------------------------------ command bar
with st.container(key="cmdbar"):
    c1, c2 = st.columns(2)
    choice(c1.radio, t(L, "direction"), [E.IN_OM, E.OM_IN], lambda d: t(L, d), "direction", reset_item, horizontal=True)
    choice(c2.radio, t(L, "kind"), ["goods", "services"], lambda k: t(L, k), "kind", horizontal=True)
    D, KIND = S.direction, S.kind
    TOP = E.top100(D)

    if KIND == "goods":
        codes = [code_of(D, r) for _, r in TOP.iterrows()]
        key = f"top_{D}"
        if key not in S:
            S[key] = codes.index(S.code) if S.code in codes else None
        g1, g2 = st.columns(2)
        g1.selectbox(t(L, "top100"), range(len(TOP)), key=key, on_change=pick_top, placeholder=t(L, "pick"),
                     format_func=lambda i: f"{TOP.iloc[i]['rank']}. {TOP.iloc[i]['product'][:60]} · {codes[i]}")
        g2.text_input(t(L, "search"), key="q", on_change=run_search, max_chars=80)
        if S.message:
            st.caption(S.message)
        if S.matches:
            labels = dict(S.matches)
            st.selectbox(t(L, "matches"), list(labels), key="match", on_change=pick_match, format_func=lambda c: f"{c} · {labels[c][:90]}")
        elif S.get("q") and not E.is_code(S.q) and not S.code:
            note(t(L, "nomatch"), "bad")
        A = assess(D, S.code) if S.code else None
        LINE, PICKED = None, None
        if A and A["found"]:
            if len(A["lines"]) > 1:
                by_no = {l["sno"]: l for l in A["lines"]}
                pick = choice(st.selectbox, f"{t(L, 'line')} ({len(by_no)})", [""] + list(by_no),
                              lambda n: t(L, "all_lines") if not n else f"{by_no[n]['hs8']} · {by_no[n]['description'][:90]} · {by_no[n]['modality'][:40]}",
                              f"line_{D}_{S.code}")
                LINE = PICKED = by_no.get(pick)
                if LINE is None and len({(l["category"], l["mfn_text"], l["modality"]) for l in A["lines"]}) == 1:
                    LINE = A["lines"][0]
            else:
                LINE = A["lines"][0]
    else:
        SV = E.services(D).reset_index(drop=True)
        q = st.text_input(t(L, "cpc_search"), key="svc_q", max_chars=60).strip().lower()
        pool = SV
        if q:
            blob = (SV["sector"] + " " + SV["cpc"] + " " + SV["group"]).str.lower()
            hit = SV[blob.str.contains(q, regex=False)]
            if len(hit):
                pool = hit
            else:
                note(t(L, "nomatch"), "bad")
        s1, s2 = st.columns(2)
        groups = list(dict.fromkeys(pool["group"]))
        if S.get("svc_group") not in groups:
            S.pop("svc_group", None)
        group = s1.selectbox(t(L, "service_group"), groups, key="svc_group")
        ids = list(pool.index[pool["group"] == group])
        if S.get("svc_sector") not in ids:
            S.pop("svc_sector", None)
        sid = s2.selectbox(t(L, "service"), ids, key="svc_sector", format_func=lambda i: f"{SV.loc[i, 'sector'][:80]} · {SV.loc[i, 'cpc']}")
        SVC = SV.loc[sid]

HOST = "Oman" if D == E.IN_OM else "India"
ANNEX_S = "Annex 8B" if D == E.IN_OM else "Annex 8A"

if KIND == "goods" and A and A["found"]:
    title = A["top"]["product"] if A["top"] else A["lines"][0]["description"]
    md(f'<div class="selbar">{theme.flags_pair("India" if D == E.IN_OM else "Oman")}<div class="sep"></div><div><div class="k">{esc(t(L, "selection"))} · {esc(t(L, "goods"))}</div>'
       f'<div class="big">{esc(title)}</div></div><div class="sep"></div><div><div class="k">{esc(t(L, "hs"))}</div><div class="big">{esc(A["code"])}</div></div>'
       f'<div class="sep"></div>{badge(LINE["category"] if LINE else A["headline"])}</div>')
elif KIND == "services":
    md(f'<div class="selbar" style="border-left-color:#C9A227">{theme.flags_pair("India" if D == E.IN_OM else "Oman")}<div class="sep"></div><div><div class="k">{esc(t(L, "selection"))} · {esc(t(L, "services"))}</div>'
       f'<div class="big">{esc(SVC["sector"])}</div></div><div class="sep"></div><div><div class="k">CPC</div><div class="big">{esc(SVC["cpc"])}</div></div></div>')

md(f"<style>{theme.tab_icon_css()}</style>")
TAB_NAMES = T["tabs"][IDX[L]]
tabs = st.tabs(list(TAB_NAMES), key=f"main_tabs_{L}")


def no_item() -> None:
    if A and not A["found"]:
        note(f"{t(L, 'notfound')}: {A['code']}. {t(L, 'nomatch')}", "bad")
    else:
        note(t(L, "none_sel"), "info")


def doc_rows(docs: list[dict]) -> list[list[str]]:
    out = []
    for d in docs:
        tag = f'<span class="tag {"o" if d["status"] == "official" else "c"}">{esc(t(L, d["status"]))}</span>'
        src = link(d["source_url"], t(L, "source"))
        out.append([esc(t(L, d["stage"])), f'<b>{esc(d[f"doc_{L}"])}</b>' + (f'<div class="src" style="margin:2px 0 0 0">{esc(d["note_en"])}</div>' if d["note_en"] else ""),
                    esc(d["issued_by"]), f"{tag}<div>{src}</div>"])
    return out


def show_docs(docs: list[dict]) -> None:
    md(f"#### {t(L, 'docs')} ({len(docs)})")
    table([t(L, "stage"), t(L, "document"), t(L, "issuer"), t(L, "status")], doc_rows(docs))


def ai_box(record: str, key_suffix: str) -> None:
    with st.expander(t(L, "explain")):
        key = ai.get_key()
        if not key:
            note(t(L, "ai_off"), "info")
            return
        question = st.text_input(t(L, "ask"), key=f"ask_{key_suffix}", max_chars=300)
        if st.button(t(L, "explain"), key=f"btn_{key_suffix}"):
            answer, status = ai.explain(record, question, L, key)
            if status == "ok":
                st.caption(t(L, "ai_label"))
                st.write(answer)
            else:
                note(t(L, {"blocked": "ai_blocked", "scope": "ai_scope"}.get(status, "ai_down")), "bad" if status == "blocked" else "info")


def goods_record() -> str:
    rows = "\n".join(f"Line {l['hs8']}: {l['description']}. Basic rate {rate(l['mfn_text'])}. {treatment(l)}" for l in ([PICKED] if PICKED else A["lines"][:30]))
    docs = "; ".join(f"{d['doc_en']} ({d['status']})" for d in A["documents"])
    return f"Direction: {t('en', D)}. HS code {A['code']}.\n{rows}\nOrigin rule: {A['rule']['rule']}.\nDocuments: {docs}\nData checked {E.AS_OF}."


def svc_record() -> str:
    return (f"Service: {SVC['sector']} (CPC {SVC['cpc']}). Supplied into {HOST}. Mode 1: {E.mode_text(SVC['mode1'])}. Mode 2: {E.mode_text(SVC['mode2'])}. "
            f"Mode 3: {SVC['mode3_foreign_equity']}. Mode 4: {SVC['mode4']}. {SVC['note']} Source: CEPA {ANNEX_S}. Data checked {E.AS_OF}.")


def source_line(text: str, url: str) -> None:
    md(f'<div class="src">{esc(t(L, "source"))}: {link(url, text)} · {esc(t(L, "as_of"))} {E.AS_OF}</div>')


@st.cache_data(show_spinner=False)
def top_table(direction: str) -> pd.DataFrame:
    rows = []
    for _, r in E.top100(direction).iterrows():
        a = E.assess(direction, code_of(direction, r))
        rows.append({"Rank": int(r["rank"]), "HS code": a["code"], "Product": r["product"], "FY2025-26 USD mn": float(r["fy2526_usd_mn"]),
                     "CEPA": a["headline"], "Origin rule": a["rule"]["rule"], "Documents": len(a["documents"])})
    return pd.DataFrame(rows)


# 1 Overview ---------------------------------------------------------
with tabs[0]:
    if KIND == "goods":
        tt = top_table(D)
        k = st.columns(4)
        if D == E.IN_OM:
            k[0].markdown(kpi("Oman lines at zero duty", "98.08%", "Official figure; 97.96% immediate"), unsafe_allow_html=True)
        else:
            k[0].markdown(kpi("India lines liberalised", "77.79%", "of 12,556 lines; 94.81% of imports by value"), unsafe_allow_html=True)
        k[1].markdown(kpi("Top 100 trade", f"USD {tt['FY2025-26 USD mn'].sum():,.1f} mn", "FY 2025-26, sum of the list", "navy"), unsafe_allow_html=True)
        k[2].markdown(kpi(t(L, "free"), str(int((tt["CEPA"] == "free").sum())), "of 100 items", "gold"), unsafe_allow_html=True)
        k[3].markdown(kpi("Other treatment", str(int((tt["CEPA"] != "free").sum())), "of 100 items: phased, quota, excluded or mixed", "navy"), unsafe_allow_html=True)
        st.write("")
        st.bar_chart(tt.head(10).set_index("Product")["FY2025-26 USD mn"], horizontal=True, color="#0E7C86", sort="-FY2025-26 USD mn")
        show = tt.assign(CEPA=tt["CEPA"].map(lambda c: t(L, c)))
        st.dataframe(show, hide_index=True, width="stretch")
        st.download_button(f"{t(L, 'download')} CSV", show.to_csv(index=False).encode("utf-8-sig"), f"top100_{D}.csv", "text/csv")
        if D == E.OM_IN:
            note("The Oman-to-India Top 100 list is carried over from the current app and has not been re-checked against TradeStat. Rates and treatment are read from Annex 2A.")
    else:
        SV = E.services(D)
        k = st.columns(3)
        k[0].markdown(kpi("Entries in this tool", str(len(SV)), f"{HOST}'s commitments, {ANNEX_S}"), unsafe_allow_html=True)
        k[1].markdown(kpi("Sector groups", str(SV["group"].nunique()), "", "navy"), unsafe_allow_html=True)
        k[2].markdown(kpi("Oman sub-sectors committed", "127", "Official figure", "gold"), unsafe_allow_html=True)
        st.write("")
        st.dataframe(SV[["group", "sector", "cpc", "mode3_foreign_equity"]].rename(columns={"group": "Group", "sector": "Sector", "cpc": "CPC", "mode3_foreign_equity": "Mode 3 (commercial presence)"}), hide_index=True, width="stretch")

# 2 Product or service -----------------------------------------------
with tabs[1]:
    if KIND == "services":
        k = st.columns(3)
        k[0].markdown(kpi("Mode 3: foreign ownership", E.mode_text(SVC["mode3_foreign_equity"]), f"Commercial presence in {HOST}", "gold"), unsafe_allow_html=True)
        k[1].markdown(kpi("Mode 4: movement of staff", SVC["mode4"], "Read with the horizontal section", "navy"), unsafe_allow_html=True)
        k[2].markdown(kpi("Modes 1 and 2", E.mode_text(SVC["mode1"]) if SVC["mode1"] == SVC["mode2"] else f"1: {E.mode_text(SVC['mode1'])} · 2: {E.mode_text(SVC['mode2'])}",
                          "Cross-border / consumption abroad"), unsafe_allow_html=True)
        if SVC["note"]:
            note(SVC["note"])
        note("This is the CEPA commitment. Domestic law may be more open or add conditions; check it before acting.", "info")
        show_docs(E.documents(f"SVC-{D}", ""))
        source_line(f"CEPA {ANNEX_S}", E.URL["8B" if D == E.IN_OM else "8A"])
        ai_box(svc_record(), f"s{sid}{D}{L}")
    elif not (A and A["found"]):
        no_item()
    else:
        shown = [PICKED] if PICKED else A["lines"]
        md(f'<div class="card"><h3>{badge(LINE["category"] if LINE else A["headline"])} {esc(t(L, "hs"))} {esc(A["code"])}</h3>'
           f'<div class="hs">{esc(treatment(LINE)) if LINE else esc(t(L, "mixed"))}</div></div>')
        table([t(L, "hs"), t(L, "desc"), t(L, "mfn"), t(L, "cepa_now"), t(L, "treat")],
              [[f"<b>{esc(l['hs8'])}</b>", esc(l["description"]), esc(rate(l["mfn_text"])), f"<b>{esc(cepa_text(l))}</b>", esc(treatment(l))] for l in shown])
        if D == E.IN_OM and len(A["code"]) >= 6:
            note(t(L, "hs_match"), "info")
        if D == E.OM_IN and len(A["code"]) == 8 and not any(l["hs8"] == A["code"] for l in A["lines"]):
            note(t(L, "exact_missing"), "bad")
        if any(l["category"] in ("phased", "reduce") for l in shown):
            note(t(L, "year_warn"))
        note(t(L, "lower_mfn"), "info")
        top = A["top"]
        if D == E.OM_IN and top:
            if top["correction"]:
                note(top["correction"])
            if top["notification"]:
                note(f"Notification 20/2026-Customs entry for this Top 100 item (carried from the current app; confirm on CBIC): {top['notification']}")
        rule = A["rule"]
        md(f'<div class="summary"><div class="t">{esc(t(L, "origin_rule"))}</div><b>{esc(rule["rule"] or "-")}</b> · {esc(rule["level"])} {esc(rule["matched"])}'
           + (f'<div class="src">{esc(rule["note"])}</div>' if rule["note"] else "") + "</div>")
        show_docs(A["documents"])
        source_line(E.SRC_2B if D == E.IN_OM else E.SRC_2A, E.URL["2B" if D == E.IN_OM else "2A"])
        if L != "en":
            st.caption(t(L, "annex_english"))
        ai_box(goods_record(), f"g{A['code']}{D}{L}")

# 3 Compare ----------------------------------------------------------
with tabs[2]:
    if KIND == "goods":
        base = [code_of(D, r) for _, r in TOP.iterrows()]
        names = {code_of(D, r): r["product"] for _, r in TOP.iterrows()}
        if S.code and S.code not in names and A and A["found"]:
            names[S.code] = A["lines"][0]["description"]
            base = [S.code] + base
        chosen = st.multiselect("Compare up to 5 items", base, default=[S.code] if S.code in names else base[:2], max_selections=5,
                                format_func=lambda c: f"{c} · {names[c][:60]}", key=f"cmp_{D}_{S.code}")
        value = st.number_input(t(L, "value"), min_value=0.0, value=10000.0, step=1000.0, key="cmp_value")
        rows = []
        for c in chosen:
            a = assess(D, c)
            mfns = {l["mfn"] for l in a["lines"]}
            ceps = {l["cepa"] for l in a["lines"]}
            clear = len(mfns) == 1 and len(ceps) == 1 and None not in mfns | ceps
            mfn, cep = (next(iter(mfns)), next(iter(ceps))) if clear else (None, None)
            rows.append([f"<b>{esc(c)}</b>", esc(names[c]), badge(a["headline"]), f"{mfn:g}%" if clear else "-", f"{cep:g}%" if clear else "-",
                         f"{E.duty_saving(value, mfn, cep):,.2f}" if clear else "-", esc(a["rule"]["rule"])])
        table([t(L, "hs"), t(L, "desc"), t(L, "treat"), t(L, "mfn"), t(L, "cepa_now"), t(L, "saving"), t(L, "origin_rule")], rows)
        st.caption("Saving uses the annex basic rate (position on 1 April 2022), in the same currency as the value entered. A dash means lines differ or the current rate is not stated.")
    else:
        SV = E.services(D).reset_index(drop=True)
        chosen = st.multiselect("Compare up to 5 sectors", list(SV.index), default=[sid], max_selections=5, format_func=lambda i: SV.loc[i, "sector"][:80], key=f"cmps_{D}_{sid}")
        table(["Sector", "CPC", "Mode 1", "Mode 2", "Mode 3", "Mode 4"],
              [[esc(SV.loc[i, "sector"]), esc(SV.loc[i, "cpc"]), esc(E.mode_text(SV.loc[i, "mode1"])), esc(E.mode_text(SV.loc[i, "mode2"])), esc(E.mode_text(SV.loc[i, "mode3_foreign_equity"])),
                esc(SV.loc[i, "mode4"])] for i in chosen])

# 4 Check eligibility ------------------------------------------------
with tabs[3]:
    if KIND == "services":
        planned = st.number_input("Planned foreign ownership in the local entity, %", min_value=0.0, max_value=100.0, value=100.0, step=1.0, key=f"own_{D}_{sid}")
        res = E.ownership_check(SVC["mode3_foreign_equity"], planned)
        msg = {"pass": ("Within the ownership figure in the CEPA commitment.", "good"), "fail": ("Above the ownership figure, or not open, under the CEPA commitment.", "bad"),
               "nocommit": ("No CEPA commitment for commercial presence in this sector. Domestic law decides.", ""),
               "manual": ("The commitment has conditions. Read the wording below.", "")}[res]
        note(msg[0], msg[1])
        note(f"Mode 3 wording: {SVC['mode3_foreign_equity']}", "info")
        md("#### Staff movement (horizontal commitments)")
        if D == E.IN_OM:
            table(["Category", "Stay in Oman"], [["Business visitors", "Up to 90 days"], ["Intra-corporate transferees", "2 years, renewable to a maximum of 4; limited to 50%"],
                                                  ["Contractual service suppliers", "Up to 2 years, plus up to 2 more"], ["Professionals", "180 days"]])
        else:
            table(["Category", "Stay in India"], [["Business visitors", "90 days on a single visit; no local remuneration"],
                                                  ["Intra-corporate transferees", "2 years or the contract period, whichever is less"]])
        source_line(f"CEPA {ANNEX_S}", E.URL["8B" if D == E.IN_OM else "8A"])
    elif not (A and A["found"]):
        no_item()
    else:
        code, rule = A["code"], A["rule"]["rule"]
        md(f'<div class="summary"><div class="t">{esc(t(L, "origin_rule"))} · {esc(code)}</div><b>{esc(rule or "-")}</b>'
           f'<div class="src">CC = change of chapter · CTH = change of heading · CTSH = change of subheading · VA = value addition · WO = wholly obtained</div></div>')
        opts = ["?", "y", "n"]
        show = lambda v: t(L, {"?": "unanswered", "y": "yes", "n": "no"}[v])  # noqa: E731
        val = {"?": None, "y": True, "n": False}
        k = f"{D}_{code}"
        ask = lambda q, name: val[choice(st.radio, t(L, q), opts, show, f"{name}_{k}", horizontal=True)]  # noqa: E731
        args = dict(direct=ask("q_direct", "e_direct"), minimal_only=ask("q_minimal", "e_min"))
        if rule == "WO":
            args["wholly_obtained"] = ask("q_wo", "e_wo")
        if re.search(r"\b(CC|CTH|CTSH)\b", rule):
            args["shift_done"] = ask("q_shift", "e_shift")
        if rule == "WO" and args.get("wholly_obtained") is False or args.get("shift_done") is False:
            args["not_shifted_share"] = st.number_input(t(L, "q_share"), min_value=0.0, max_value=100.0, value=None, key=f"e_share_{k}")
        if "VA" in rule:
            method = choice(st.radio, t(L, "method"), ["down", "up"], lambda m: t(L, m), f"e_method_{k}", horizontal=True)
            args["method"] = method
            price = st.number_input(t(L, "price"), min_value=0.0, value=None, key=f"e_price_{k}")
            if code.startswith("71"):
                st.caption("Chapter 71: value addition must be worked on the FOB value (Annex 3B).")
            if method == "down":
                nom = st.number_input(t(L, "nom"), min_value=0.0, value=None, key=f"e_nom_{k}")
                if price and nom is not None:
                    args["va_percent"] = E.value_addition(price, nom)
            else:
                cols = st.columns(3)
                parts = [cols[i].number_input(t(L, n), min_value=0.0, value=None, key=f"e_{n}_{k}") for i, n in enumerate(("om", "labour", "overhead"))]
                if price and all(p is not None for p in parts):
                    args["va_percent"] = E.value_addition_build_up(price, *parts)
            if "va_percent" in args:
                md(kpi(t(L, "va"), f"{args['va_percent']:.2f}%", t(L, method), "gold"))
        result = E.check_origin(code, **args)
        S[f"elig_{k}"] = result
        kind = {"pass": "good", "fail": "bad", "incomplete": "info", "manual": ""}[result["result"]]
        md(f'<div class="note {kind}"><b>{esc(t(L, result["result"]))}</b><br>' + "<br>".join(esc(r) for r in result["reasons"]) + "</div>")
        st.caption("A screening check only. The issuing authority decides origin and issues the certificate.")
        source_line("CEPA Chapter 3 and Annex 3B", E.URL["3B"])


# 5 CEPA Passport ----------------------------------------------------
def passport_lines() -> list[tuple[str, str]]:
    """(style, text) pairs shared by the screen and the Word file."""
    out = [("h", f"{TAB_NAMES[4]}: {t(L, D)}")]
    if KIND == "goods":
        out.append(("p", f"{t(L, 'hs')}: {A['code']}"))
        for l in ([PICKED] if PICKED else A["lines"][:20]):
            out.append(("b", f"{l['hs8']} · {l['description']} · {t(L, 'mfn')}: {rate(l['mfn_text'])} · {t(L, 'cepa_now')}: {cepa_text(l)} · {treatment(l)}"))
        out.append(("p", f"{t(L, 'origin_rule')}: {A['rule']['rule']}"))
        result = S.get(f"elig_{D}_{A['code']}")
        if result:
            out.append(("p", f"{t(L, result['result'])}"))
        docs, src = A["documents"], (E.SRC_2B if D == E.IN_OM else E.SRC_2A)
    else:
        out += [("p", f"{SVC['sector']} (CPC {SVC['cpc']})"), ("b", f"Mode 1: {E.mode_text(SVC['mode1'])}"), ("b", f"Mode 2: {E.mode_text(SVC['mode2'])}"),
                ("b", f"Mode 3: {SVC['mode3_foreign_equity']}"), ("b", f"Mode 4: {SVC['mode4']}")]
        docs, src = E.documents(f"SVC-{D}", ""), f"CEPA {ANNEX_S}"
    out.append(("h", t(L, "docs")))
    out += [("b", f"{t(L, d['stage'])}: {d[f'doc_{L}']} [{t(L, d['status'])}]") for d in docs]
    out.append(("p", f"{t(L, 'source')}: {src}. {t(L, 'as_of')} {E.AS_OF}."))
    out.append(("p", t(L, "disclaimer")))
    return out


def to_word(lines: list[tuple[str, str]], rtl: bool) -> bytes:
    from docx import Document
    from docx.oxml.ns import qn
    doc = Document()
    for style, text in lines:
        p = doc.add_heading(text, level=1) if style == "h" else doc.add_paragraph(text, style="List Bullet" if style == "b" else None)
        if rtl:
            p._p.get_or_add_pPr().append(p._p.makeelement(qn("w:bidi"), {}))
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


with tabs[4]:
    if KIND == "goods" and not (A and A["found"]):
        no_item()
    else:
        lines = passport_lines()
        body = "".join(f"<h3>{esc(x)}</h3>" if s == "h" else f"<div>• {esc(x)}</div>" if s == "b" else f"<p>{esc(x)}</p>" for s, x in lines)
        md(f'<div class="card">{body}</div>')
        name = A["code"] if KIND == "goods" else f"service_{sid}"
        st.download_button(f"{t(L, 'download')} Word", to_word(lines, L == "ar"), f"CEPA_Passport_{D}_{name}.docx",
                           "application/vnd.openxmlformats-officedocument.wordprocessingml.document")

# 6 Tax and invoicing ------------------------------------------------
with tabs[5]:
    if KIND == "services":
        if D == E.IN_OM:
            table(["Topic", "Position"], [["Oman VAT", "Standard rate 5% (VAT Law, Royal Decree 121/2020). Confirm how your supply is treated."],
                                          ["India GST on the export", "Zero-rated if the conditions of section 2(6) of the IGST Act 2017 are met (section 16)."]])
        else:
            table(["Topic", "Position"], [["India GST on the import", "IGST is generally paid by the Indian recipient under reverse charge (section 5(3) of the IGST Act; Notification 10/2017-Integrated Tax (Rate))."],
                                          ["Withholding tax", "Check section and treaty position under Indian income-tax law and the India-Oman tax treaty before paying."]])
        note("CEPA services commitments do not change VAT, GST or income tax.", "info")
    elif not (A and A["found"]):
        no_item()
    elif LINE is None:
        note(f"{t(L, 'mixed')}: {t(L, 'line')}?", "info")
    elif LINE["category"] == "prohibited":
        note(treatment(LINE), "bad")
    else:
        key = f"{D}_{LINE['sno']}"
        c = st.columns(3)
        cif = c[0].number_input(t(L, "value"), min_value=0.0, value=10000.0, step=1000.0, key=f"tax_cif_{key}")
        mfn = c[1].number_input("Applied (MFN) duty today, %", min_value=0.0, value=LINE["mfn"], key=f"tax_mfn_{key}",
                                help="Filled from the annex (1 April 2022). Replace with today's rate.")
        cepa_default = LINE["cepa"]
        cepa = c[2].number_input("CEPA duty to claim, %", min_value=0.0, value=cepa_default, key=f"tax_cepa_{key}",
                                 help="Blank when the annex does not give the current-year rate. Enter it from the customs tariff.")
        if D == E.OM_IN and A["top"] and A["top"]["notification"]:
            note(f"Notification 20/2026-Customs entry for this Top 100 item (carried from the current app; confirm on CBIC): {A['top']['notification']}", "info")
        if LINE["category"] == "quota":
            note(f"Quota line: {LINE['modality']}. The in-quota rate needs a DGFT TRQ authorisation; outside the quota the applied rate applies.")
        if mfn is None or cepa is None:
            note("Enter the CEPA rate from the current customs tariff to calculate." if cepa is None else "Enter the applied duty rate. This line has a specific or compound duty.")
        else:
            use = min(mfn, cepa)
            if D == E.OM_IN:
                x = st.columns(3)
                aidc = x[0].number_input("AIDC, % (if notified)", min_value=0.0, value=0.0, key=f"tax_aidc_{key}")
                sws = x[1].number_input("Social welfare surcharge, % of basic duty", min_value=0.0, value=10.0, key=f"tax_sws_{key}", help="Section 110, Finance Act 2018. Some goods are exempt.")
                igst = x[2].number_input("IGST, % (rate for your item)", min_value=0.0, value=None, key=f"tax_igst_{key}")
                calc = (lambda r: E.landed_india(cif, r, aidc, sws, igst)) if igst is not None else None
            else:
                vat = st.number_input("Oman VAT, %", min_value=0.0, value=5.0, key=f"tax_vat_{key}", help="Standard rate 5%. Some goods are zero-rated or exempt. Excise is not included.")
                calc = lambda r: E.landed_oman(cif, r, vat)  # noqa: E731
            if calc is None:
                note("Enter the IGST rate to see the landed cost.", "info")
            else:
                without, with_ = calc(mfn), calc(use)
                table(["", "Without CEPA", "With CEPA"], [[esc(n), f"{without[n]:,.2f}", f"{with_[n]:,.2f}"] for n in without])
                m = st.columns(2)
                m[0].markdown(kpi(t(L, "saving"), f"{E.duty_saving(cif, mfn, use):,.2f}", f"{mfn:g}% to {use:g}% on basic duty", "gold"), unsafe_allow_html=True)
                m[1].markdown(kpi("Landed cost difference", f"{without['Landed cost'] - with_['Landed cost']:,.2f}", "Includes the effect on other levies", "navy"), unsafe_allow_html=True)
        md("#### Pro-forma invoice")
        p = st.columns(2)
        seller = p[0].text_input("Seller", key="pf_seller", max_chars=100)
        buyer = p[1].text_input("Buyer", key="pf_buyer", max_chars=100)
        q = st.columns(3)
        qty = q[0].number_input("Quantity", min_value=0.0, value=1.0, key="pf_qty")
        price = q[1].number_input("Unit price", min_value=0.0, value=0.0, key="pf_price")
        cur = q[2].selectbox("Currency", ["USD", "OMR", "INR"], key="pf_cur")
        total = E.money(Decimal(str(qty)) * Decimal(str(price)))
        origin_c = "India" if D == E.IN_OM else "Oman"
        inv = [("h", "Pro-forma invoice"), ("p", f"Seller: {seller}"), ("p", f"Buyer: {buyer}"), ("b", f"HS code: {LINE['hs8']} ({HOST} tariff)"),
               ("b", f"Goods: {LINE['description']}"), ("b", f"Country of origin: {origin_c}"), ("b", f"Quantity: {qty:g}; unit price: {cur} {price:,.3f}"),
               ("b", f"Total: {cur} {total:,.2f}"), ("p", "Preference under the India-Oman CEPA to be claimed with a Certificate of Origin issued by the authorised agency.")]
        st.download_button(f"{t(L, 'download')} pro-forma (Word)", to_word(inv, False), f"proforma_{LINE['hs8']}.docx",
                           "application/vnd.openxmlformats-officedocument.wordprocessingml.document")

# 7 Business hub -----------------------------------------------------
with tabs[6]:
    md("#### Shipment checklist")
    items = (["Confirm the HS code with your customs broker", "Check the CEPA treatment of the line", "Test the origin rule and keep the cost sheet",
              "Apply for the Certificate of Origin", "Arrange product certificates and permits", "Send documents to the importer before arrival"]
             if KIND == "goods" else ["Find the sector and CPC code", "Check ownership and staff conditions", "Check domestic licensing law",
                                      "Agree the mode of supply in the contract", "Plan visas and work permits", "Set up tax and foreign-exchange reporting"])
    done = sum(st.checkbox(x, key=f"chk_{KIND}_{i}") for i, x in enumerate(items))
    st.progress(done / len(items), text=f"{done} / {len(items)}")
    md("#### Time limits and rules (CEPA Chapters 2 and 3)")
    table(["Matter", "Rule"], [["Certificate of Origin validity", "12 months from issue"],
                               ["When issued", "Before export or within 5 working days; retrospective within 12 months, marked ISSUED RETROSPECTIVELY"],
                               ["Records", "At least 5 years"], ["Refund of excess duty", "Claim within 1 year of import"],
                               ["Importer's reply to a verification query", "10 working days"], ["Repair or alteration", "Re-entry within 1 year free of duty, except on the addition"],
                               ["TRQ annual allocation (into India)", "Apply by 28 February for FY 2027-28 onwards"]])
    md("#### Portals")
    md(" · ".join(link(u, n) for n, u in [("Trade Connect (e-CoO)", "https://trade.gov.in"), ("DGFT", "https://www.dgft.gov.in"), ("ICEGATE", "https://www.icegate.gov.in"),
                                          ("Oman Customs", "https://www.customs.gov.om"), ("APEDA", "https://apeda.gov.in"), ("CBIC", "https://www.cbic.gov.in"), ("RBI", "https://www.rbi.org.in")]))

# 8 CEPA Library -----------------------------------------------------
with tabs[7]:
    table(["Document", "Link"], [[esc(n), link(u, "Open")] for n, u in [
        ("Agreement: all chapters and annexes (Department of Commerce)", E.URL["CEPA"]), ("Annex 2A: India's tariff schedule", E.URL["2A"]),
        ("Annex 2B: Oman's tariff schedule", E.URL["2B"]), ("Chapter 3: Rules of Origin", E.URL["3"]), ("Annex 3B: Product specific rules", E.URL["3B"]),
        ("Annex 8A: India's services commitments", E.URL["8A"]), ("Annex 8B: Oman's services commitments", E.URL["8B"])]])
    md("#### Search the tariff schedule")
    pre = E.digits(st.text_input("HS code starts with", key="lib_hs", max_chars=8))
    if len(pre) >= 2:
        sch = E.schedule(D)
        hit = sch[sch["hs8"].str.startswith(pre)][["hs8", "description", "mfn", "modality"]]
        st.caption(f"{len(hit):,} lines" + (" (first 500 shown)" if len(hit) > 500 else ""))
        st.dataframe(hit.head(500).rename(columns={"hs8": "HS code", "description": "Description", "mfn": "Basic rate", "modality": "CEPA category"}), hide_index=True, width="stretch")
    with st.expander("Annex 3B rules by chapter or code"):
        st.dataframe(E.tables()["psr"].rename(columns={"code": "Chapter / code", "rule": "Rule", "note": "Note"}), hide_index=True, width="stretch")

# 9 Sources and help -------------------------------------------------
with tabs[8]:
    md("#### How to use\n1. Choose the direction and goods or services.\n2. Pick from the Top 100, or type an HS code or product name.\n3. Read the result, documents and origin check in the tabs.")
    md("#### Guardrails")
    table(["Rule", "How it works"], [["Rates and eligibility", "Only from fixed tables and rules in code. AI cannot change them."],
                                     ["AI search", "Turns your words into English product words. Codes come only from the schedules."],
                                     ["AI explanation", "Dropped if it contains a figure that is not in the record."],
                                     ["Unknown code", "No rate is shown."], ["Privacy", "No data is saved by this app. If AI is on, your typed words go to Google Gemini: do not enter client or confidential data."]])
    md("#### Data and limits")
    table(["Data", "Basis"], [["Oman tariff (7,872 lines)", "Annex 2B as uploaded; basic rate as on 1 April 2022"], ["India tariff (12,556 lines)", "Annex 2A; basic rate as on 1 April 2022"],
                              ["Top 100 India to Oman", "File supplied by the user, report dated 15/12/2026"], ["Top 100 Oman to India", "Carried over from the current app; not re-checked"],
                              ["Staged rates", "The annexes give the period, not the rate for each year"], ["Notification 20/2026 entries", "Carried over from the current app; confirm on CBIC"],
                              ["Hindi and Arabic", "To be checked by a native speaker"], ["Data checked", E.AS_OF]])
    note("For a binding answer, ask the customs authority for an advance ruling.", "info")

md(f'<div class="disc">{esc(t(L, "disclaimer"))}</div>')
