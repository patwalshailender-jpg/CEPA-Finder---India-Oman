"""CEPA Finder: India-Oman CEPA for goods (HS code) and services, in English, Hindi and Arabic.

Run:  streamlit run app.py
Rates, rules and documents come from the fixed tables in data/ through engine.py. AI only searches and explains.
"""
from __future__ import annotations

import datetime as dt
import html
import re

import altair as alt
import pandas as pd
import streamlit as st

import ai
import docs_word as W
import engine as E
import theme
from i18n import IDX, LANGS, T, t
from style import CSS, LOGO, RTL_CSS

st.set_page_config(page_title="CEPA Finder · India-Oman", layout="wide", initial_sidebar_state="collapsed")
st.markdown(CSS, unsafe_allow_html=True)
st.markdown(theme.CSS_V2, unsafe_allow_html=True)
st.markdown("""<style>.tbl{width:100%;border-collapse:collapse;background:#fff;border:1px solid var(--line);border-radius:12px;overflow:hidden;font-size:.9rem;margin:4px 0 12px 0}
.tbl th{background:#0B1F3A;color:#fff;text-align:start;padding:8px 10px;font-size:.78rem}.tbl td{padding:8px 10px;border-top:1px solid var(--line);vertical-align:top}
.tbl tr:nth-child(even) td{background:#F8FAFC}span.tag{display:inline-block;border-radius:999px;padding:2px 9px;font-size:.72rem;font-weight:700;white-space:nowrap}
[data-testid="stHeaderActionElements"]{display:none}.stTabs [data-testid="stTab"]{padding:9px 11px !important}
span.tag.o{background:#DCFCE7;color:#166534}span.tag.c{background:#FEF3C7;color:#92400E}.wrap{overflow-x:auto}
[class*="st-key-doc_"],[class*="st-key-libcard_"],[class*="st-key-step_"],[class*="st-key-party_"]{background:#fff;box-shadow:0 3px 10px rgba(18,50,92,.05)}
[class*="st-key-libcard_"]{min-height:215px}[class*="st-key-libcard_"]:hover{box-shadow:0 12px 26px rgba(18,50,92,.13);transform:translateY(-2px);transition:all .18s ease}
[class*="st-key-step_ok"]{border-left:5px solid #15803D !important}[class*="st-key-step_no"]{border-left:5px solid #B91C1C !important}[class*="st-key-step_wait"]{border-left:5px solid #94A3B8 !important}
.verdict{border-radius:16px;padding:16px 20px;margin:10px 0;border:2px solid}.verdict h3{margin:0 0 6px 0}.verdict ul{margin:6px 0}
.verdict.pass{background:#F0FDF4;border-color:#15803D}.verdict.fail{background:#FEF2F2;border-color:#B91C1C}.verdict.incomplete{background:#F8FAFC;border-color:#94A3B8}.verdict.manual{background:#FFFBEB;border-color:#B45309}
[class*="st-key-main_tabs"] [role="tabpanel"] [data-testid="stTab"]::before{display:none !important}</style>""", unsafe_allow_html=True)

COLOR = {"free": "#15803D", "phased": "#0E7C86", "reduce": "#0E7C86", "quota": "#B45309", "none": "#475569", "prohibited": "#B91C1C",
         "check": "#B45309", "mixed": "#B45309", "notfound": "#B91C1C"}
S = st.session_state
esc = lambda x: html.escape(str(x))  # noqa: E731


def md(x: str) -> None:
    st.markdown(x, unsafe_allow_html=True)


def note(text: str, kind: str = "", ltr: bool = False) -> None:
    """ltr keeps English text readable on the right-to-left Arabic screen."""
    md(f'<div class="note {kind}"{' dir="ltr"' if ltr else ""}>{esc(text)}</div>')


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
    """One sentence on what the annex and the notification say for a tariff line."""
    c, m, y, n = line["category"], line["modality"], line["years"], line.get("notif")
    if c == "free":
        return t(L, "tr_free")
    if c == "phased":
        return t(L, "tr_phased").format(y=y, c=f"category {m}" if m in ("B", "C") else m)
    if c == "quota" and n and n["table"] == "III":
        return t(L, "tr_trq").format(q=n["quota_qty"], m=m)
    if c in ("reduce", "quota"):
        return f"{m}."
    if c == "prohibited":
        return t(L, "tr_prohibited")
    if c == "none":
        return t(L, "tr_excluded") if m == "EXC" else t(L, "tr_noelim").format(m=m)
    return t(L, "tr_annex").format(m=m)


def cepa_text(line: dict) -> str:
    """The CEPA rate today. Imports into India use Notification 20/2026-Customs (basic customs duty, plus AIDC where it sets one)."""
    c, n = line["category"], line.get("notif")
    if c == "prohibited":
        return "-"
    if n and n["split"]:
        return " / ".join(f"{x:g}%" for x in sorted({r for _, r in n["split"]})) + " " + t(L, "by_desc")
    cess = f" + AIDC {n['aidc']:g}%" if n and n["aidc"] else ""
    if c == "quota":
        if n and n["table"] == "III":
            return t(L, "quota_nil") if n["quota_qty"] == "NIL" else f"{n['bcd']:g}% {t(L, 'in_quota')}{cess}"
        return t(L, "not_stated")
    if c == "free":
        return "0%" + cess
    if c == "none":
        return rate(line["mfn_text"])
    if n and n["bcd"] is not None:
        return f"{n['bcd']:g}%{cess}"
    return t(L, "not_stated")


