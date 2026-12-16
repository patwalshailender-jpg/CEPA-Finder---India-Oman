"""Look and feel, copied from the current CEPA Finder so the new app matches it."""
# ----------------------------------------------------------------------------- design system
C = dict(navy="#0B1F3A", navy2="#12325C", teal="#0E7C86", teal_l="#E6F4F5", gold="#C9A227", bg="#F4F6FA", ink="#0F172A", muted="#64748B",
         line="#E2E8F0", ok="#15803D", warn="#B45309", bad="#B91C1C", slate="#475569")
CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Arabic:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&display=swap');
:root {{ --navy:{C['navy']}; --navy2:{C['navy2']}; --teal:{C['teal']}; --tealL:{C['teal_l']}; --gold:{C['gold']}; --bg:{C['bg']}; --ink:{C['ink']};
        --muted:{C['muted']}; --line:{C['line']}; --ok:{C['ok']}; --warn:{C['warn']}; --bad:{C['bad']}; }}
html, body, [class*="css"], .stApp {{ font-family:'Inter','Noto Sans Arabic','Noto Sans Devanagari',system-ui,sans-serif; color:var(--ink); }}
.stApp {{ background:
    radial-gradient(1100px 520px at 92% -8%, rgba(14,124,134,.13), transparent 62%),
    radial-gradient(900px 480px at -8% 4%, rgba(18,50,92,.11), transparent 60%),
    linear-gradient(180deg,#F8FAFD 0%,#EDF1F7 55%,#E8EEF5 100%); background-attachment:fixed; }}
.stApp:before {{ content:""; position:fixed; left:0; right:0; top:0; height:5px; z-index:99; background:linear-gradient(90deg,#0B1F3A,#0E7C86 55%,#C9A227); }}
.st-key-cmdbar {{ background:rgba(255,255,255,.92); border:1px solid var(--line); border-radius:20px; padding:14px 18px 8px 18px; box-shadow:0 10px 30px rgba(11,31,58,.08); backdrop-filter:blur(6px); margin-bottom:10px; }}
.st-key-cmdbar [data-testid="stExpander"] {{ border:none; background:transparent; }}
.selbar {{ display:flex; flex-wrap:wrap; align-items:center; gap:14px; background:#fff; border:1px solid var(--line); border-left:6px solid var(--teal); border-radius:16px; padding:12px 18px; margin:6px 0 14px 0; box-shadow:0 6px 18px rgba(11,31,58,.06); animation:fadeUp .35s ease both; }}
.selbar .k {{ font-size:.7rem; text-transform:uppercase; letter-spacing:.09em; color:var(--muted); font-weight:700; }}
.selbar .big {{ font-weight:800; font-size:1.05rem; letter-spacing:-.01em; }}
.selbar .sep {{ width:1px; align-self:stretch; background:var(--line); }}
.basket {{ display:flex; flex-wrap:wrap; align-items:center; gap:8px; margin:0 0 8px 2px; }}
.basket .k {{ font-size:.72rem; text-transform:uppercase; letter-spacing:.09em; color:var(--muted); font-weight:700; margin-right:6px; }}
.bchip {{ background:#fff; border:1px solid var(--line); border-radius:999px; padding:4px 12px; font-size:.82rem; color:#334155; }}
.bchip.on {{ background:var(--navy); color:#fff; border-color:var(--navy); }}
#MainMenu, footer, header[data-testid="stHeader"] {{ visibility:hidden; height:0; }}
.block-container {{ padding-top:.9rem; padding-bottom:3rem; max-width:1240px; }}
@keyframes fadeUp {{ from {{ opacity:0; transform:translateY(8px); }} to {{ opacity:1; transform:none; }} }}
@keyframes glow {{ 0%,100% {{ opacity:.55; }} 50% {{ opacity:.9; }} }}
.brandbar {{ display:flex; align-items:center; gap:12px; padding:4px 2px 10px 2px; }}
.brandbar .name {{ font-weight:800; font-size:1.25rem; letter-spacing:-.02em; color:var(--navy); }}
.brandbar .sub {{ color:var(--muted); font-size:.82rem; margin-top:-2px; }}
.hero {{ background:linear-gradient(120deg,#0B1F3A 0%,#12325C 48%,#0E7C86 100%); color:#fff; border-radius:24px; padding:28px 34px; position:relative; overflow:hidden;
        box-shadow:0 18px 40px rgba(11,31,58,.22); margin-bottom:16px; animation:fadeUp .5s ease both; }}
.hero:before {{ content:""; position:absolute; right:-80px; top:-90px; width:320px; height:320px; border-radius:50%;
        background:radial-gradient(circle at 35% 35%, rgba(201,162,39,.65), rgba(201,162,39,0) 68%); animation:glow 6s ease-in-out infinite; }}
.hero:after {{ content:""; position:absolute; left:-60px; bottom:-120px; width:380px; height:380px; border-radius:50%; background:radial-gradient(circle, rgba(14,124,134,.55), rgba(14,124,134,0) 70%); }}
.hero h1 {{ font-size:2.15rem; margin:0 0 6px 0; letter-spacing:-.03em; font-weight:800; color:#fff; position:relative; z-index:1; }}
.hero p {{ margin:0; font-size:1.04rem; opacity:.92; max-width:780px; position:relative; z-index:1; }}
.chips {{ margin-top:16px; display:flex; flex-wrap:wrap; gap:8px; position:relative; z-index:1; }}
.chip {{ background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.26); padding:5px 13px; border-radius:999px; font-size:.8rem; backdrop-filter:blur(4px); }}
.panel {{ background:#fff; border:1px solid var(--line); border-radius:20px; padding:16px 18px 6px 18px; box-shadow:0 6px 22px rgba(15,23,42,.06); margin-bottom:12px; }}
.card {{ background:#fff; border:1px solid var(--line); border-radius:20px; padding:20px 24px; box-shadow:0 4px 16px rgba(15,23,42,.05); margin-bottom:14px; animation:fadeUp .45s ease both; }}
.card:hover {{ box-shadow:0 10px 28px rgba(15,23,42,.09); }}
.card h3 {{ margin:0 0 4px 0; font-size:1.3rem; letter-spacing:-.02em; }}
.card .hs {{ color:var(--muted); font-weight:500; }}
.kpi {{ background:#fff; border:1px solid var(--line); border-top:4px solid var(--teal); border-radius:16px; padding:14px 16px; height:100%; animation:fadeUp .5s ease both; }}
.kpi.gold {{ border-top-color:var(--gold); }} .kpi.navy {{ border-top-color:var(--navy); }}
.kpi .l {{ color:var(--muted); font-size:.74rem; text-transform:uppercase; letter-spacing:.08em; font-weight:600; }}
.kpi .v {{ font-size:1.55rem; font-weight:800; margin-top:4px; letter-spacing:-.02em; line-height:1.15; }}
.kpi .s {{ color:var(--muted); font-size:.82rem; margin-top:4px; }}
.badge {{ display:inline-block; padding:4px 12px; border-radius:999px; font-size:.76rem; font-weight:700; color:#fff; margin-right:6px; letter-spacing:.02em; }}
.note {{ border-left:4px solid var(--gold); background:#FFFBEB; padding:10px 14px; border-radius:10px; margin:8px 0; font-size:.92rem; }}
.note.bad {{ border-color:var(--bad); background:#FEF2F2; }} .note.good {{ border-color:var(--ok); background:#F0FDF4; }} .note.info {{ border-color:var(--teal); background:var(--tealL); }}
.summary {{ background:linear-gradient(180deg,#F3FAFB,#fff); border:1px solid #CDE7EA; border-radius:16px; padding:16px 20px; margin:10px 0 6px 0; font-size:1.02rem; line-height:1.6; }}
.summary .t {{ font-size:.74rem; text-transform:uppercase; letter-spacing:.08em; color:var(--teal); font-weight:700; margin-bottom:4px; }}
.src {{ color:var(--muted); font-size:.8rem; margin-top:8px; }}
.disc {{ text-align:center; color:var(--muted); font-size:.8rem; margin-top:26px; }}
.stepper {{ display:flex; gap:8px; margin:6px 0 14px 0; flex-wrap:wrap; }}
.step {{ flex:1; min-width:120px; background:#fff; border:1px solid var(--line); border-radius:14px; padding:10px 14px; display:flex; align-items:center; gap:10px; font-weight:600; color:var(--muted); }}
.step .n {{ width:26px; height:26px; border-radius:50%; background:#E2E8F0; color:#475569; display:flex; align-items:center; justify-content:center; font-size:.8rem; font-weight:700; }}
.step.on {{ color:var(--navy); border-color:var(--teal); box-shadow:0 4px 12px rgba(14,124,134,.15); }} .step.on .n {{ background:var(--teal); color:#fff; }}
.guide {{ background:#fff; border:1px solid var(--line); border-radius:18px; padding:16px 18px; height:100%; margin-bottom:12px; animation:fadeUp .45s ease both; }}
.guide .r {{ display:inline-block; background:var(--tealL); color:var(--teal); border-radius:8px; padding:2px 9px; font-size:.74rem; font-weight:700; margin-bottom:6px; }}
.guide h4 {{ margin:0 0 6px 0; font-size:1.02rem; }} .guide p {{ margin:0 0 10px 0; color:#334155; font-size:.92rem; line-height:1.5; }}
.stTabs [role="tablist"] {{ gap:6px; background:#fff; border:1px solid var(--line); border-radius:16px; padding:6px; flex-wrap:wrap; box-shadow:0 6px 18px rgba(11,31,58,.06); }}
.stTabs [data-testid="stTab"] {{ border-radius:11px; padding:10px 16px !important; height:auto; font-weight:600; color:#334155; }}
.stTabs [data-testid="stTab"]:hover {{ background:#EEF4F7; }}
.stTabs [data-testid="stTab"][aria-selected="true"] {{ background:linear-gradient(120deg,var(--navy),var(--navy2)); color:#fff !important; box-shadow:0 4px 12px rgba(11,31,58,.25); }}
.stTabs [data-testid="stTab"][aria-selected="true"] p {{ color:#fff !important; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none; }}
[data-testid="stExpander"] {{ background:#fff; border:1px solid var(--line) !important; border-radius:14px !important; box-shadow:0 3px 10px rgba(11,31,58,.04); }}
[data-testid="stPlotlyChart"] {{ background:#fff; border:1px solid var(--line); border-radius:16px; padding:6px; box-shadow:0 3px 10px rgba(11,31,58,.04); }}
[data-testid="stDataFrame"] {{ border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
div[data-testid="stMetric"] {{ background:#fff; border:1px solid var(--line); border-radius:16px; padding:12px 16px; }}
.stButton>button, .stDownloadButton>button, .stLinkButton>a {{ border-radius:12px; font-weight:600; }}
.stButton>button[kind="primary"] {{ background:var(--teal); border-color:var(--teal); }}
div[data-baseweb="select"]>div, .stTextInput input, .stNumberInput input, .stTextArea textarea {{ border-radius:12px !important; }}
.st-key-noorfab {{ position:fixed; right:22px; bottom:22px; z-index:1000; width:auto !important; }}
.st-key-noorfab button {{ background:linear-gradient(120deg,#0B1F3A,#12325C); color:#fff; border:2px solid #C9A227; border-radius:999px; padding:10px 20px; box-shadow:0 10px 28px rgba(11,31,58,.35); font-weight:700; }}
.st-key-noorfab button p {{ color:#fff; }}
div[data-testid="stPopoverBody"] {{ min-width:min(430px,92vw); border-radius:18px; }}
.noor-head {{ display:flex; align-items:center; gap:10px; padding:2px 0 8px 0; border-bottom:1px solid var(--line); margin-bottom:6px; }}
.noor-head span {{ color:var(--muted); font-size:.8rem; }}
.noor-av {{ width:38px; height:38px; border-radius:50%; background:linear-gradient(135deg,#0B1F3A,#0E7C86); color:#fff; display:flex; align-items:center; justify-content:center; font-weight:800; border:2px solid #C9A227; }}
@media (max-width: 700px) {{ .hero {{ padding:20px; }} .hero h1 {{ font-size:1.6rem; }} .block-container {{ padding-left:.8rem; padding-right:.8rem; }} .kpi .v {{ font-size:1.3rem; }} }}
</style>
"""
RTL_CSS = "<style>.stApp, [data-testid='stAppViewContainer'] {direction:rtl;} .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp li {text-align:right;} .hero:before{right:auto;left:-80px;} .hero .flagplate{right:auto;left:26px;} .hero .route{display:none;} .hero .waves{transform:scaleX(-1);} .kpi{text-align:right;} .stApp [data-testid='stSelectbox'] input{direction:ltr;text-align:left;} .note[dir='ltr'], .note[dir='ltr'] p{text-align:left;}</style>"

LOGO = """<svg width="46" height="46" viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="CEPA Finder"><defs><linearGradient id="lg" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="#12325C"/><stop offset="1" stop-color="#0B1F3A"/></linearGradient></defs>
<path d="M24 2.5 42 8.6v14.2c0 11-7.6 18.8-18 22.7C13.6 41.6 6 33.8 6 22.8V8.6z" fill="url(#lg)" stroke="#C9A227" stroke-width="1.7" stroke-linejoin="round"/>
<circle cx="24" cy="11.5" r="2.1" fill="#C9A227"/><path d="M24 13.6V34" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
<path d="M11.5 17.2h25" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>
<path d="M13 17.5 8.6 27.2M13 17.5l4.4 9.7M35 17.5l-4.4 9.7M35 17.5l4.4 9.7" stroke="#fff" stroke-opacity=".75" stroke-width="1.1" stroke-linecap="round"/>
<path d="M7.6 27.2h10.8c-.3 3.4-2.6 5.2-5.4 5.2s-5.1-1.8-5.4-5.2z" fill="#C9A227"/><path d="M29.6 27.2h10.8c-.3 3.4-2.6 5.2-5.4 5.2s-5.1-1.8-5.4-5.2z" fill="#C9A227"/>
<path d="M17.5 36.2h13" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/></svg>"""
