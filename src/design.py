"""Visual system for the independent Spurs Intelligence research dashboard."""
import base64
import html
from functools import lru_cache
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.io as pio
import plotly.graph_objects as go
from .gallery import photo, PHOTOS

NAVY='#132257'
INK='#0B163B'
RED='#E53246'
BLUE='#718BB9'

CSS='''
<style>
:root {--navy:#132257;--ink:#0b163b;--red:#e53246;--line:#dce4ef;--muted:#657694;}
.stApp {background:#f4f6fa;color:var(--ink)}
[data-testid="stHeader"] {background:rgba(244,246,250,.94)}
[data-testid="stSidebar"] {background:#e8edf5;border-right:1px solid #d5deeb}
[data-testid="stMainBlockContainer"], .block-container {max-width:1450px;padding-top:3rem;padding-bottom:4rem}
h1,h2,h3 {letter-spacing:-.035em;color:var(--ink)}
[data-testid="stCaptionContainer"] {color:var(--muted)}
[data-testid="stMetric"] {background:white;border:1px solid var(--line);border-radius:8px;padding:18px 20px;box-shadow:0 3px 12px #13225709}
[data-testid="stMetricValue"] {font-weight:750;color:var(--navy);font-variant-numeric:tabular-nums}
.stTabs [data-baseweb="tab-list"] {gap:4px;overflow-x:auto;background:white;border:1px solid var(--line);border-radius:8px;padding:6px; margin-bottom:12px}
.stTabs [data-baseweb="tab"] {font-size:13px;font-weight:650;white-space:nowrap;padding:12px 15px;min-height:44px}
.stTabs [aria-selected="true"] {background:#e8edf7;border-radius:4px;color:var(--navy)}
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {border:1px solid var(--line);border-radius:8px;background:white;overflow:hidden}
.stButton button,.stDownloadButton button {border-radius:5px;font-weight:650;border-color:#b6c4db}
.stButton button:hover,.stDownloadButton button:hover {border-color:var(--navy);color:var(--navy)}
.sp-hero {position:relative;overflow:hidden;isolation:isolate;border-radius:10px;display:grid;grid-template-columns:1.55fr 1fr;min-height:270px;background:linear-gradient(112deg,#0b163b 0%,#132257 57%,#263d77 100%);color:white;margin-bottom:12px;border-bottom:5px solid var(--red)}
.sp-hero:after {content:"";position:absolute;inset:0;z-index:-1;background:repeating-linear-gradient(123deg,transparent 0 42px,#ffffff08 43px 44px,transparent 45px 85px);pointer-events:none}
.sp-hero-copy {padding:35px 36px 30px;align-self:center;z-index:2}
.sp-kicker {font-size:11px;font-weight:750;letter-spacing:.21em;text-transform:uppercase;color:#b8c9eb;display:flex;align-items:center;gap:8px}
.sp-kicker:before {content:"";width:24px;height:3px;background:var(--red);display:inline-block}
.sp-hero-title {font-size:clamp(35px,5vw,72px);line-height:.96;font-weight:850;letter-spacing:-.065em;margin:19px 0 16px;color:white}
.sp-hero-sub {font-size:14px;max-width:460px;line-height:1.6;color:#e0e8f7;margin-bottom:16px}
.sp-tag {display:inline-block;border:1px solid #ffffff44;padding:5px 10px;border-radius:4px;color:#e1e9fa;font-size:10px;font-weight:700;letter-spacing:.09em;text-transform:uppercase}
.sp-hero-art {position:relative;min-height:270px;overflow:hidden;align-self:stretch}
.sp-hero-art img {position:absolute;width:60%;height:100%;object-fit:contain;object-position:bottom;bottom:0;filter:drop-shadow(0 10px 20px #0005)}
.sp-hero-art img:first-child {left:0;opacity:.88;transform:scale(.92);transform-origin:bottom}
.sp-hero-art img:last-child {right:0;z-index:1}
.sp-hero-mark {position:absolute;font-size:100px;font-weight:900;letter-spacing:-.12em;color:#ffffff11;bottom:20px;right:30px}
.sp-section {margin:20px 0 12px;border-left:4px solid var(--red);padding-left:12px}
.sp-section small {color:var(--muted);font-size:10px;letter-spacing:.18em;font-weight:750;text-transform:uppercase}
.sp-section strong {display:block;font-size:26px;line-height:1.2;color:var(--ink);letter-spacing:-.04em}
.sp-grid {display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin:12px 0 20px}
.sp-player {min-width:0;background:white;overflow:hidden;border:1px solid var(--line);border-radius:8px;box-shadow:0 3px 12px #1322570a;transition:transform .18s,box-shadow .18s}
.sp-player:hover {transform:translateY(-3px);box-shadow:0 8px 20px #13225715}
.sp-portrait {height:210px;position:relative;overflow:hidden;background:radial-gradient(ellipse at 50% 25%,#fdfdff 10%,#dce5f3 90%);display:flex;align-items:flex-end;justify-content:center}
.sp-portrait:before {content:"";position:absolute;inset:0;background:linear-gradient(125deg,transparent 62%,#1322570a 62% 65%,transparent 65% 70%,#1322570a 70% 73%,transparent 73%)}
.sp-portrait img {height:100%;width:100%;object-fit:contain;object-position:center bottom;position:relative;z-index:1}
.sp-initials {font-size:54px;font-weight:850;color:#9eafcd;align-self:center;letter-spacing:-.08em}
.sp-role {position:absolute;z-index:2;top:10px;left:10px;background:var(--navy);color:white;padding:5px 8px;font-size:10px;letter-spacing:.07em;font-weight:750;border-radius:3px}
.sp-player-body {padding:14px 14px 15px;border-top:3px solid var(--navy)}
.sp-player-name {font-size:16px;line-height:1.25;font-weight:800;min-height:40px;color:var(--ink);overflow-wrap:anywhere;letter-spacing:-.025em}
.sp-player-club {color:var(--muted);font-size:11px;margin:4px 0 13px}
.sp-stat-row {display:grid;grid-template-columns:repeat(3,1fr);gap:4px;border-top:1px solid var(--line);padding-top:10px}
.sp-stat-row span {font-size:10px;color:var(--muted);display:block;text-transform:uppercase;letter-spacing:.06em}
.sp-stat-row b {font-size:17px;color:var(--navy);font-variant-numeric:tabular-nums}
.sp-empty {padding:22px;border:1px dashed #b6c4db;border-radius:6px;color:var(--muted);background:#fff}
.sp-sidebar-brand {font-size:22px;line-height:1.05;font-weight:850;letter-spacing:-.05em;color:var(--navy);border-top:4px solid var(--red);padding-top:14px;margin-bottom:10px}
.sp-sidebar-brand small {display:block;font-size:10px;letter-spacing:.15em;margin-top:8px;color:var(--muted)}
@media(max-width:700px){.sp-hero{grid-template-columns:1fr}.sp-hero-copy{padding:24px}.sp-hero-art{min-height:180px}.sp-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.sp-portrait{height:150px}.sp-player-body{padding:10px}.sp-player-name{font-size:14px}}
</style>
'''