def notif_note(lines: list[dict]) -> None:
    """What Notification 20/2026-Customs says for the Indian tariff lines on screen."""
    missing = [l["hs8"] for l in lines if not l["notif"] and l["category"] != "none"]
    found = [l for l in lines if l["notif"]]
    keys = {(l["notif"]["table"], l["notif"]["bcd"], l["notif"]["aidc"], l["notif"]["quota_qty"], tuple(l["notif"]["split"]), tuple(l["notif"]["moved"])) for l in found}
    if len(keys) == 1:
        n = found[0]["notif"]
        head = f"{E.NOTIF}, Table {n['table']}: "
        if n["split"]:
            text = head + "the rate depends on the description. " + "; ".join(f"{d}: BCD {r:g}%" for d, r in n["split"]) + "."
        elif n["table"] == "III":
            text = head + (f"tariff rate quota quantity {n['quota_qty']}. In-quota BCD {n['bcd']:g}%, AIDC {n['aidc']:g}%. "
                           + ("No in-quota quantity is available while the quantity is nil." if n["quota_qty"] == "NIL"
                              else "Needs a TRQ authorisation from DGFT (Public Notice 20/2026-27 sets the procedure; confirm on dgft.gov.in)."))
            if n["description"] != "All goods":
                text += f" Entry wording: {n['description']}."
        else:
            text = head + f"BCD {n['bcd']:g}%" + (f", AIDC {n['aidc']:g}%" if n["table"] == "II" else "") + "."
        for l in found:
            if l["notif"]["moved"]:
                text += f" Annex code {l['hs8']} is not in the notification; it lists {', '.join(l['notif']['moved'])} under the same heading. Confirm your tariff item."
                break
        note(text + " Oman origin must be proved. Later amendments are not checked.", "info", ltr=True)
    elif found:
        note(f"{E.NOTIF}: the rate differs by tariff line. See the CEPA rate column.", "info", ltr=True)
    if missing:
        more = f" and {len(missing) - 5} more" if len(missing) > 5 else ""
        other = E.related_items(missing[0])
        also = f" Under the same heading it lists {', '.join(other[:8])} (for {missing[0]})." if other else ""
        note(f"Not listed under this code number in {E.NOTIF}: {', '.join(missing[:5])}{more}.{also} Confirm the current tariff item with customs before claiming the CEPA rate.", "bad", ltr=True)
    md(f'<div class="src">{link(E.URL["NOTIF_ADVISORY"], "Customs EDI advisory on Notification 20/2026 (Chennai Customs)")}</div>')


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
        key = ai.get_key()
        words = ai.search_words(q, key)
        if words:
            found = E.search_text(S.direction, words)
            if found:
                S.message = f"{t(S.lang, 'ai_used')}: {words}"
        elif not key:
            S.message = t(S.lang, "ai_off")
        elif ai.last_error():
            S.message = f"{t(S.lang, 'ai_fail')} ({ai.last_error()})"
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
            if len({(l["category"], l["mfn_text"], l["modality"], cepa_text(l)) for l in A["lines"]}) == 1:
                LINE = A["lines"][0]
            else:
                by_no = {l["sno"]: l for l in A["lines"]}
                pick = choice(st.selectbox, f"{t(L, 'line')} ({len(by_no)})", [""] + list(by_no),
                              lambda n: t(L, "all_lines") if not n else f"{by_no[n]['hs8']} · {rate(by_no[n]['mfn_text'])} · {by_no[n]['description'][:90]} · {by_no[n]['modality'][:40]}",
                              f"line_{D}_{S.code}")
                LINE = PICKED = by_no.get(pick)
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


def template_ctx(item: str, code: str, service: bool) -> dict:
    india_out = D == E.IN_OM
    return {"direction": t("en", D), "code": code, "item": item, "service": service,
            "origin": "India" if india_out else "Oman", "destination": "Oman" if india_out else "India",
            "exp_tax": "GSTIN" if india_out else "VATIN", "imp_tax": "VATIN" if india_out else "GSTIN"}


def show_docs(docs: list[dict], ctx: dict) -> None:
    md(f"#### {t(L, 'docs')} ({len(docs)})")
    mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    stem = f"{D}_{W.file_name(ctx['code'])}"
    a, b = st.columns([3, 2], vertical_alignment="center")
    a.caption(t(L, "template_note"))
    b.download_button(t(L, "all_templates"), lambda: W.templates_docx(docs, ctx), f"CEPA_templates_{stem}.docx", mime,
                      key=f"tpl_all_{stem}_{L}", type="primary", on_click="ignore", width="stretch")
    stage = None
    for d in docs:
        if d["stage"] != stage:
            stage = d["stage"]
            md(f"**{esc(t(L, stage))}**")
        with st.container(border=True, key=f"doc_{d['id']}_{stem}"):
            c1, c2, c3 = st.columns([7, 1.5, 2], vertical_alignment="center")
            flag = f' <span class="tag c">{esc(t(L, "confirm"))}</span>' if d["status"] == "confirm" else ""
            c1.markdown(f'<b>{esc(d[f"doc_{L}"])}</b>{flag}<div class="src" style="margin:2px 0 0 0">{esc(t(L, "issuer"))}: {esc(d["issued_by"])}'
                        + (f'<br><span dir="ltr" style="unicode-bidi:isolate">{esc(d["note_en"])}</span>' if d["note_en"] else "") + "</div>", unsafe_allow_html=True)
            if d["source_url"]:
                c2.link_button(t(L, "source"), d["source_url"], width="stretch")
            c3.download_button(t(L, "template"), lambda d=d: W.templates_docx([d], ctx), f"{d['id']}_{W.file_name(d['doc_en'])}_{stem}.docx", mime,
                               key=f"tpl_{d['id']}_{stem}_{L}", on_click="ignore", width="stretch")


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
            k[0].markdown(kpi(t(L, "k_oman_zero"), "98.08%", t(L, "k_oman_zero_s")), unsafe_allow_html=True)
        else:
            k[0].markdown(kpi(t(L, "k_india_lib"), "77.79%", t(L, "k_india_lib_s")), unsafe_allow_html=True)
        k[1].markdown(kpi(t(L, "k_trade"), f"USD {tt['FY2025-26 USD mn'].sum():,.1f} mn", t(L, "k_trade_s"), "navy"), unsafe_allow_html=True)
        k[2].markdown(kpi(t(L, "free"), str(int((tt["CEPA"] == "free").sum())), t(L, "k_of100"), "gold"), unsafe_allow_html=True)
        k[3].markdown(kpi(t(L, "k_other"), str(int((tt["CEPA"] != "free").sum())), t(L, "k_other_s"), "navy"), unsafe_allow_html=True)
        st.write("")
        md(f"**{esc(t(L, 'chart'))}**")
        top10 = tt.nlargest(10, "FY2025-26 USD mn")
        top10 = top10.assign(Item=[f"{c} · " + (p[:22] + "…" if len(p) > 22 else p) for p, c in zip(top10["Product"], top10["HS code"])])
        st.altair_chart(alt.Chart(top10).mark_bar(color="#0E7C86").encode(
            x=alt.X("FY2025-26 USD mn:Q", title="USD mn"),
            y=alt.Y("Item:N", sort="-x", title=None, axis=alt.Axis(labelLimit=260)),
            tooltip=["Product:N", "HS code:N", "FY2025-26 USD mn:Q"]), width="stretch")
        show = tt.assign(CEPA=tt["CEPA"].map(lambda c: t(L, c)))
        st.dataframe(show, hide_index=True, width="stretch")
        st.download_button(f"{t(L, 'download')} CSV", show.to_csv(index=False).encode("utf-8-sig"), f"top100_{D}.csv", "text/csv")
        if D == E.OM_IN:
            note("The Oman-to-India Top 100 list is carried over from the current app and has not been re-checked against TradeStat. Rates and treatment are read from Annex 2A.")
    else:
        SV = E.services(D)
        k = st.columns(3)
        k[0].markdown(kpi(t(L, "k_entries"), str(len(SV)), f"{HOST} · {ANNEX_S}"), unsafe_allow_html=True)
        k[1].markdown(kpi(t(L, "k_groups"), str(SV["group"].nunique()), "", "navy"), unsafe_allow_html=True)
        k[2].markdown(kpi(t(L, "k_oman_sub"), "127", t(L, "k_official"), "gold"), unsafe_allow_html=True)
        st.write("")
        st.dataframe(SV[["group", "sector", "cpc", "mode3_foreign_equity"]].rename(columns={"group": "Group", "sector": "Sector", "cpc": "CPC", "mode3_foreign_equity": "Mode 3 (commercial presence)"}), hide_index=True, width="stretch")

