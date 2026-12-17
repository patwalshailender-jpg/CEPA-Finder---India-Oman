"""Look and feel (Option A). Pure presentation: no data, no logic."""
C = dict(ink="#0C2430", sea="#08303C", teal="#0E7C86", green="#0B7A4B", gold="#E9C36A", bg="#F4F7F7", line="#DCE5E6", muted="#4C626B", tint="#E8F5EE")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600&family=IBM+Plex+Sans+Devanagari:wght@400;500;600&display=swap');
:root { --ink:#0C2430; --sea:#08303C; --teal:#0E7C86; --green:#0B7A4B; --gold:#E9C36A; --bg:#F4F7F7; --line:#DCE5E6; --muted:#4C626B; --tint:#E8F5EE;
        --font:'IBM Plex Sans','IBM Plex Sans Arabic','IBM Plex Sans Devanagari',system-ui,sans-serif; }
html, body, .stApp, .stApp button, .stApp input, .stApp textarea, .stApp select, [data-baseweb="popover"] { font-family:var(--font); }
.stApp { background:var(--bg); color:var(--ink); font-variant-numeric:tabular-nums; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility:hidden; height:0; }
[data-testid="stHeaderActionElements"] { display:none; }
.block-container { padding:0 2rem 3rem 2rem !important; max-width:1184px !important; }
.stApp h4 { font-size:1.3rem; font-weight:600; letter-spacing:-.01em; padding:.4rem 0 0 0; }
.stApp a { color:var(--teal); }

/* blocks of our own HTML keep the normal spacing below them */
[data-testid="stMarkdownContainer"]:has(> div:last-child), [data-testid="stMarkdownContainer"]:has(> div:last-child) { margin-bottom:0; }