@lru_cache(maxsize=64)
def data_uri(path):
    p=Path(path)
    mime = {'.png':'image/png','.jpg':'image/jpeg','.jpeg':'image/jpeg','.webp':'image/webp'}[p.suffix.lower()]
    return 'data:'+mime+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')

def esc(s): return html.escape(str(s),quote=True)

def fmt(v):
    try: return f'{float(v):,.0f}' if pd.notna(v) else '—'
    except (ValueError,TypeError): return '—'

def configure():
    st.markdown(CSS,unsafe_allow_html=True)
    pio.templates['spurs']=go.layout.Template(layout=go.Layout(
        font=dict(family='Arial, sans-serif',color=INK,size=12),
        colorway=[NAVY,BLUE,RED,'#9FAFCC','#3E796E','#B18D4F'],
        paper_bgcolor='white',plot_bgcolor='white',
        xaxis=dict(gridcolor='#edf1f7',zerolinecolor='#dce4ef'),
        yaxis=dict(gridcolor='#edf1f7',zerolinecolor='#dce4ef'),
        legend=dict(orientation='h',y=-.18),margin=dict(l=45,r=25,t=45,b=65)))
    pio.templates.default='spurs'
    st.sidebar.markdown('<div class="sp-sidebar-brand">SPURS<br>INTELLIGENCE<small>INDEPENDENT RESEARCH / V4</small></div>',unsafe_allow_html=True)