# 2 Product or service -----------------------------------------------
def line_table(lines: list[dict]) -> None:
    table([t(L, "hs"), t(L, "desc"), t(L, "mfn"), t(L, "cepa_now"), t(L, "treat")],
          [[f"<b>{esc(l['hs8'])}</b>", esc(l["description"]), esc(rate(l["mfn_text"])), f"<b>{esc(cepa_text(l))}</b>", esc(treatment(l))] for l in lines])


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
        source_line(f"CEPA {ANNEX_S}", E.URL["8B" if D == E.IN_OM else "8A"])
        svc_docs = E.documents(f"SVC-{D}", "")
        if E.ownership_check(SVC["mode3_foreign_equity"], 100) == "nocommit" or SVC["mode3_foreign_equity"].startswith("Not allowed"):
            svc_docs = [{**d, "status": "confirm", "note_en": "No CEPA commitment for commercial presence (mode 3) in this sector; domestic law decides."}
                        if d["id"] in ("D44", "D47", "D48") else d for d in svc_docs]
        show_docs(svc_docs, template_ctx(SVC["sector"], SVC["cpc"], True))
    elif not (A and A["found"]):
        no_item()
    else:
        lines, rule, top = A["lines"], A["rule"], A["top"]
        uniform = PICKED is None and LINE is not None
        same = f'<div class="src">{esc(t(L, "matched_to").format(hs6=A["code"][:6], host=HOST))}</div>' if D == E.IN_OM else ""
        md(f'<div class="card"><h3>{badge(LINE["category"] if LINE else A["headline"])} {esc(t(L, "hs"))} {esc(A["code"])}</h3>'
           f'<div class="hs">{esc(treatment(LINE)) if LINE else esc(t(L, "mixed"))}</div>{same}</div>')
        if LINE:
            k = st.columns(3)
            k[0].markdown(kpi(t(L, "mfn"), rate(LINE["mfn_text"]), HOST, "navy"), unsafe_allow_html=True)
            k[1].markdown(kpi(t(L, "cepa_now"), cepa_text(LINE), "CEPA", "gold"), unsafe_allow_html=True)
            k[2].markdown(kpi(t(L, "origin_rule"), rule["rule"] or "-", f"{rule['level']} {rule['matched']}"), unsafe_allow_html=True)
            st.write("")
            if uniform and len(lines) > 1:
                note(t(L, "same_all").format(n=len(lines), hs6=A["code"][:6], host=HOST), "good")
                with st.expander(t(L, "show_lines").format(n=len(lines))):
                    line_table(lines)
            elif PICKED:
                line_table([PICKED])
        else:
            if D == E.IN_OM and len(A["code"]) >= 6:
                note(t(L, "hs_match"), "info")
            line_table(lines)
        if D == E.OM_IN and len(A["code"]) == 8 and not any(l["hs8"] == A["code"] for l in lines):
            note(t(L, "exact_missing"), "bad")
        if any(l["category"] in ("phased", "reduce") for l in ([PICKED] if PICKED else lines)):
            note(t(L, "year_warn"))
        note(t(L, "lower_mfn"), "info")
        if D == E.OM_IN:
            if top and top["correction"]:
                note(top["correction"])
            notif_note([PICKED] if PICKED else lines)
        if rule["note"]:
            st.caption(rule["note"])
        source_line(E.SRC_2B if D == E.IN_OM else E.SRC_2A, E.URL["2B" if D == E.IN_OM else "2A"])
        if L != "en":
            st.caption(t(L, "annex_english"))
        show_docs(A["documents"], template_ctx(top["product"] if top else lines[0]["description"], A["code"], False))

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
        st.caption("Saving = annex basic rate (position on 1 April 2022) less the CEPA rate (Oman: Annex 2B; India: Notification 20/2026-Customs), on basic duty only, "
                   "in the currency entered. A dash means lines differ, a quota applies or no rate is stated.")
    else:
        SV = E.services(D).reset_index(drop=True)
        chosen = st.multiselect("Compare up to 5 sectors", list(SV.index), default=[sid], max_selections=5, format_func=lambda i: SV.loc[i, "sector"][:80], key=f"cmps_{D}_{sid}")
        table(["Sector", "CPC", "Mode 1", "Mode 2", "Mode 3", "Mode 4"],
              [[esc(SV.loc[i, "sector"]), esc(SV.loc[i, "cpc"]), esc(E.mode_text(SV.loc[i, "mode1"])), esc(E.mode_text(SV.loc[i, "mode2"])), esc(E.mode_text(SV.loc[i, "mode3_foreign_equity"])),
                esc(SV.loc[i, "mode4"])] for i in chosen])

# 4 Check eligibility ------------------------------------------------
def rule_words(rule: str) -> list[str]:
    if rule == "WO":
        return [t(L, "w_wo")]
    if not rule or re.search(r"See Annex|Melt and pour| to | or ", rule):
        return [t(L, "w_manual")]
    out = []
    shift = re.search(r"\b(CC|CTH|CTSH)\b", rule)
    need = re.search(r"VA\s*([\d.]+)%", rule)
    if shift:
        out.append(t(L, "w_" + shift.group(1).lower()))
    if need:
        x = float(need.group(1))
        out.append(t(L, "w_va").format(x=f"{x:g}", y=f"{max(x - 5, 0):g}"))
    return out