/* full-width bands */
.st-key-appbar, .hero { box-shadow:0 0 0 100vmax var(--band); clip-path:inset(0 -100vmax); background:var(--band); }
.st-key-appbar { --band:#fff; padding:10px 0; }
.hero { --band:var(--sea); color:#fff; padding:40px 0 90px 0; margin-top:-1rem; }
.brand { display:flex; align-items:center; gap:12px; line-height:1.25; }
.brand .name { font-weight:600; font-size:1.06rem; } .brand .name b { color:var(--teal); font-weight:600; }
.brand .sub { color:var(--muted); font-size:.76rem; }
.brand svg { width:36px; height:36px; flex:none; }
.inforce { display:flex; align-items:center; justify-content:flex-end; gap:8px; color:var(--muted); font-size:.82rem; }
.inforce i, .hero .only-phone i { width:8px; height:8px; border-radius:4px; background:var(--green); flex:none; }
.hero .row { display:flex; flex-wrap:wrap; gap:40px; justify-content:space-between; align-items:center; }
.hero .words { flex:1 1 520px; min-width:0; }
.hero h1 { color:#fff !important; font-size:2.25rem !important; line-height:1.2 !important; font-weight:600 !important; margin:0 !important; padding:0 !important; letter-spacing:-.01em; text-wrap:balance; }
.hero p { margin:12px 0 0 0; font-size:1rem; color:#C9DDE0; max-width:600px; }
.hero .meta { margin-top:18px; font-size:.82rem; color:#A9C6CB; display:flex; flex-wrap:wrap; gap:24px; }
.hero .corridor { flex:0 1 380px; min-width:240px; display:flex; align-items:center; gap:14px; }
.hero .corridor > div { display:flex; flex-direction:column; align-items:center; gap:6px; font-size:.9rem; }
.hero .corridor > svg { flex:1; min-width:0; height:60px; }
.hero .only-phone { display:none; }
.flags { display:inline-flex; align-items:center; gap:8px; }
.flag { display:block; border-radius:3px; box-shadow:0 1px 3px rgba(12,36,48,.25); }

/* search panel */
.st-key-cmdbar { background:#fff; border:1px solid var(--line); border-radius:14px; padding:22px 24px 24px 24px; box-shadow:0 18px 40px rgba(8,48,60,.14); margin-top:-82px; position:relative; z-index:2; }
.st-key-cmdbar label p, .st-key-cmdbar [data-testid="stWidgetLabel"] p { font-size:.82rem; color:var(--muted); }
.st-key-cmdbar [data-testid="stRadio"] [role="radiogroup"] { display:inline-flex; flex-wrap:wrap; gap:2px; padding:3px; background:#EAF0F1; border-radius:10px; width:fit-content; }
.st-key-cmdbar [data-testid="stRadio"] [role="radiogroup"] label { margin:0; padding:9px 16px; border-radius:7px; min-height:42px; align-items:center; cursor:pointer; }
.st-key-cmdbar [data-testid="stRadio"] [role="radiogroup"] label > div > div:first-child:not([data-testid="stMarkdownContainer"]) { display:none; }
.st-key-cmdbar [data-testid="stRadio"] [role="radiogroup"] label > div > [data-testid="stMarkdownContainer"] { margin:0; }
.st-key-cmdbar [data-testid="stRadio"] [role="radiogroup"] label p { color:var(--muted); font-size:.9rem; }
.st-key-cmdbar [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) { background:#fff; box-shadow:0 1px 3px rgba(8,48,60,.18); }
.st-key-cmdbar [data-testid="stRadio"] [role="radiogroup"] label:has(input:checked) p { color:var(--ink); font-weight:600; }
.st-key-cmdbar [data-testid="stSelectbox"] div[data-baseweb="select"] > div { min-height:52px; border-radius:10px !important; }
.st-key-cmdbar [data-testid="stTextInputRootElement"] { height:54px; border:2px solid var(--teal); border-radius:10px !important; background:#fff; }
.st-key-cmdbar [data-testid="stTextInput"] input { font-size:1.05rem; background:#fff !important; }

/* result card */
.result { background:#fff; border:1px solid var(--line); border-radius:14px; overflow:hidden; margin-top:6px; }
.result .top { display:flex; flex-wrap:wrap; }
.result .main { flex:1 1 560px; min-width:0; padding:24px; display:flex; flex-direction:column; gap:14px; }
.result .way { display:flex; align-items:center; gap:10px; color:var(--muted); font-size:.9rem; flex-wrap:wrap; }
.result h2 { margin:0 !important; padding:0 !important; font-size:1.35rem !important; line-height:1.35 !important; font-weight:600 !important; }
.result .ladder { display:flex; flex-wrap:wrap; gap:2px; }
.result .ladder div { flex:1 1 100px; padding:9px 14px; background:#EEF3F4; }
.result .ladder div:first-child { border-start-start-radius:8px; border-end-start-radius:8px; }
.result .ladder div:last-child { border-start-end-radius:8px; border-end-end-radius:8px; background:var(--sea); color:#fff; }
.result .ladder span { display:block; font-size:.75rem; color:var(--muted); } .result .ladder div:last-child span { color:#BFD8DC; }
.result .ladder b { font-size:1.06rem; font-weight:600; }
.result .treat { font-size:.9rem; } .result .match { font-size:.82rem; color:var(--muted); }
.result .rate { flex:1 1 300px; padding:24px 28px; display:flex; flex-direction:column; justify-content:center; gap:4px; background:var(--tint); --tone:var(--green); }
.result .rate.a { background:#FFF6E0; --tone:#8A5B00; } .result .rate.s { background:#EEF1F3; --tone:#3D525B; } .result .rate.r { background:#FDECEC; --tone:#A61B1B; }
.result .rate .line { display:flex; justify-content:space-between; align-items:baseline; gap:12px; flex-wrap:wrap; }
.result .rate .k { color:var(--muted); } .result .rate .was { font-size:1.25rem; color:var(--muted); }
.result .rate .now { font-weight:600; color:var(--tone); line-height:1.1; text-align:end; margin-inline-start:auto; }
.result .rate .now.xl { font-size:4.6rem; letter-spacing:-.02em; } .result .rate .now.l { font-size:2.4rem; } .result .rate .now.m { font-size:1.35rem; }
.result .rate .status { display:flex; align-items:center; gap:8px; color:var(--tone); font-weight:600; margin-top:6px; }
.result .facts { display:flex; flex-wrap:wrap; border-top:1px solid var(--line); }
.result .facts div { flex:1 1 200px; padding:13px 24px; border-inline-end:1px solid var(--line); } .result .facts div:last-child { border-inline-end:0; }
.result .facts span { color:var(--muted); margin-inline-end:8px; } .result .facts strong { font-weight:600; }
.result .code-box { background:var(--sea); color:#fff; border-radius:8px; padding:9px 18px; } .result .code-box span { display:block; font-size:.75rem; color:#BFD8DC; } .result .code-box b { font-size:1.06rem; }
.result .svc { display:flex; flex-wrap:wrap; gap:20px; justify-content:space-between; align-items:center; } .result .svc h2 { flex:1 1 420px; }

/* tabs */
.stTabs [role="tablist"] { gap:26px; border-bottom:1px solid var(--line); overflow-x:auto; flex-wrap:nowrap; scrollbar-width:none; }
.stTabs [data-testid="stTab"] { height:48px; padding:0 2px !important; background:transparent; white-space:nowrap; flex:0 0 auto; }
.stTabs [data-testid="stTab"] p { font-size:.9rem; color:var(--muted); }
.stTabs [data-testid="stTab"][aria-selected="true"] p { color:var(--ink); font-weight:600; }
.st-key-subtabs .stTabs [role="tablist"] { display:inline-flex; gap:2px; padding:3px; background:#EAF0F1; border:0; border-radius:10px; width:fit-content; max-width:100%; }
.st-key-subtabs .stTabs [data-testid="stTab"] { height:42px; padding:0 18px !important; border-radius:7px; }
.st-key-subtabs .stTabs [data-testid="stTab"][aria-selected="true"] { background:#fff; box-shadow:0 1px 3px rgba(8,48,60,.18); }
.st-key-subtabs [data-testid="stTab"] > div:not([data-testid="stMarkdownContainer"]) { display:none; }

/* figures */
.strip { display:flex; flex-wrap:wrap; gap:1px; background:var(--line); border:1px solid var(--line); border-radius:12px; overflow:hidden; margin:2px 0; }
.kpi { flex:1 1 200px; min-width:0; background:#fff; padding:16px 22px; }
.kpi .l { color:var(--muted); font-size:.82rem; } .kpi .v { font-size:1.75rem; font-weight:600; line-height:1.4; overflow-wrap:anywhere; }
.kpi .s { color:var(--muted); font-size:.76rem; } .kpi.gold .v { color:var(--green); } .kpi.text .v { font-size:1.15rem; line-height:1.35; margin:6px 0; }
.share { display:flex; height:8px; border-radius:4px; overflow:hidden; background:#EAF0F1; margin:2px 0 6px 0; } .share i { display:block; height:8px; }
.toplist { background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; }
.toplist h3 { margin:0 !important; padding:16px 20px 12px 20px !important; font-size:1rem !important; font-weight:600 !important; }
.toplist .r { display:grid; grid-template-columns:28px minmax(0,1.5fr) minmax(0,1fr) 76px; gap:16px; align-items:center; padding:9px 20px; border-top:1px solid #EDF2F2; }
.toplist .n { color:var(--muted); } .toplist .nm { min-width:0; } .toplist .nm div { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; } .toplist .nm small { color:var(--muted); font-size:.76rem; }
.toplist .bar { height:8px; background:#EAF0F1; border-radius:4px; } .toplist .bar i { display:block; height:8px; border-radius:4px; background:var(--teal); }
.toplist .v { text-align:end; font-weight:600; }

/* notes, tables, sources */
.note { display:flex; gap:10px; background:#FFF6E0; color:#4A3600; border-radius:10px; padding:12px 16px; margin:2px 0; font-size:.9rem; }
.note.info { background:#E6F2F3; color:var(--sea); } .note.good { background:var(--tint); color:#07452C; } .note.bad { background:#FDECEC; color:#7F1D1D; }
.note:before { content:"i"; flex:none; width:18px; height:18px; border-radius:50%; border:1.5px solid currentColor; display:flex; align-items:center; justify-content:center; font-size:.72rem; font-weight:700; margin-top:2px; }
.note.bad:before { content:"!"; } .note.good:before { content:"\\2713"; }
.wrap { overflow-x:auto; }
.tbl { width:100%; border-collapse:separate; border-spacing:0; background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; font-size:.88rem; margin:2px 0 6px 0; }
.tbl th { background:#EEF3F4; color:var(--muted); font-weight:500; text-align:start; padding:11px 14px; }
.tbl td { padding:11px 14px; border-top:1px solid #EDF2F2; vertical-align:top; }
.src { color:var(--muted); font-size:.8rem; margin-top:4px; }
.summary { background:#EEF7F8; border-radius:12px; padding:16px 20px; line-height:1.6; } .summary .t { font-size:.8rem; color:var(--muted); }
.card { background:#fff; border:1px solid var(--line); border-radius:12px; padding:18px 22px; } .card h3 { margin:0 0 4px 0; font-size:1.15rem; }
.badge { display:inline-block; padding:3px 10px; border-radius:6px; font-size:.76rem; font-weight:600; color:#fff; margin-inline-end:8px; }
span.tag { display:inline-block; border-radius:5px; padding:1px 8px; font-size:.72rem; font-weight:600; white-space:nowrap; } span.tag.c { background:#FFF4DC; color:#7A5200; }

/* documents */
.stage { display:flex; align-items:center; gap:10px; padding-bottom:10px; border-bottom:3px solid var(--sea); }
.stage i { width:26px; height:26px; border-radius:13px; background:var(--sea); color:#fff; display:flex; align-items:center; justify-content:center; font-style:normal; font-size:.82rem; font-weight:600; flex:none; }
.stage b { font-size:1rem; font-weight:600; } .stage em { margin-inline-start:auto; font-style:normal; color:var(--muted); }
.doc b { display:inline; font-weight:600; line-height:1.4; font-size:.92rem; } .doc .by, .doc .why { color:var(--muted); font-size:.76rem; margin-top:4px; }
[class*="st-key-doc_"], [class*="st-key-party_"], [class*="st-key-panel_"], .st-key-invsum, .st-key-liblist { background:#fff; border:1px solid var(--line) !important; border-radius:12px !important; }
[class*="st-key-doc_"] [data-testid="stLinkButton"] a { border:0; background:transparent; padding-inline:4px; justify-content:flex-start; color:var(--teal); }
[class*="st-key-doc_"] [data-testid="stDownloadButton"] button { border:0; background:#EEF5F6; color:var(--sea); }

/* eligibility */
.qhead { display:flex; gap:14px; align-items:center; } .qhead i { width:32px; height:32px; border-radius:16px; border:2px solid var(--teal); color:var(--teal); display:flex; align-items:center; justify-content:center; font-style:normal; font-weight:600; flex:none; }
.qhead b { font-size:1.06rem; font-weight:600; }
[class*="st-key-step_ok"] .qhead i { background:var(--teal); color:#fff; } [class*="st-key-step_no"] .qhead i { background:#A61B1B; border-color:#A61B1B; color:#fff; }
[class*="st-key-step_"] [data-testid="stRadio"] [role="radiogroup"] { gap:8px; width:100%; align-items:stretch; }
[class*="st-key-step_"] [data-testid="stRadio"] [role="radiogroup"] > * { width:100%; margin:0; padding:12px 16px; background:#fff; border:1px solid var(--line); border-radius:10px; }
[class*="st-key-step_"] [data-testid="stRadio"] [role="radiogroup"] > *:has(input:checked) { border-color:var(--teal); box-shadow:inset 0 0 0 1px var(--teal); background:#EEF7F8; }
[class*="st-key-step_"] [data-testid="stRadio"] [role="radiogroup"] label { width:100%; margin:0; cursor:pointer; }
[class*="st-key-step_"] [data-testid="stRadioCaption"] p { margin:0; }
[class*="st-key-step_"] [data-testid="stElementContainer"], [class*="st-key-step_"] [data-testid="stRadio"] { width:100% !important; }
.rulebox { background:var(--sea); color:#fff; border-radius:12px; padding:18px 22px; } .rulebox span { display:block; font-size:.82rem; color:#BFD8DC; } .rulebox b { font-size:1.6rem; font-weight:600; }
.waiting { border:2px dashed #B9CBCF; border-radius:10px; padding:20px; text-align:center; color:var(--muted); }
.verdict { border-radius:12px; padding:16px 20px; border:2px solid; background:#fff; } .verdict h3 { margin:0 0 6px 0 !important; padding:0 !important; font-size:1.2rem !important; } .verdict ul { margin:6px 0; }
.verdict.pass { background:var(--tint); border-color:var(--green); } .verdict.fail { background:#FDECEC; border-color:#A61B1B; } .verdict.incomplete { border-color:#94A3B8; } .verdict.manual { background:#FFF6E0; border-color:#B45309; }

/* library */
.st-key-liblist { padding:4px 18px; }
[class*="st-key-libcard_"] { border-bottom:1px solid #EDF2F2; padding:10px 0; }
.st-key-libcard_8B { border-bottom:0; }
.libico { width:40px; height:40px; border-radius:10px; background:#E6F2F3; display:flex; align-items:center; justify-content:center; }
.libtext b { display:block; font-weight:600; font-size:.92rem; } .libtext span, .libuse { color:var(--muted); font-size:.82rem; }

/* how to use */
.howto { display:flex; flex-wrap:wrap; gap:12px; } .howto div { flex:1 1 200px; background:#fff; border:1px solid var(--line); border-top:3px solid var(--teal); border-radius:12px; padding:16px 18px; }
.howto b { display:block; font-size:1.5rem; color:var(--teal); font-weight:600; }

/* invoice summary */
.sum div { display:flex; justify-content:space-between; gap:10px; padding:10px 0; border-bottom:1px solid #EDF2F2; flex-wrap:wrap; } .sum span small { display:block; color:var(--muted); font-size:.74rem; }
.sum b { font-weight:600; } .sum div:last-child b { font-size:1.35rem; }
[data-testid="stColumn"]:has(> div > .st-key-invsum), [data-testid="stColumn"]:has(.st-key-invsum) { position:sticky; top:12px; align-self:flex-start; }

/* controls */
.stButton>button, .stDownloadButton>button, .stLinkButton>a { border-radius:8px; font-weight:500; min-height:40px; }
.stButton>button[kind="primary"], .stDownloadButton>button[kind="primary"] { background:var(--teal); border-color:var(--teal); color:#fff; font-weight:600; }
.stButton>button[kind="primary"] p, .stDownloadButton>button[kind="primary"] p { color:#fff; }
div[data-baseweb="select"]>div, .stTextInput input, .stNumberInput input, .stTextArea textarea, .stDateInput input { background:#fff; }
[data-testid="stExpander"] details { background:#fff; border:1px solid var(--line); border-radius:10px; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
button:focus-visible, [role="tab"]:focus-visible, a:focus-visible { outline:3px solid rgba(233,195,106,.85) !important; outline-offset:2px; }
.disc { border-top:1px solid var(--line); margin-top:18px; padding-top:18px; color:var(--muted); font-size:.82rem; }

@media (max-width:700px) {
  .block-container { padding:0 1rem 2rem 1rem !important; }
  .st-key-appbar [data-testid="stHorizontalBlock"] { flex-wrap:nowrap; }
  .st-key-appbar [data-testid="stColumn"] { min-width:0 !important; }
  .st-key-appbar [data-testid="stColumn"]:nth-child(2), .brand .sub { display:none; }
  .st-key-appbar [data-testid="stColumn"]:nth-child(1) { flex:1 1 auto !important; } .st-key-appbar [data-testid="stColumn"]:nth-child(3) { flex:0 0 106px !important; }
  .hero { padding:24px 0 64px 0; } .hero h1 { font-size:1.5rem !important; }
  .hero p, .hero .corridor, .hero .meta { display:none; } .hero .only-phone { display:flex; align-items:center; gap:8px; margin-top:10px; font-size:.8rem; color:#C9DDE0; }
  .st-key-cmdbar { padding:16px; margin-top:-72px; }
  .brand { gap:8px; } .brand .name { font-size:.9rem; } .brand svg { width:30px; height:30px; }
  .result .ladder { flex-wrap:nowrap; } .result .ladder div { flex:1 1 auto; min-width:0; padding:8px; } .result .ladder b { font-size:.9rem; } .result .ladder span { font-size:.68rem; }
  .result .facts div { flex-basis:100%; border-inline-end:0; border-bottom:1px solid #EDF2F2; padding:11px 16px; } .result .facts div:last-child { border-bottom:0; }
  .st-key-lib_cat [role="radiogroup"], .st-key-lib_cat [data-testid="stButtonGroup"] > div { flex-wrap:wrap; }
  .result .main, .result .rate { padding:16px; } .result .rate .now.xl { font-size:3.4rem; }
  .toplist .r { grid-template-columns:22px minmax(0,1fr) 62px; gap:10px; padding:9px 12px; } .toplist .bar { display:none; }
}
@media (prefers-reduced-motion:reduce) { * { animation:none !important; transition:none !important; } }
</style>
"""
RTL_CSS = ("<style>.stApp, [data-testid='stAppViewContainer'] {direction:rtl;} .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp li {text-align:right;} "
           ".inforce{justify-content:flex-start;} .hero .corridor > svg{transform:scaleX(-1);} .stApp [data-testid='stSelectbox'] input{direction:ltr;text-align:left;} "
           ".note[dir='ltr'], .note[dir='ltr'] p{text-align:left;}</style>")

LOGO = """<svg width="46" height="46" viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="CEPA Finder"><defs><linearGradient id="lg" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#12325C"/><stop offset="1" stop-color="#0B1F3A"/></linearGradient></defs>
<path d="M24 2.5 42 8.6v14.2c0 11-7.6 18.8-18 22.7C13.6 41.6 6 33.8 6 22.8V8.6z" fill="url(#lg)" stroke="#C9A227" stroke-width="1.7" stroke-linejoin="round"/>
<circle cx="24" cy="11.5" r="2.1" fill="#C9A227"/><path d="M24 13.6V34" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
<path d="M11.5 17.2h25" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>
<path d="M13 17.5 8.6 27.2M13 17.5l4.4 9.7M35 17.5l-4.4 9.7M35 17.5l4.4 9.7" stroke="#fff" stroke-opacity=".75" stroke-width="1.1" stroke-linecap="round"/>
<path d="M7.6 27.2h10.8c-.3 3.4-2.6 5.2-5.4 5.2s-5.1-1.8-5.4-5.2z" fill="#C9A227"/><path d="M29.6 27.2h10.8c-.3 3.4-2.6 5.2-5.4 5.2s-5.1-1.8-5.4-5.2z" fill="#C9A227"/>
<path d="M17.5 36.2h13" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/></svg>"""