def hero():
    # Portrait choices are based on supplied filenames, not face recognition or roster status.
    images=''.join(f'<img src="{data_uri(PHOTOS[s])}" alt="Supplied portrait archive">' for s in ['lucasbergvall','sandrotonali'] if s in PHOTOS)
    st.markdown(f'''<div class="sp-hero"><div class="sp-hero-copy"><div class="sp-kicker">Independent football research · 01</div><div class="sp-hero-title">SPURS<br>INTELLIGENCE<span style="color:#e53246">.</span></div><div class="sp-hero-sub">Football, mathematics and strategy. Explore the squad, interrogate performance and build data-driven tactical scenarios.</div><span class="sp-tag">Analytics platform / V4.1</span></div><div class="sp-hero-art"><div class="sp-hero-mark">COYS</div>{images}</div></div>''',unsafe_allow_html=True)
    st.caption('Unofficial fan research project · Hero imagery from supplied portrait archive; not evidence of current registration.')

def section(kicker,title):
    st.markdown(f'<div class="sp-section"><small>{esc(kicker)}</small><strong>{esc(title)}</strong></div>',unsafe_allow_html=True)

def player_card(p):
    name=p.get('Player','Unknown'); role=p.get('Position','Archive'); club=p.get('Club','Portrait archive')
    img=photo(name,p.get('web_name',''),club)
    if img: portrait=f'<img src="{data_uri(img)}" alt="{esc(name)} portrait">'
    else: portrait=f'<span class="sp-initials">{esc("".join(w[:1] for w in str(name).split()[:2]).upper())}</span>'
    return f'''<article class="sp-player"><div class="sp-portrait"><span class="sp-role">{esc(role)}</span>{portrait}</div><div class="sp-player-body"><div class="sp-player-name">{esc(name)}</div><div class="sp-player-club">{esc(club)}</div><div class="sp-stat-row"><div><span>Minutes</span><b>{fmt(p.get('minutes'))}</b></div><div><span>Goals</span><b>{fmt(p.get('goals_scored'))}</b></div><div><span>Assists*</span><b>{fmt(p.get('assists'))}</b></div></div></div></article>'''

def cards(df):
    if df.empty: st.markdown('<div class="sp-empty">No players match the selected filters.</div>',unsafe_allow_html=True);return
    # Limit each card row to a manageable HTML payload while retaining responsive layout.
    for i in range(0,len(df),4):
        st.markdown('<div class="sp-grid">'+''.join(player_card(p) for _,p in df.iloc[i:i+4].iterrows())+'</div>',unsafe_allow_html=True)

def overview(current,former,stamp):
    section('01 / Club intelligence','The season at a glance')
    if current is None or current.empty:
        st.info('Live squad data is unavailable. The Mathematics Lab remains available; no player statistics are invented.')
        return
    a,b,c,d=st.columns(4)
    a.metric('Squad records',len(current));b.metric('Players with minutes',int(current.minutes.gt(0).sum()))
    c.metric('Player goals',fmt(current.goals_scored.sum(min_count=1)) if 'goals_scored' in current else '—');d.metric('Fantasy assists*',fmt(current.assists.sum(min_count=1)) if 'assists' in current else '—')
    st.caption('Totals sum current listed player records in the season feed; not official team totals (transfers and own goals may differ). *Fantasy assists follow FPL rules.')
    import plotly.express as px
    a,b=st.columns([1.5,1])
    with a:
        section('Exposure','Minutes leaders')
        d=current.nlargest(10,'minutes').sort_values('minutes')
        st.plotly_chart(px.bar(d,x='minutes',y='Player',orientation='h',labels={'minutes':'Season minutes','Player':''},color_discrete_sequence=[NAVY]),use_container_width=True,theme=None)
    with b:
        section('Squad structure','Registered positions')
        d=current.groupby('Position',dropna=False).size().rename('Players').reset_index()
        st.plotly_chart(px.pie(d,names='Position',values='Players',hole=.65),use_container_width=True,theme=None)
    section('Spotlight','Featured players')
    tonali=current[current.Player.str.contains('tonali',case=False,regex=False)]
    featured=pd.concat([tonali,current.sort_values('minutes',ascending=False)]).drop_duplicates('id').head(4)
    cards(featured)
    st.caption('Selection: Tonali if currently listed at Spurs, then season minutes leaders. Data retrieved '+str(stamp))