def eligibility(code: str, rule: str, line: dict | None) -> None:
    """A short guided check: one plain question at a time, then a clear yes or no."""
    k = f"{D}_{code}"
    india, oman = (x.title() for x in theme.COUNTRY[L])
    origin, dest = (india, oman) if D == E.IN_OM else (oman, india)
    fill = lambda key, **kw: t(L, key).format(o=origin, d=dest, hs2=code[:2], hs4=code[:4], hs6=code[:6], **kw)  # noqa: E731
    manual = bool(rule != "WO" and (not rule or re.search(r"See Annex|Melt and pour| to | or ", rule)))
    shift = None if manual else re.search(r"\b(CC|CTH|CTSH)\b", rule)
    need = None if manual else re.search(r"VA\s*([\d.]+)%", rule)

    md(f"#### {esc(fill('el_title'))}")
    note(fill("el_intro"), "info")
    if line and line["category"] in ("none", "prohibited"):
        note(f"{fill('el_no_cut')} {treatment(line)}", "bad")

    count = [0]

    def question(name: str, options: list[str]) -> str | None:
        """One question card. Returns the answer, or None while it is open."""
        key, wkey = f"e_{name}_{k}", f"e_{name}_{k}__{L}"
        S.setdefault(key, None)
        S[wkey] = S[key]

        def keep() -> None:
            S[key] = S[wkey]

        count[0] += 1
        with st.container(border=True, key=f"step_{'ok' if S[key] else 'wait'}_{name}_{k}"):
            md(f"**{count[0]}. {esc(fill(f'q_{name}'))}**")
            if name == "shift":
                st.caption(fill(f"h_{shift.group(1).lower()}"))
            st.radio(fill(f"q_{name}"), options, index=None, key=wkey, on_change=keep, label_visibility="collapsed",
                     format_func=lambda v: fill(f"a_{name}_{v}"), captions=[fill(f"c_{name}_{v}") for v in options])
        return S[key]

    def flow() -> tuple[dict, bool]:
        """Ask only what still matters. Returns (arguments for the engine, whether every needed answer is in)."""
        source = question("source", ["all", "mixed", "resold"])
        if source is None:
            return {}, False
        if source == "resold":
            return {"traded_only": True}, True
        args: dict = {}
        if source == "mixed":
            work = question("work", ["made", "simple"])
            if work is None:
                return args, False
            if work == "simple":
                return {"minimal_only": True, "wholly_obtained": False, "direct": True}, True
            args = {"minimal_only": False, "wholly_obtained": False}
            test = "wo" if rule == "WO" else "shift" if shift else None
            if test:
                changed = None
                if test == "shift":
                    changed = question("shift", ["yes", "no"])
                    if changed is None:
                        return args, False
                    args["shift_done"] = changed == "yes"
                if test == "wo" or changed == "no":
                    count[0] += 1
                    skey = f"e_share_{k}"
                    with st.container(border=True, key=f"step_{'wait' if S.get(skey) is None else 'ok'}_share_{k}"):
                        md(f"**{count[0]}. {esc(fill('q_share' if test == 'shift' else 'q_share_wo'))}**")
                        st.caption(fill("c_share"))
                        st.number_input(fill("q_share"), min_value=0.0, max_value=100.0, value=None, key=skey, label_visibility="collapsed")
                    if S.get(skey) is None:
                        return args, False
                    args["not_shifted_share"] = S[skey]
                    if S[skey] > 10 and test == "shift" and E.is_textile(code):
                        count[0] += 1
                        wkey2 = f"e_weight_{k}"
                        with st.container(border=True, key=f"step_{'wait' if S.get(wkey2) is None else 'ok'}_weight_{k}"):
                            md(f"**{count[0]}. {esc(fill('q_weight'))}**")
                            st.caption(fill("c_weight"))
                            st.number_input(fill("q_weight"), min_value=0.0, max_value=100.0, value=None, key=wkey2, label_visibility="collapsed")
                        if S.get(wkey2) is None:
                            return args, False
                        args["not_shifted_weight"] = S[wkey2]
                        if S[wkey2] >= 10:
                            return {**args, "direct": True}, True
                    elif S[skey] > 10:
                        return {**args, "direct": True}, True
            if need:
                count[0] += 1
                va, method = va_step(count[0], k, code, float(need.group(1)), fill)
                args["method"] = method
                if va is None:
                    return args, False
                args["va_percent"] = va
                if va + 1e-9 < float(need.group(1)) - (5 if method == "up" else 0):
                    return {**args, "direct": True}, True
        else:
            args = {"wholly_obtained": True}
        ship = question("ship", ["direct", "transit", "other"])
        if ship is None:
            return args, False
        args["direct"] = ship != "other"
        return args, True

    args, complete = flow()

    def restart() -> None:
        for key in [x for x in S if str(x).startswith("e_") and f"_{k}" in str(x)]:
            del S[key]

    if not complete:
        st.caption(fill("el_wait"))
    else:
        result = E.check_origin(code, **args)
        S[f"elig_{k}"] = result
        kind = result["result"]
        usual = rate(line["mfn_text"]) if line else ""
        cut = line is not None and line["category"] == "free" and (line["mfn"] or 0) > 0
        if kind == "pass":
            head = f"✅ {fill('r_yes')}"
            sub = fill("r_yes_rate", a=cepa_text(line), b=usual) if cut else fill("r_yes_plain")
            steps = [fill("n_coo"), fill("n_ship"), fill("n_keep")]
        elif kind == "fail":
            head = f"❌ {fill('r_no')}"
            sub = fill("r_no_rate", b=usual) if line and line["mfn_text"] else fill("r_no_plain")
            steps = []
        else:
            head, sub, steps = f"⚠️ {fill('r_check')}", fill("r_check_sub"), []
        reasons = "".join(f'<li dir="ltr">{esc(r)}</li>' for r in result["reasons"])
        after = f"<b>{esc(fill('n_title'))}</b><ol>{''.join(f'<li>{esc(x)}</li>' for x in steps)}</ol>" if steps else ""
        md(f'<div class="verdict {kind}"><h3>{esc(head)}</h3><p style="font-size:1.05rem">{esc(sub)}</p><ul>{reasons}</ul>{after}</div>')
    if any(S.get(f"e_{n}_{k}") for n in ("source", "work", "shift", "ship")):
        st.button(t(L, "restart"), on_click=restart, key=f"restart_{k}")
    with st.expander(fill("el_rule")):
        md(f"**{esc(t(L, 'hs'))} {esc(code)}: {esc(rule or '-')}**")
        for w in rule_words(rule):
            st.markdown(f"- {w}")


def va_step(n: int, k: str, code: str, required: float, fill) -> tuple[float | None, str]:
    """The value addition question. Returns (value addition or None, method)."""
    mkey = f"e_method_{k}"
    methods = ["down", "up"] if required > 5 else ["down"]  # the build-up threshold is five points lower, so 5% or less leaves none
    method = S.get(mkey, "down") if len(methods) > 1 else "down"
    price = S.get(f"e_price_{k}")
    threshold = required - 5 if method == "up" else required
    va, error = None, None
    try:
        if method == "down" and price is not None and S.get(f"e_nom_{k}") is not None:
            va = E.value_addition(price, S[f"e_nom_{k}"])
        elif method == "up":
            parts = [S.get(f"e_{x}_{k}") for x in ("om", "labour", "overhead")]
            if price is not None and all(p is not None for p in parts):
                va = E.value_addition_build_up(price, *parts)
    except ValueError as exc:
        error = f"err_{'nom' if str(exc) == 'non_originating' else exc}"
    state = "no" if error else "wait" if va is None else "ok" if va + 1e-9 >= threshold else "no"
    with st.container(border=True, key=f"step_{state}_va_{k}"):
        md(f"**{n}. {esc(fill('q_va'))}**")
        st.caption(fill("c_va", x=f"{threshold:g}"))
        if len(methods) > 1:
            choice(st.radio, fill("q_figures"), methods, lambda m: fill(f"a_method_{m}"), mkey, horizontal=True)
        if code.startswith("71"):
            st.caption("Chapter 71: value addition must be worked on the FOB value (Annex 3B).")
        st.number_input(t(L, "price"), min_value=0.0, value=None, key=f"e_price_{k}")
        if method == "down":
            st.number_input(t(L, "nom"), min_value=0.0, value=None, key=f"e_nom_{k}")
        else:
            cols = st.columns(3)
            for c, x in zip(cols, ("om", "labour", "overhead")):
                c.number_input(t(L, x), min_value=0.0, value=None, key=f"e_{x}_{k}")
        if error:
            note(t(L, error), "bad")
        elif va is not None:
            st.progress(min(va / 100, 1.0), text=fill("va_now", a=f"{va:.2f}", x=f"{threshold:g}"))
    return va, method


with tabs[3]:
    if KIND == "services":
        md("#### Can you hold the ownership you plan?")
        note("This compares your planned foreign ownership with the CEPA commitment for the selected service sector. Move the slider.", "info")
        planned = st.slider("Planned foreign ownership in the local entity, %", 0, 100, 100, key=f"own_{D}_{sid}")
        res = E.ownership_check(SVC["mode3_foreign_equity"], planned)
        msg = {"pass": ("pass", "✅ Within the ownership figure in the CEPA commitment."), "fail": ("fail", "❌ Above the ownership figure, or not open, under the CEPA commitment."),
               "nocommit": ("manual", "⚠️ No CEPA commitment for commercial presence in this sector. Domestic law decides."),
               "manual": ("manual", "⚠️ The commitment has conditions. Read the wording below.")}[res]
        md(f'<div class="verdict {msg[0]}"><h3>{esc(msg[1])}</h3>Mode 3 wording: {esc(SVC["mode3_foreign_equity"])}</div>')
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
        eligibility(A["code"], A["rule"]["rule"], LINE)
        source_line("CEPA Chapter 3 and Annex 3B", E.URL["3B"])
        st.caption(t(L, "screen"))


# 5 Tax and invoicing ------------------------------------------------
def invoice_form() -> None:
    india = D == E.IN_OM
    k = f"inv_{D}"
    tax_id, reg_id = ("GSTIN", "IEC") if india else ("VATIN", "Commercial registration (CR) no.")
    md(f"#### Commercial invoice: {'export from India (GST)' if india else 'export from Oman (VAT)'}")
    st.caption("Particulars follow CGST Rule 46 and the export endorsement." if india
               else "Particulars follow Article 144 of Oman's VAT Executive Regulations. Exports outside the GCC are zero-rated (VAT Law, Article 52).")
    kind = st.radio("Document", ["commercial", "proforma"], format_func={"commercial": "Commercial / tax invoice", "proforma": "Pro-forma (quotation)"}.get,
                    horizontal=True, key=f"{k}_kind")
    c1, c2 = st.columns(2)
    with c1.container(border=True, key=f"party_seller_{D}"):
        md("**Supplier / exporter**")
        seller = {"name": st.text_input("Name", key=f"{k}_sname", max_chars=120), "address": st.text_area("Address", key=f"{k}_sadd", max_chars=300, height=80),
                  "tax_id": st.text_input(tax_id, key=f"{k}_stax", max_chars=20), "reg_id": st.text_input(reg_id, key=f"{k}_sreg", max_chars=20)}
    with c2.container(border=True, key=f"party_buyer_{D}"):
        md("**Buyer / importer**")
        buyer = {"name": st.text_input("Name", key=f"{k}_bname", max_chars=120), "address": st.text_area("Address", key=f"{k}_badd", max_chars=300, height=80),
                 "tax_id": st.text_input("VAT / tax no." if india else "GSTIN / tax no.", key=f"{k}_btax", max_chars=20)}
        delivery = st.text_area("Delivery address (blank = buyer's address)", key=f"{k}_deliv", max_chars=300, height=68)

    md("**Invoice and shipment**")
    a = st.columns(4)
    number = a[0].text_input("Invoice no.", key=f"{k}_no", max_chars=16)
    date = a[1].date_input("Date of issue", value=dt.date.today(), key=f"{k}_date", format="DD/MM/YYYY")
    supply = a[2].date_input("Date of supply", value=None if india else dt.date.today(), key=f"{k}_sdate", format="DD/MM/YYYY")
    paid = a[3].date_input("Date of payment", value=None, key=f"{k}_pdate", format="DD/MM/YYYY")
    b = st.columns(4)
    currency = b[0].selectbox("Currency", ["USD", "OMR", "INR"], key=f"{k}_cur")
    local = "INR" if india else "OMR"
    fx = b[1].number_input(f"Exchange rate: 1 {currency} in {local}", min_value=0.0, value=None, format="%.4f", key=f"{k}_fx_{currency}", disabled=currency == local)
    terms = b[2].text_input("Payment terms", key=f"{k}_terms", max_chars=80)
    incoterm = b[3].selectbox("Incoterms", ["FOB", "CIF", "CFR", "EXW", "FCA", "DAP", "DDP"], key=f"{k}_inco")
    c = st.columns(4)
    pol = c[0].text_input("Port of loading", key=f"{k}_pol", max_chars=60)
    pod = c[1].text_input("Port of discharge", key=f"{k}_pod", max_chars=60)
    mode = c[2].selectbox("Mode of transport", ["Sea", "Air", "Land"], key=f"{k}_mode")
    ref = c[3].text_input("B/L or AWB no.", key=f"{k}_ref", max_chars=40)
    d = st.columns(4)
    packages = d[0].text_input("Packages (number and kind)", key=f"{k}_pkg", max_chars=60)
    net = d[1].text_input("Net weight", key=f"{k}_net", max_chars=30)
    gross = d[2].text_input("Gross weight", key=f"{k}_gross", max_chars=30)
    coo = d[3].text_input("CEPA Certificate of Origin no.", key=f"{k}_coo", max_chars=40)

    md("**Items** (add rows with the + button)")
    start = pd.DataFrame([{"Description": A["top"]["product"] if A["top"] else A["lines"][0]["description"], "HS code": A["code"], "Quantity": 1.0, "Unit": "KGS",
                           "Unit price": 0.0, "Discount": 0.0}])
    edited = st.data_editor(start, num_rows="dynamic", hide_index=True, width="stretch", key=f"{k}_items_{A['code']}",
                            column_config={"Description": st.column_config.TextColumn(width="large"),
                                           "Quantity": st.column_config.NumberColumn(min_value=0.0, format="%.3f"),
                                           "Unit price": st.column_config.NumberColumn(min_value=0.0, format="%.3f"),
                                           "Discount": st.column_config.NumberColumn("Discount (amount)", min_value=0.0, format="%.3f")})
    text = lambda v: "" if pd.isna(v) else str(v).strip()  # noqa: E731
    num = lambda v: 0.0 if pd.isna(v) else float(v)  # noqa: E731
    items = [{"desc": text(r["Description"]), "hs": text(r["HS code"]), "qty": num(r["Quantity"]), "unit": text(r["Unit"]),
              "price": num(r["Unit price"]), "discount": num(r["Discount"])} for r in edited.to_dict("records")]
    items = [i for i in items if i["desc"] or i["hs"] or i["price"]]

    md("**Tax**")
    supply_type, lut, irn = None, "", ""
    if india:
        e = st.columns(3)
        supply_type = e[0].radio("Export supply", ["lut", "igst"], format_func={"lut": "Under LUT / bond, without IGST", "igst": "With payment of IGST"}.get, key=f"{k}_stype")
        if supply_type == "lut":
            lut = e[1].text_input("LUT ARN", key=f"{k}_lut", max_chars=30)
            tax_rate = 0.0
        else:
            tax_rate = e[1].number_input("IGST rate, %", min_value=0.0, max_value=100.0, value=18.0, key=f"{k}_igst", help="Enter the rate notified for your HSN code.")
        irn = e[2].text_input("IRN (if e-invoicing applies)", key=f"{k}_irn", max_chars=64)
    else:
        tax_rate = st.number_input("VAT rate, % (0 for export outside the GCC)", min_value=0.0, max_value=100.0, value=0.0, key=f"{k}_vat")
    f = st.columns(2)
    bank = f[0].text_area("Bank details", key=f"{k}_bank", max_chars=300, height=80)
    signatory = f[1].text_input("Authorised signatory (name)", key=f"{k}_sign", max_chars=80)

    fmt = lambda v: v.strftime("%d/%m/%Y") if v else ""  # noqa: E731
    inv = {"direction": D, "kind": kind, "seller": seller, "buyer": buyer, "delivery": delivery, "number": number, "date": fmt(date), "supply_date": fmt(supply),
           "payment_date": fmt(paid), "payment_terms": terms, "currency": currency, "local": local, "fx": fx if currency != local else None, "incoterm": incoterm,
           "pol": pol, "pod": pod, "mode": mode, "transport_ref": ref, "packages": packages, "net_wt": net, "gross_wt": gross, "coo_no": coo, "items": items,
           "tax_rate": tax_rate, "supply_type": supply_type, "lut_ref": lut, "irn": irn, "bank": bank, "signatory": signatory}

    places = 3 if currency == "OMR" else 2
    try:
        totals = E.invoice_totals(items, tax_rate, places)
    except ValueError:
        note("A discount is larger than its line value. Correct it to continue.", "bad")
        return
    m = st.columns(3)
    m[0].markdown(kpi("Taxable value", f"{currency} {totals['taxable']:,.{places}f}", "After discount", "navy"), unsafe_allow_html=True)
    m[1].markdown(kpi("IGST" if india else "VAT", f"{currency} {totals['tax']:,.{places}f}", f"{tax_rate:g}%"), unsafe_allow_html=True)
    m[2].markdown(kpi("Total invoice value", f"{currency} {totals['total']:,.{places}f}", "Including tax", "gold"), unsafe_allow_html=True)

    checks = W.checks(inv)
    missing = [n for n, ok in checks if not ok]
    st.write("")
    if kind == "commercial":
        with st.expander(f"Compliance check: {len(checks) - len(missing)} of {len(checks)} particulars complete"):
            table(["Particular", "Status"], [[esc(n), "✅" if ok else "⚠️ Missing or wrong format"] for n, ok in checks])
    label = "Download pro-forma (Word)" if kind == "proforma" else "Download invoice (Word)" if not missing else "Download DRAFT invoice (Word)"
    st.download_button(label, lambda: W.invoice_docx(inv), f"{'proforma' if kind == 'proforma' else 'invoice'}_{W.file_name(number or A['code'])}.docx",
                       "application/vnd.openxmlformats-officedocument.wordprocessingml.document", type="primary", on_click="ignore", key=f"{k}_dl")
    if india:
        note("If e-invoicing under Rule 48(4) applies to you, an invoice is valid only after it is registered on the Invoice Registration Portal (IRN and QR code). "
             "This Word file does not register it.", "info")
    else:
        note("Oman is phasing in e-invoicing (Decision 189/2026): from 1 April 2027 where annual supplies exceed OMR 5 million, and from 1 October 2027 for others. "
             "Once your phase is live, issue through the e-invoicing system; this Word file is not an e-invoice. Invoices are in Arabic; an English invoice needs an Arabic translation on the Tax Authority's request.", "info")
    md('<div class="src">' + " · ".join(
        [link("https://taxinformation.cbic.gov.in/content/html/tax_repository/gst/rules/cgst_rules/active/chapter6/rule46_v1.00.html", "CGST Rule 46 (CBIC)")] if india else
        [link("https://mzv.gov.cz/public/aa/7/49/4259098_2607346_VAT_Regulation_unofficial_english_version.pdf", "Oman VAT Executive Regulations (unofficial English translation)"),
         link("https://mzv.gov.cz/public/63/9e/8d/4173230_2535174_VAT_Law_un_official_English_Published.pdf", "Oman VAT Law (unofficial English translation)")]) + "</div>")


def calculator() -> None:
    if LINE is None:
        note(f"{t(L, 'mixed')}: {t(L, 'line')}?", "info")
        return
    if LINE["category"] == "prohibited":
        note(treatment(LINE), "bad")
        return
    key = f"{D}_{LINE['sno']}"
    n = LINE.get("notif")
    claim, cepa_default = False, LINE["cepa"]
    if n and n["split"]:
        notif_note([LINE])
    if LINE["category"] == "quota":
        cepa_default = LINE["mfn"]
        if n and n["table"] == "III" and n["quota_qty"] != "NIL":
            claim = st.checkbox("I hold a DGFT TRQ authorisation for this quantity: use the in-quota rate", key=f"tax_trq_{key}")
            if claim:
                cepa_default = n["bcd"]
        note(treatment(LINE))
    key += f"_{int(claim)}"
    c = st.columns(3)
    cif = c[0].number_input(t(L, "value"), min_value=0.0, value=10000.0, step=1000.0, key=f"tax_cif_{key}")
    mfn = c[1].number_input("Applied (MFN) duty today, %", min_value=0.0, value=LINE["mfn"], key=f"tax_mfn_{key}",
                            help="Filled from the annex (1 April 2022). Replace with today's rate.")
    cepa = c[2].number_input("CEPA duty to claim, %", min_value=0.0, value=cepa_default, key=f"tax_cepa_{key}",
                             help="India: basic customs duty from Notification 20/2026. Oman: Annex 2B. Blank means enter it from the customs tariff.")
    if mfn is None or cepa is None:
        note("Enter the CEPA rate from the current customs tariff to calculate." if cepa is None else "Enter the applied duty rate. This line has a specific or compound duty.")
        return
    use = min(mfn, cepa)
    if D == E.OM_IN:
        x = st.columns(3)
        cap = n["aidc"] if n and (n["table"] == "II" or claim) else None
        aidc = x[0].number_input("AIDC, % (general rate, if any)", min_value=0.0, value=float(n["aidc"]) if n else 0.0, key=f"tax_aidc_{key}",
                                 help="Prefilled from the notification. The general AIDC rate may be higher: enter it here.")
        aidc_cepa = aidc if cap is None else min(aidc, cap)
        sws = x[1].number_input("Social welfare surcharge, % of basic duty", min_value=0.0, value=10.0, key=f"tax_sws_{key}", help="Section 110, Finance Act 2018. Some goods are exempt.")
        igst = x[2].number_input("IGST, % (rate for your item)", min_value=0.0, value=None, key=f"tax_igst_{key}")
        calc = (lambda r, a: E.landed_india(cif, r, a, sws, igst)) if igst is not None else None
    else:
        aidc = aidc_cepa = 0.0
        vat = st.number_input("Oman VAT, %", min_value=0.0, value=5.0, key=f"tax_vat_{key}", help="Standard rate 5%. Some goods are zero-rated or exempt. Excise is not included.")
        calc = lambda r, a: E.landed_oman(cif, r, vat)  # noqa: E731
    if calc is None:
        note("Enter the IGST rate to see the landed cost.", "info")
        return
    without, with_ = calc(mfn, aidc), calc(use, aidc_cepa)
    table(["", "Without CEPA", "With CEPA"], [[esc(n), f"{without[n]:,.2f}", f"{with_[n]:,.2f}"] for n in without])
    m = st.columns(2)
    m[0].markdown(kpi(t(L, "saving"), f"{E.duty_saving(cif, mfn, use):,.2f}", f"{mfn:g}% to {use:g}% on basic duty", "gold"), unsafe_allow_html=True)
    m[1].markdown(kpi("Landed cost difference", f"{without['Landed cost'] - with_['Landed cost']:,.2f}", "Includes the effect on other levies", "navy"), unsafe_allow_html=True)


with tabs[4]:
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
    else:
        sub_inv, sub_calc = st.tabs(["Commercial invoice", "Duty and tax calculator"])
        with sub_inv:
            invoice_form()
        with sub_calc:
            calculator()


# 6 CEPA Library -----------------------------------------------------
LIBRARY = [
    ("📘", "Agreement", "CEPA: table of contents", "Department of Commerce list of every chapter and annex.", "To find which chapter covers a point.", "CEPA"),
    ("📦", "Goods tariff", "Annex 2A: India's tariff schedule", "What India charges on goods from Oman.", "Importing into India.", "2A"),
    ("📦", "Goods tariff", "Annex 2B: Oman's tariff schedule", "What Oman charges on goods from India.", "Exporting to Oman.", "2B"),
    ("🛡️", "Origin", "Chapter 3: Rules of Origin", "Origin tests, direct shipment, certificate and verification.", "Before claiming the CEPA rate.", "3"),
    ("🛡️", "Origin", "Annex 3B: Product specific rules", "The test for each HS chapter, heading or subheading.", "To know the rule for your code.", "3B"),
    ("🤝", "Services", "Annex 8A: India's services commitments", "Sectors India has opened to Omani suppliers.", "Supplying services into India.", "8A"),
    ("🤝", "Services", "Annex 8B: Oman's services commitments", "Sectors Oman has opened to Indian suppliers.", "Supplying services into Oman.", "8B"),
]


@st.cache_data(show_spinner=False)
def library_schedule(direction: str) -> pd.DataFrame:
    s = E.schedule(direction)
    cats = [E.classify(direction, m)[0] for m in s["modality"]]
    return s[["hs8", "description", "mfn", "modality"]].assign(category=cats)


def open_code(code: str) -> None:
    S.kind, S.code, S.matches, S.message, S.q = "goods", code, [], "", ""
    S.pop(f"top_{S.direction}", None)


with tabs[5]:
    md("#### Official documents")
    cats = list(dict.fromkeys(x[1] for x in LIBRARY))
    want = st.pills("Show", ["All"] + cats, default="All", key="lib_cat", label_visibility="collapsed") or "All"
    cards = [x for x in LIBRARY if want in ("All", x[1])]
    for row in range(0, len(cards), 3):
        for col, (icon, cat, title, what, when, key) in zip(st.columns(3), cards[row:row + 3]):
            with col.container(border=True, key=f"libcard_{key}"):
                md(f'<div style="font-size:1.6rem">{icon}</div><b>{esc(title)}</b><div class="src">{esc(what)}<br><i>Use it: {esc(when)}</i></div>')
                st.link_button(t(L, "open_doc"), E.URL[key], width="stretch")

    md(f"#### Tariff explorer: {'Oman' if D == E.IN_OM else 'India'}'s schedule")
    sch = library_schedule(D)
    zero = int((sch["category"] == "free").sum())
    k = st.columns(4)
    for col, label, value, cls in zip(k, ["Tariff lines", t(L, "free"), t(L, "none"), "Other treatment"],
                                      [len(sch), zero, int((sch["category"] == "none").sum()), int((~sch["category"].isin(["free", "none"])).sum())],
                                      ["navy", "gold", "", "navy"]):
        col.markdown(kpi(label, f"{value:,}", "", cls), unsafe_allow_html=True)
    st.write("")
    query = st.text_input("Search by HS code or words in the description", key="lib_hs", max_chars=40).strip().lower()
    present = [c for c in ("free", "phased", "reduce", "quota", "none", "prohibited", "check") if (sch["category"] == c).any()]
    treat = st.pills("Treatment", present, format_func=lambda c: t(L, c), selection_mode="multi", key=f"lib_treat_{D}")
    hit = sch
    if query:
        if E.is_code(query) or query.isdigit():
            hit = hit[hit["hs8"].str.startswith(E.digits(query))]
        else:
            for word in query.split():
                hit = hit[hit["description"].str.contains(rf"(?<![a-z0-9]){re.escape(word)}", case=False, regex=True)]
    if treat:
        hit = hit[hit["category"].isin(treat)]
    if query or treat:
        st.caption(f"{len(hit):,} lines" + (" (first 500 shown)" if len(hit) > 500 else "") + ". Click a row to see the detail.")
        shown = hit.head(500).reset_index(drop=True)
        view = shown.assign(category=shown["category"].map(lambda c: t(L, c)))
        picked = st.dataframe(view.rename(columns={"hs8": "HS code", "description": "Description", "mfn": "Basic rate", "modality": "Annex wording", "category": "Treatment"}),
                              hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row", key=f"lib_table_{D}")
        rows_sel = picked.selection.rows if picked else []
        if rows_sel and rows_sel[0] < len(shown):
            r = shown.iloc[rows_sel[0]]
            orule = E.origin_rule(r["hs8"])
            md(f'<div class="card"><h3>{badge(r["category"])} {esc(t(L, "hs"))} {esc(r["hs8"])}</h3>{esc(r["description"])}'
               f'<div class="src">{esc(t(L, "mfn"))}: {esc(rate(r["mfn"]))} · Annex: {esc(r["modality"])} · {esc(t(L, "origin_rule"))}: {esc(orule["rule"] or "-")}</div>'
               + "".join(f"<div>• {esc(w)}</div>" for w in rule_words(orule["rule"])) + "</div>")
            st.button("Check this code (result, documents, eligibility, invoice)", on_click=open_code, args=(r["hs8"],), type="primary", key="lib_open")
    else:
        note("Type a code (for example 2710) or a word (for example rice), or choose a treatment, to list tariff lines.", "info")

    md("#### Origin rule finder")
    rc = E.digits(st.text_input("HS code (at least 2 digits)", key="lib_rule", max_chars=8))
    if len(rc) >= 2:
        orule = E.origin_rule(rc)
        md(f'<div class="summary"><div class="t">{esc(orule["level"])} {esc(orule["matched"])}</div><b>{esc(orule["rule"] or "-")}</b>'
           + "".join(f"<div>• {esc(w)}</div>" for w in rule_words(orule["rule"]))
           + (f'<div class="src">{esc(orule["note"])}</div>' if orule["note"] else "") + "</div>")

# 7 Sources and help -------------------------------------------------
with tabs[6]:
    md("#### How to use\n1. Choose the direction and goods or services.\n2. Pick from the Top 100, or type an HS code or product name.\n"
       "3. Read the result and documents; download the Word templates.\n4. Check eligibility step by step, then prepare the invoice under Tax and invoicing.")
    md("#### Guardrails")
    table(["Rule", "How it works"], [["Rates and eligibility", "Only from fixed tables and rules in code. AI cannot change them."],
                                     ["AI search", "Turns your words into English product words. Codes come only from the schedules."],
                                     ["Unknown code", "No rate is shown."], ["Templates and invoices", "Working drafts. Official forms come from the issuing authority."],
                                     ["AI search status", "Gemini key is set" if ai.get_key() else "No Gemini key set: only tariff words match"],
                                     ["Privacy", "The app does not save what you type. If AI is on, your search words go to Google Gemini: do not enter client or confidential data."]])
    md("#### Data and limits")
    table(["Data", "Basis"], [["Oman tariff (7,872 lines)", "Annex 2B as uploaded; basic rate as on 1 April 2022"], ["India tariff (12,556 lines)", "Annex 2A; basic rate as on 1 April 2022"],
                              ["Top 100 India to Oman", "File supplied by the user, report dated 15/12/2026"], ["Top 100 Oman to India", "Carried over from the current app; not re-checked"],
                              ["Indian CEPA rates", f"{E.NOTIF}, Tables I to III, as gazetted; later amendments not checked"],
                              ["Staged rates (Oman)", "Annex 2B gives the period, not the rate for each year"],
                              ["Oman VAT invoice rules", "Unofficial English translation; the Arabic text prevails"],
                              ["Hindi and Arabic", "To be checked by a native speaker"], ["Data checked", E.AS_OF]])
    note("For a binding answer, ask the customs authority for an advance ruling.", "info")

md(f'<div class="disc">{esc(t(L, "disclaimer"))}</div>')
