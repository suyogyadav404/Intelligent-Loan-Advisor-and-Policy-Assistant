# app.py
import streamlit as st
import os
import re
import time
import requests

st.set_page_config(page_title="LoanAdvisor AI", layout="wide", initial_sidebar_state="expanded")

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# ------------------------------------------------------------------
# Icon library (feather-style inline SVGs, colored via CSS `stroke:currentColor`
# unless a fixed stroke color is set on the wrapper in CSS)
# ------------------------------------------------------------------
ICONS = {
    "bank": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"/><path d="M5 21V10"/><path d="M19 21V10"/><path d="M12 21V10"/><path d="M3 10l9-6 9 6"/></svg>',
    "home": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/></svg>',
    "user": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.5-7 8-7s8 3 8 7"/></svg>',
    "doc": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2h9l5 5v15H6z"/><path d="M15 2v5h5"/><path d="M9 13h6"/><path d="M9 17h6"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 1 1-3.2-6.4L21 5l-1 3.6A8 8 0 0 1 21 12z"/><path d="M3 21l1.7-4.4"/></svg>',
    "folder": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6a1 1 0 0 1 1-1h5l2 2h9a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1z"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 3"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l7 3v6c0 5-3.5 7.5-7 9-3.5-1.5-7-4-7-9V6z"/><path d="M9 12l2 2 4-4"/></svg>',
    "bell": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9a6 6 0 1 1 12 0c0 4 1.5 5.5 1.5 5.5H4.5S6 13 6 9z"/><path d="M10 19a2 2 0 0 0 4 0"/></svg>',
    "chevron-down": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>',
    "arrow-right": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14"/><path d="M13 6l6 6-6 6"/></svg>',
    "send": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/></svg>',
    "sparkle": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.6 4.6L18 9l-4.4 1.6L12 15l-1.6-4.4L6 9l4.4-1.4z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/></svg>',
    "trend-up": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/></svg>',
    "trend-down": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 7l6 6 4-4 8 8"/><path d="M15 17h6v-6"/></svg>',
    "check-circle": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/></svg>',
    "users": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8" r="3.2"/><path d="M2.5 20c0-3.3 2.9-6 6.5-6s6.5 2.7 6.5 6"/><circle cx="17.5" cy="9" r="2.6"/><path d="M15 14.2c2.7.4 4.5 2.5 4.5 5.3"/></svg>',
    "cpu": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/></svg>',
    "badge": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="9" r="5"/><path d="M9 13l-2 8 5-3 5 3-2-8"/></svg>',
    "percent": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 5L5 19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/></svg>',
    "calendar": '<svg viewBox="0 0 24 24" fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"/><line x1="16" y1="2" x2="16" y2="6"/><line x1="8" y1="2" x2="8" y2="6"/><line x1="3" y1="10" x2="21" y2="10"/></svg>',
}

MENU = [
    ("AI Policy Assistant", "chat"),
    ("Eligibility Check", "user"),
]


def icon(name, cls=""):
    return f'<span class="{cls}">{ICONS[name]}</span>' if cls else ICONS[name]


# CSS embedded directly in the Python file
CSS = """
/* ================= LoanAdvisor AI — matching the exact mockup ================= */
:root{
  --bg:#f0f4f9;
  --card:#ffffff;
  --border:#e8edf4;
  --text:#0b1a33;
  --muted:#5a6d86;
  --muted-light:#8a9bb5;
  --blue:#1a5be8;
  --blue-light:#e8effd;
  --green:#0f973d;
  --purple:#6c3bd6;
  --orange:#e8851a;
  --shadow: 0 2px 12px rgba(11,26,51,0.06);
  --sidebar-w:255px;
}

/* ---- app shell ---- */
html, body{ overflow-x:hidden; }
.stApp{
  background: var(--bg) !important;
  color: var(--text) !important;
  overflow-x:hidden;
}
#MainMenu, header[data-testid="stHeader"], footer{ visibility:hidden; }
.block-container{ padding-top:1.2rem !important; max-width:1400px; }

/* ---- sidebar ---- */
section[data-testid="stSidebar"] {
  background:#ffffff !important;
  border-right:1px solid var(--border);
  padding:20px 14px !important;
  position:fixed !important;
  top:0; 
  left:0; 
  height:100vh !important;
  width: var(--sidebar-w) !important;
  min-width: var(--sidebar-w) !important;
  max-width: var(--sidebar-w) !important;
  z-index:100;
  transform:none !important;
  visibility:visible !important;
  display:flex !important;
  box-sizing: border-box !important;
  transition: width 0.25s ease, min-width 0.25s ease, max-width 0.25s ease, padding 0.25s ease;
}

section[data-testid="stSidebar"] > div,
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{
  width: 100% !important;
  min-width: 100% !important;
  max-width: 100% !important;
  box-sizing: border-box !important;
}

section[data-testid="stSidebar"] > div{
  padding-top:4px;
  display:flex; 
  flex-direction:column; 
  height:100%; 
  width:100%;
  overflow-y:auto;
  overflow-x:hidden;
}

[data-testid="stSidebarResizeHandle"]{
  display:none !important;
  pointer-events:none !important;
}

button[data-testid="stSidebarCollapseButton"],
button[data-testid="stSidebarCollapseButton"] *,
[data-testid="collapsedControl"],
[data-testid="collapsedControl"] *,
button[kind="header"],
[data-testid="stSidebarCollapseButton"]{
  display:none !important;
  visibility:hidden !important;
  pointer-events:none !important;
  width:0 !important;
  height:0 !important;
  overflow:hidden !important;
}

div[data-testid="stAppViewContainer"] {
  margin-left: 0 !important;
  padding-left: var(--sidebar-w) !important;
  width: 100% !important;
  box-sizing: border-box !important;
  transition: padding-left 0.25s ease;
}

div[data-testid="stAppViewContainer"] .main {
  margin-left: 0 !important;
  width: 100% !important;
  max-width: 100% !important;
  box-sizing: border-box !important;
}

.stMain {
  margin-left: 0 !important;
  padding-left: 0 !important;
}

.block-container {
  padding-left: 2rem !important;
  padding-right: 2rem !important;
}

/* ---- brand ---- */
.brand{ 
  display:flex; 
  align-items:center; 
  gap:12px; 
  margin-bottom:24px; 
  padding:0 6px; 
  min-width:0;
  background: linear-gradient(135deg, #f8faff, #ffffff);
  border-radius:12px;
  padding:8px 12px;
}
.brand-icon{
  width:40px; 
  height:40px; 
  min-width:40px; 
  border-radius:10px;
  background:linear-gradient(135deg,#1a5be8,#1348b8);
  display:flex; 
  align-items:center; 
  justify-content:center;
  box-shadow: 0 4px 12px rgba(26,91,232,0.25);
}
.brand-icon svg{ width:20px; height:20px; stroke:#fff; }
.brand-text{ 
  font-size:15px; 
  font-weight:700; 
  color:#0b1a33; 
  line-height:1.2; 
  padding-top:0px; 
  white-space:nowrap; 
  overflow:hidden; 
  text-overflow:ellipsis; 
  min-width:0;
}
.brand-text .sub{ 
  display:block; 
  font-size:10.5px; 
  font-weight:500; 
  color:var(--muted-light); 
  margin-top:0px; 
  white-space:nowrap; 
  overflow:hidden; 
  text-overflow:ellipsis;
}

/* ---- menu ---- */
.menu{ display:flex; flex-direction:column; gap:2px; margin-top:4px; min-width:0; }
.menu-item{
  display:flex; 
  align-items:center; 
  gap:12px;
  padding:9px 12px; 
  border-radius:8px; 
  color:#475569;
  font-size:13.5px; 
  font-weight:500; 
  cursor:pointer;
  min-width:0;
  transition: all 0.15s ease;
}
.menu-item span{ white-space:nowrap; overflow:hidden; text-overflow:ellipsis; font-size:13px; }
.menu-item svg{ width:17px; height:17px; stroke:currentColor; flex-shrink:0; }
.menu-item.active{ background:var(--blue-light); color:var(--blue); font-weight:600; border-right:3px solid var(--blue); }
.menu-item:not(.active):hover{ background:#f8fafc; }

.sidebar-spacer{ flex:1; }
.system-status{
  margin-top:20px; 
  background:linear-gradient(135deg, #f0f7ff, #e8effd); 
  border-radius:10px; 
  padding:12px 14px;
  display:flex; 
  gap:10px; 
  align-items:flex-start;
  border:1px solid #d6e4ff;
}
.system-status svg{ width:18px; height:18px; stroke:#1a5be8; flex-shrink:0; margin-top:1px;}
.system-status .ss-title{ font-weight:700; font-size:12px; color:#1a3a7a; }
.system-status .ss-body{ font-size:11px; color:#3a5a8a; margin-top:2px; line-height:1.4;}

/* ---- header ---- */
.content-header{ 
  display:flex; 
  justify-content:space-between; 
  align-items:center; 
  margin-bottom:20px;
  background: white;
  padding: 16px 20px;
  border-radius: 14px;
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
}
.page-title{ 
  font-size:20px; 
  font-weight:800; 
  color:var(--text); 
  display:flex; 
  align-items:center; 
  gap:8px;
}
.page-title .wave{ font-size:20px; }
.subtitle{ 
  color:var(--muted); 
  font-size:12.5px; 
  margin-top:2px; 
}

.user-area{ display:flex; align-items:center; gap:14px; }
.icon-btn{
  width:36px; 
  height:36px; 
  border-radius:50%; 
  background:#fff; 
  border:1px solid var(--border);
  display:flex; 
  align-items:center; 
  justify-content:center; 
  position:relative; 
  box-shadow: var(--shadow);
}
.icon-btn svg{ width:16px; height:16px; stroke:#475569; }
.icon-btn .dot{ 
  position:absolute; 
  top:6px; 
  right:7px; 
  width:7px; 
  height:7px; 
  border-radius:50%; 
  background:#1a5be8; 
  border:1.5px solid #fff;
}
.user-chip{ display:flex; align-items:center; gap:8px; background:#f8fafc; padding:4px 12px 4px 8px; border-radius:30px; border:1px solid var(--border); }
.avatar{
  width:32px; 
  height:32px; 
  border-radius:50%; 
  background:linear-gradient(135deg,#1a5be8,#1348b8);
  color:#fff; 
  font-weight:700; 
  font-size:12px; 
  display:flex; 
  align-items:center; 
  justify-content:center;
}
.user-meta{ line-height:1.2; }
.username{ font-size:12.5px; font-weight:700; color:var(--text); }
.role{ font-size:10.5px; color:var(--muted); display:block; }
.chevron{ width:12px; height:12px; stroke:#94a3b8; margin-left:0px;}

/* ---- welcome banner ---- */
.welcome-banner{
  background: linear-gradient(135deg, #1a5be8, #1348b8);
  color: white;
  padding: 20px 24px;
  border-radius: 14px;
  margin-bottom: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.welcome-banner h2{
  font-size: 20px;
  font-weight: 700;
  margin: 0;
}
.welcome-banner p{
  font-size: 13px;
  opacity: 0.9;
  margin: 4px 0 0 0;
}
.welcome-banner .explore-btn{
  background: rgba(255,255,255,0.2);
  border: 1px solid rgba(255,255,255,0.3);
  padding: 8px 20px;
  border-radius: 30px;
  color: white;
  font-weight: 600;
  font-size: 13px;
  cursor: pointer;
  backdrop-filter: blur(10px);
}

/* ---- loan product cards ---- */
.loan-products{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 20px;
}
.loan-card{
  background: white;
  padding: 16px 18px;
  border-radius: 12px;
  border: 1px solid var(--border);
  box-shadow: var(--shadow);
}
.loan-card h4{
  margin: 0 0 4px 0;
  font-size: 14px;
  font-weight: 700;
  color: var(--text);
}
.loan-card .amount{
  font-size: 15px;
  font-weight: 800;
  color: var(--blue);
  margin: 6px 0 2px 0;
}
.loan-card .tenure{
  font-size: 12px;
  color: var(--muted);
}
.loan-card .explore-link{
  display: inline-block;
  margin-top: 8px;
  color: var(--blue);
  font-weight: 600;
  font-size: 12px;
  text-decoration: none;
}

/* ---- metrics row ---- */
.metrics-row{ 
  display:grid; 
  grid-template-columns:repeat(4,1fr); 
  gap:14px; 
  margin-bottom:18px;
}
.stat-card{
  background:var(--card); 
  border-radius:12px; 
  padding:16px 16px 10px 16px;
  box-shadow:var(--shadow); 
  border:1px solid var(--border);
}
.stat-top{ 
  display:flex; 
  align-items:center; 
  gap:10px; 
  margin-bottom:10px;
}
.stat-icon{ 
  width:34px; 
  height:34px; 
  border-radius:8px; 
  display:flex; 
  align-items:center; 
  justify-content:center;
}
.stat-icon svg{ width:16px; height:16px; }
.stat-title{ color:var(--muted); font-size:11.5px; font-weight:500; }
.stat-value{ font-size:20px; font-weight:800; color:var(--text); margin-top:0px; }
.stat-delta{ 
  display:flex; 
  align-items:center; 
  gap:3px; 
  font-size:11.5px; 
  font-weight:600; 
  margin-top:4px;
}
.stat-delta.up{ color:var(--green); }
.stat-delta.down{ color:var(--purple); }
.stat-delta .vs{ color:var(--muted-light); font-weight:500; margin-left:2px; font-size:10px;}
.spark{ margin-top:6px; width:100%; height:28px; }

/* ---- main panels ---- */
.main-panels{ display:grid; grid-template-columns:1fr; gap:16px; margin-bottom:16px; align-items:start;}

.card{ 
  background:var(--card); 
  border-radius:12px; 
  padding:18px 20px; 
  box-shadow:var(--shadow); 
  border:1px solid var(--border); 
  margin-bottom:16px;
}
.card-head{ 
  display:flex; 
  align-items:flex-start; 
  gap:10px; 
  margin-bottom:14px;
}
.card-icon{ 
  width:34px; 
  height:34px; 
  border-radius:8px; 
  display:flex; 
  align-items:center; 
  justify-content:center; 
  flex-shrink:0;
}
.card-icon svg{ width:16px; height:16px; stroke:currentColor; }
.card-head h3{ 
  margin:0; 
  font-size:15px; 
  font-weight:700; 
  color:var(--text);
}
.card-head p{ 
  margin:2px 0 0 0; 
  font-size:12px; 
  color:var(--muted);
}

.elig-grid{ 
  display:grid; 
  grid-template-columns:1.4fr 1fr; 
  gap:20px; 
  align-items:center;
}
.field{ margin-bottom:12px; }
.field label{ 
  display:block; 
  font-size:11.5px; 
  font-weight:600; 
  color:#334155; 
  margin-bottom:4px;
}
.field input, .field select{
  width:100%; 
  padding:8px 12px; 
  border-radius:8px; 
  border:1px solid var(--border);
  background:#f8fafc; 
  font-size:13px; 
  color:var(--text); 
  box-sizing:border-box;
  font-family:inherit;
}
.field input::placeholder{ color:var(--muted-light); }
.check-btn{
  width:100%; 
  background:var(--blue); 
  color:#fff; 
  border:none; 
  padding:9px 0;
  border-radius:8px; 
  font-weight:700; 
  font-size:13px; 
  cursor:pointer;
  display:flex; 
  align-items:center; 
  justify-content:center; 
  gap:8px; 
  margin-top:4px;
}
.check-btn svg{ width:14px; height:14px; stroke:#fff; }

.gauge-wrap{ 
  display:flex; 
  flex-direction:column; 
  align-items:center; 
  text-align:center; 
}
.gauge{ 
  position:relative; 
  width:130px; 
  height:130px; 
}
.gauge svg{ width:130px; height:130px; transform:rotate(-90deg); }
.gauge-value{
  position:absolute; 
  top:0; 
  left:0; 
  width:100%; 
  height:100%;
  display:flex; 
  flex-direction:column; 
  align-items:center; 
  justify-content:center;
}
.gauge-value .pct{ 
  font-size:24px; 
  font-weight:800; 
  color:var(--text); 
}
.gauge-value .lbl{ 
  font-size:10px; 
  color:var(--muted); 
  margin-top:0px;
}
.gauge-chance{ 
  color:var(--green); 
  font-weight:700; 
  font-size:12px; 
  margin-top:6px;
}
.gauge-note{ 
  color:var(--muted-light); 
  font-size:10px; 
  margin-top:2px;
}

/* ---- interest rate snapshot ---- */
.rates-grid{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px 20px;
  margin-top: 4px;
}
.rate-item{
  display: flex;
  justify-content: space-between;
  font-size: 12.5px;
  padding: 4px 0;
  border-bottom: 1px solid #f0f4f9;
}
.rate-item .label{
  color: var(--muted);
}
.rate-item .value{
  font-weight: 600;
  color: var(--text);
}

/* ---- key highlights ---- */
.highlights{
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 6px;
  margin-top: 4px;
}
.highlight-item{
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: var(--text);
  padding: 4px 0;
}
.highlight-item svg{
  width: 14px;
  height: 14px;
  stroke: var(--blue);
  flex-shrink: 0;
}

/* ---- loan process flow ---- */
.process-flow{
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 8px 0;
}
.process-step{
  display: flex;
  flex-direction: column;
  align-items: center;
  font-size: 10px;
  color: var(--muted);
  text-align: center;
  flex: 1;
}
.process-step .step-num{
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--blue-light);
  color: var(--blue);
  font-weight: 700;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 4px;
}
.process-step .step-label{
  font-size: 9.5px;
  font-weight: 500;
}
.process-arrow{
  color: var(--muted-light);
  font-size: 14px;
}

/* ---- assistant ---- */
.assistant-input{ 
  display:flex; 
  gap:8px; 
  margin-bottom:12px;
}
.assist-input{
  flex:1; 
  padding:9px 14px; 
  border-radius:8px; 
  border:1px solid var(--border);
  background:#f8fafc; 
  font-size:13px; 
  color:var(--text); 
  font-family:inherit;
}
.assist-input::placeholder{ color:var(--muted-light); }
.assist-btn{
  background:var(--purple); 
  border:none; 
  width:36px; 
  height:36px; 
  border-radius:8px;
  display:flex; 
  align-items:center; 
  justify-content:center; 
  cursor:pointer; 
  flex-shrink:0;
}
.assist-btn svg{ width:15px; height:15px; stroke:#fff; }
.pq-label{ 
  font-size:11px; 
  font-weight:600; 
  color:var(--muted); 
  margin-bottom:8px;
}
.chips{ 
  display:grid; 
  grid-template-columns:1fr 1fr; 
  gap:6px;
}
.chip{
  display:flex; 
  align-items:center; 
  justify-content:space-between;
  background:#f8fafc; 
  border:1px solid var(--border); 
  border-radius:8px;
  padding:6px 10px; 
  font-size:11px; 
  color:#334155; 
  font-weight:500;
}
.chip svg{ width:11px; height:11px; stroke:var(--muted-light); }
.assistant-feature{
  width:min(100%, 760px);
  margin:0 auto 16px;
  padding:28px;
  border:1px solid #dcd2fb;
  box-shadow:0 8px 24px rgba(108,59,214,0.12);
}
.assistant-feature .card-head{ justify-content:center; text-align:center; }
.assistant-feature .card-icon{ width:42px; height:42px; }
.assistant-feature .card-icon svg{ width:20px; height:20px; }
.assistant-feature .card-head h3{ font-size:20px; }
.assistant-feature .card-head p{ font-size:13px; }
.assistant-feature .assist-input{ padding:11px 14px; }
.assistant-feature .assist-btn{ width:42px; height:42px; }
.source-strip{
  display:flex;
  align-items:center;
  justify-content:center;
  gap:8px;
  margin:0 0 18px;
  color:#5f3bb8;
  font-size:12px;
  font-weight:600;
}
.source-strip svg{ width:15px; height:15px; stroke:currentColor; }
.policy-library{ margin:8px 0 20px; }
.library-head{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:10px; }
.library-head h3{ margin:0; font-size:15px; color:var(--text); }
.library-head span{ color:var(--muted); font-size:11.5px; }
.topic-grid{ display:grid; grid-template-columns:repeat(3, 1fr); gap:10px; }
.topic{
  border-left:3px solid var(--blue);
  padding:6px 10px;
  background:#f8fafc;
  color:var(--text);
  font-size:12px;
  font-weight:650;
}
.topic small{ display:block; color:var(--muted); font-size:10.5px; font-weight:500; margin-top:2px; }

/* ---- activity ---- */
.activity-head{ 
  display:flex; 
  justify-content:space-between; 
  align-items:center; 
  margin-bottom:4px;
}
.activity-head h3{ 
  margin:0; 
  font-size:15px; 
  font-weight:700; 
  color:var(--text);
}
.view-all{ 
  font-size:11.5px; 
  color:var(--blue); 
  font-weight:600; 
  cursor:pointer;
}
.activity{ 
  list-style:none; 
  padding-left:0; 
  margin:4px 0 0 0;
}
.activity li{
  display:flex; 
  align-items:center; 
  gap:10px; 
  padding:8px 0; 
  border-bottom:1px solid var(--border);
}
.activity li:last-child{ border-bottom:none; }
.act-icon{ 
  width:28px; 
  height:28px; 
  border-radius:50%; 
  display:flex; 
  align-items:center; 
  justify-content:center; 
  flex-shrink:0;
}
.act-icon svg{ width:13px; height:13px; }
.act-text{ 
  flex:1; 
  font-size:12.5px; 
  color:#334155; 
}
.act-time{ 
  color:var(--muted-light); 
  font-size:10.5px; 
  white-space:nowrap;
}

/* ---- faq ---- */
.faq-item{
  padding:8px 0;
  border-bottom: 1px solid var(--border);
  font-size: 12.5px;
  color: var(--text);
  font-weight: 500;
  cursor: pointer;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.faq-item:last-child{
  border-bottom: none;
}

/* ---- footer ---- */
.footer{
  text-align: center;
  padding: 16px 0 4px 0;
  font-size: 11px;
  color: var(--muted-light);
  border-top: 1px solid var(--border);
  margin-top: 8px;
}

@media (max-width: 1100px){
  .metrics-row, .loan-products{ grid-template-columns:repeat(2,1fr); }
  .main-panels, .elig-grid{ grid-template-columns:1fr; }
}

@media (max-width: 640px){
  section[data-testid="stSidebar"] {
    position:relative !important;
    width:100% !important;
    min-width:100% !important;
    max-width:100% !important;
    height:auto !important;
    top:auto; 
    left:auto;
  }
  div[data-testid="stAppViewContainer"] {
    padding-left: 0 !important;
  }
  .metrics-row, .loan-products{ grid-template-columns:1fr; }
  .welcome-banner{ flex-direction: column; text-align: center; gap: 12px; }
  .topic-grid{ grid-template-columns:1fr; }
  .assistant-feature{ padding:20px; }
}

/* ---- API status indicator ---- */
.api-status{
  margin-top:8px;
  padding:7px 12px;
  border-radius:8px;
  background:#f8fafc;
  border:1px solid var(--border);
  font-size:11px;
  font-weight:600;
  color:#334155;
  display:flex;
  align-items:center;
  gap:6px;
}
.api-status .status-dot{
  width:8px;
  height:8px;
  border-radius:50%;
  flex-shrink:0;
}

/* ---- API response display ---- */
.api-response{
  background:#f8fafc;
  border:1px solid var(--border);
  border-radius:10px;
  padding:14px 16px;
  margin:10px 0 4px;
}
.api-answer-text{
  font-size:13.5px;
  color:var(--text);
  line-height:1.6;
  white-space:pre-wrap;
}
.api-citations{
  margin-top:10px;
  padding-top:10px;
  border-top:1px solid var(--border);
  font-size:11.5px;
  color:var(--muted);
  display:flex;
  flex-wrap:wrap;
  align-items:center;
  gap:6px;
}
.api-citations svg{ width:13px; height:13px; stroke:var(--blue); flex-shrink:0; }
.citation-tag{
  background:var(--blue-light);
  color:var(--blue);
  padding:2px 8px;
  border-radius:20px;
  font-size:11px;
  font-weight:600;
}

/* ---- Streamlit widget overrides ---- */
div[data-testid="stTextInput"] > label{ display:none; }
div[data-testid="stTextInput"] > div > div > input{
  padding:9px 14px !important;
  border-radius:8px !important;
  background:#f8fafc !important;
  font-size:13px !important;
  color:var(--text) !important;
  font-family:inherit !important;
}
div[data-testid="stNumberInput"] > label,
div[data-testid="stSelectbox"] > label{
  font-size:11.5px !important;
  font-weight:600 !important;
  color:#334155 !important;
}

/* ---- Sidebar navigation: icon column + button column ---- */
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"]{
  gap:0 !important;
  margin:1px 0 !important;
  align-items:stretch !important;
}
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] [data-testid="column"]{
  padding:0 !important;
  min-width:0 !important;
  overflow:visible !important;
}
/* Inactive nav button */
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button{
  background:transparent !important;
  border:none !important;
  box-shadow:none !important;
  color:#475569 !important;
  font-size:13px !important;
  font-weight:500 !important;
  text-align:left !important;
  justify-content:flex-start !important;
  padding:9px 8px !important;
  border-radius:0 8px 8px 0 !important;
  width:100% !important;
  height:38px !important;
  min-height:38px !important;
  transition:all 0.15s ease !important;
  white-space:nowrap !important;
}
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button:hover{
  background:#f8fafc !important;
  border:none !important;
  box-shadow:none !important;
}
/* Active nav button */
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button[kind="primary"]{
  background:var(--blue-light) !important;
  color:var(--blue) !important;
  font-weight:700 !important;
  border-right:3px solid var(--blue) !important;
  border-radius:0 8px 8px 0 !important;
  border-top:none !important;
  border-bottom:none !important;
  border-left:none !important;
}
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button[kind="primary"]:hover{
  background:var(--blue-light) !important;
  box-shadow:none !important;
}

/* ---- Eligibility criteria grid ---- */
.criteria-grid{
  display:grid;
  grid-template-columns:1fr 1fr;
  gap:8px;
  margin-top:8px;
}
.criteria-item{
  display:flex;
  align-items:flex-start;
  gap:10px;
  padding:8px 10px;
  background:#f8fafc;
  border-radius:8px;
  border:1px solid var(--border);
}
.criteria-icon{ flex-shrink:0; margin-top:1px; }
.criteria-icon svg{ width:14px; height:14px; stroke:var(--green); }
.criteria-item strong{ font-size:12px; font-weight:700; color:var(--text); display:block; }
.criteria-desc{ font-size:11px; color:var(--muted); margin-top:1px; display:block; }

/* ---- Eligibility result ---- */
.elig-badge{
  display:inline-block;
  padding:6px 16px;
  border-radius:20px;
  font-size:14px;
  font-weight:700;
  margin-bottom:12px;
}
.elig-detail{
  font-size:13px;
  color:var(--text);
  line-height:1.6;
  padding:6px 0;
  border-bottom:1px solid var(--border);
}
.elig-detail:last-child{ border-bottom:none; }

/* ---- Coming-soon placeholder ---- */
.coming-soon-card{
  text-align:center;
  padding:60px 40px;
  background:var(--card);
  border-radius:14px;
  border:1px solid var(--border);
  box-shadow:var(--shadow);
}
.coming-soon-card .cs-icon{
  width:60px; height:60px;
  border-radius:16px;
  display:flex; align-items:center; justify-content:center;
  margin:0 auto 16px;
  background:var(--blue-light);
}
.coming-soon-card .cs-icon svg{ width:28px; height:28px; stroke:var(--blue); }
.coming-soon-card h3{ font-size:20px; font-weight:700; color:var(--text); margin:0 0 8px 0; }
.coming-soon-card p{ color:var(--muted); font-size:13px; }

/* ---- Criteria toggle popup ---- */
.criteria-popup{ border-color:#d6e4ff !important; background:linear-gradient(135deg,#f8faff,#ffffff) !important; }
.criteria-types-grid{ display:grid; grid-template-columns:1fr 1fr; gap:12px; margin:8px 0 14px; }
.criteria-type-section{ background:#f8fafc; border-radius:10px; padding:12px; border:1px solid var(--border); }
.criteria-type-title{ font-size:12.5px; font-weight:700; color:var(--blue); margin-bottom:8px; padding-bottom:6px; border-bottom:1px solid var(--border); }
.criteria-type-section .criteria-item{ display:flex; align-items:flex-start; gap:8px; padding:3px 0; }
.criteria-type-section .criteria-icon svg{ width:12px; height:12px; stroke:var(--green); flex-shrink:0; margin-top:2px; }
.criteria-type-section .criteria-desc{ font-size:11.5px; color:var(--text); line-height:1.4; }
.common-criteria-section{ margin-top:12px; padding-top:12px; border-top:1px solid var(--border); }
.common-criteria-title{ font-size:11px; font-weight:700; color:var(--muted); margin-bottom:8px; text-transform:uppercase; letter-spacing:0.5px; }
.common-tags{ display:flex; flex-wrap:wrap; gap:6px; }
.common-tag{ background:var(--blue-light); color:var(--blue); padding:3px 10px; border-radius:20px; font-size:11px; font-weight:600; }

/* ---- Loan product 2-up grid ---- */
.product-cards{ display:grid; grid-template-columns:repeat(2,1fr); gap:14px; margin-top:8px; }
.product-card{ background:var(--card); border-radius:12px; padding:18px 20px; border:1px solid var(--border); box-shadow:var(--shadow); }
.product-card h4{ margin:0 0 6px; font-size:14px; font-weight:700; color:var(--text); }
.product-card .p-amount{ font-size:18px; font-weight:800; color:var(--blue); margin:4px 0; }
.product-card .p-rate{ font-size:12px; color:var(--green); font-weight:600; }
.product-card .p-tenure{ font-size:12px; color:var(--muted); margin-top:2px; }
.product-card .p-desc{ font-size:11px; color:var(--muted); margin-top:6px; display:block; }

/* ---- Document checklist ---- */
.doc-section-title{ font-size:13px; font-weight:700; color:var(--text); margin:10px 0 6px; padding-left:8px; border-left:3px solid var(--blue); }
.doc-list{ list-style:none; padding:0; margin:0 0 12px; }
.doc-list li{ display:flex; align-items:center; gap:8px; font-size:12.5px; color:#334155; padding:5px 0; border-bottom:1px solid #f0f4f9; }
.doc-list li:last-child{ border-bottom:none; }
.doc-list li svg{ width:12px; height:12px; stroke:var(--blue); flex-shrink:0; }

/* ---- Info row (rates, EMI) ---- */
.info-note{ font-size:11px; color:var(--muted-light); margin-top:12px; font-style:italic; }

/* ---- Header columns card (hdr-left marker) ---- */
div[data-testid="stHorizontalBlock"]:has(.hdr-left){
  background:white !important;
  border-radius:14px !important;
  padding:10px 20px !important;
  border:1px solid var(--border) !important;
  box-shadow:var(--shadow) !important;
  margin-bottom:20px !important;
  align-items:center !important;
  min-height:60px !important;
}
div[data-testid="stHorizontalBlock"]:has(.hdr-left) [data-testid="column"]{
  padding-top:0 !important;
  padding-bottom:0 !important;
  display:flex !important;
  align-items:center !important;
}
.hdr-left{
  display:flex;
  flex-direction:column;
  justify-content:center;
  padding:4px 0;
}
.hdr-left .page-title{ margin:0 0 3px 0; line-height:1.2; }
.hdr-left .subtitle{ margin:0; line-height:1.3; }
div[data-testid="stHorizontalBlock"]:has(.hdr-left) div[data-testid="stButton"] button{
  border:1px solid var(--border) !important;
  border-radius:8px !important;
  background:white !important;
  color:#475569 !important;
  font-size:12.5px !important;
  font-weight:600 !important;
  height:36px !important;
  padding:4px 10px !important;
  box-shadow:var(--shadow) !important;
  white-space:nowrap !important;
  overflow:hidden !important;
  text-overflow:ellipsis !important;
}
div[data-testid="stHorizontalBlock"]:has(.hdr-left) div[data-testid="stButton"] button:hover{
  background:#f8fafc !important;
  border-color:var(--blue) !important;
  color:var(--blue) !important;
}

/* ---- Popup overlay card ---- */
.popup-card{
  background:white;
  border-radius:12px;
  border:1px solid var(--border);
  box-shadow:0 8px 30px rgba(11,26,51,0.14);
  padding:14px 16px;
  margin-bottom:12px;
  max-width:400px;
  margin-left:auto;
}
.popup-head{
  font-size:13.5px;
  font-weight:700;
  color:var(--text);
  margin-bottom:10px;
  padding-bottom:8px;
  border-bottom:1px solid var(--border);
}
/* Notifications */
.notif-item{
  display:flex; align-items:flex-start; gap:10px;
  padding:8px 0; border-bottom:1px solid #f0f4f9;
}
.notif-item:last-child{ border-bottom:none; }
.notif-dot{ width:8px; height:8px; border-radius:50%; background:var(--blue); flex-shrink:0; margin-top:5px; }
.notif-title{ font-size:12.5px; font-weight:600; color:var(--text); }
.notif-time{ font-size:11px; color:var(--muted-light); margin-top:1px; }
/* Profile popup */
.profile-info-row{ display:flex; align-items:center; gap:14px; padding:10px 0 14px; border-bottom:1px solid var(--border); margin-bottom:10px; }
.profile-avatar-lg{ width:48px; height:48px; border-radius:50%; background:linear-gradient(135deg,#1a5be8,#1348b8); color:white; font-size:18px; font-weight:700; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.profile-name{ font-size:14px; font-weight:700; color:var(--text); }
.profile-role-badge{ font-size:11px; color:var(--muted); display:block; margin-top:2px; }
.profile-detail-row{ display:flex; justify-content:space-between; padding:5px 0; font-size:12.5px; border-bottom:1px solid #f8fafc; }
.profile-detail-row .pdr-label{ color:var(--muted); font-weight:500; }
.profile-detail-row .pdr-value{ color:var(--text); font-weight:600; }

/* ---- Auth tab buttons (session_state driven, no st.tabs double-click issue) ---- */
div[data-testid="stHorizontalBlock"]:has(.auth-tab-active) div[data-testid="stButton"] button[kind="primary"]{
  border-bottom:2px solid var(--blue) !important;
  border-radius:6px 6px 0 0 !important;
  background:var(--blue-light) !important;
  color:var(--blue) !important;
}
div[data-testid="stHorizontalBlock"]:has(.auth-tab-active) div[data-testid="stButton"] button[kind="secondary"]{
  border-bottom:2px solid transparent !important;
  border-radius:6px 6px 0 0 !important;
  background:transparent !important;
  color:var(--muted) !important;
  box-shadow:none !important;
  border-top:none !important;
  border-left:none !important;
  border-right:none !important;
}
"""


DARK_CSS = """
:root{
  --bg:#0F172A;
  --card:#1E293B;
  --border:#334155;
  --text:#FFFFFF;
  --muted:#CBD5E1;
  --muted-light:#94A3B8;
  --blue:#3B82F6;
  --blue-light:#1E3A5F;
  --green:#22C55E;
  --purple:#8B5CF6;
  --orange:#F59E0B;
  --shadow:0 4px 16px rgba(0,0,0,0.5);
}
/* App shell */
.stApp{ background:var(--bg) !important; color:var(--text) !important; }
/* Sidebar */
section[data-testid="stSidebar"]{ background:#0F172A !important; border-right:1px solid #334155 !important; }
.brand{ background:linear-gradient(135deg,#1E293B,#0F172A) !important; }
.brand-text{ color:#FFFFFF !important; }
.brand-text .sub{ color:#CBD5E1 !important; }
.system-status{ background:#1E293B !important; border-color:#334155 !important; }
.system-status .ss-title{ color:#3B82F6 !important; }
.system-status .ss-body{ color:#CBD5E1 !important; }
/* Sidebar nav buttons */
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button{ color:#CBD5E1 !important; background:transparent !important; border:none !important; box-shadow:none !important; }
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button:hover{ background:#1E293B !important; color:#FFFFFF !important; }
section[data-testid="stSidebar"] div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button[kind="primary"]{ background:#1E3A5F !important; color:#3B82F6 !important; border-right:3px solid #3B82F6 !important; }
/* Sidebar collapse/expand button */
section[data-testid="stSidebar"] div[data-testid="stVerticalBlock"] > div[data-testid="stElementContainer"]:last-child div[data-testid="stButton"] button{ background:#1E293B !important; color:#CBD5E1 !important; border:1px solid #334155 !important; }
/* Header */
div[data-testid="stHorizontalBlock"]:has(.hdr-left){ background:#1E293B !important; border-color:#334155 !important; }
div[data-testid="stHorizontalBlock"]:has(.hdr-left) div[data-testid="stButton"] button{ background:#1E293B !important; border-color:#334155 !important; color:#CBD5E1 !important; }
div[data-testid="stHorizontalBlock"]:has(.hdr-left) div[data-testid="stButton"] button:hover{ background:#334155 !important; color:#FFFFFF !important; border-color:#3B82F6 !important; }
.page-title{ color:#FFFFFF !important; }
.subtitle{ color:#CBD5E1 !important; }
/* Cards */
.card{ background:#1E293B !important; border-color:#334155 !important; }
.card-head h3{ color:#FFFFFF !important; }
.card-head p{ color:#CBD5E1 !important; }
.card-icon svg{ stroke:#3B82F6; }
/* Policy topics */
.topic{ background:#1E293B !important; border-left-color:#3B82F6 !important; color:#FFFFFF !important; }
.topic small{ color:#CBD5E1 !important; }
.source-strip{ color:#CBD5E1 !important; }
/* Question chip buttons */
div[data-testid="stButton"] button[kind="secondary"]{ background:#1E293B !important; color:#CBD5E1 !important; border-color:#334155 !important; }
div[data-testid="stButton"] button[kind="secondary"]:hover{ background:#1E3A5F !important; color:#FFFFFF !important; border-color:#3B82F6 !important; box-shadow:0 0 8px rgba(59,130,246,0.4) !important; }
/* Suggested/recent question label */
.pq-label{ color:#94A3B8 !important; }
/* Search input */
div[data-testid="stTextInput"] > div > div > input{ background:#1E293B !important; color:#FFFFFF !important; border:1px solid #334155 !important; }
div[data-testid="stTextInput"] > div > div > input::placeholder{ color:#94A3B8 !important; }
div[data-testid="stTextInput"] > div > div > input:focus{ border-color:#3B82F6 !important; box-shadow:0 0 0 2px rgba(59,130,246,0.3) !important; }
div[data-testid="stNumberInput"] > div > div > input{ background:#1E293B !important; color:#FFFFFF !important; border-color:#334155 !important; }
/* Forms */
div[data-testid="stForm"]{ background:#1E293B !important; border-color:#334155 !important; }
/* Loan & product cards */
.loan-card{ background:#1E293B !important; border-color:#334155 !important; }
.loan-card h4{ color:#FFFFFF !important; }
.loan-card .amount{ color:#3B82F6 !important; }
.loan-card .tenure,.loan-card .p-desc{ color:#CBD5E1 !important; }
.product-card{ background:#1E293B !important; border-color:#334155 !important; }
.product-card h4{ color:#FFFFFF !important; }
.product-card .p-desc{ color:#CBD5E1 !important; }
/* API response */
.api-response{ background:#1E293B !important; border-color:#334155 !important; }
.api-answer-text{ color:#FFFFFF !important; }
.api-citations{ border-top-color:#334155 !important; }
.citation-tag{ background:#1E3A5F !important; color:#3B82F6 !important; }
/* Eligibility */
.criteria-item{ background:#1E293B !important; border-color:#334155 !important; }
.criteria-item strong{ color:#FFFFFF !important; }
.criteria-desc{ color:#CBD5E1 !important; }
.criteria-type-section{ background:#243447 !important; border-color:#334155 !important; }
.criteria-type-title{ color:#3B82F6 !important; border-bottom-color:#334155 !important; }
.common-tag{ background:#1E3A5F !important; color:#3B82F6 !important; }
.elig-detail{ color:#FFFFFF !important; border-bottom-color:#334155 !important; }
/* Rates */
.rate-item{ border-bottom-color:#334155 !important; }
.rate-item .label{ color:#CBD5E1 !important; }
.rate-item .value{ color:#FFFFFF !important; }
/* Doc list */
.doc-section-title{ color:#FFFFFF !important; border-left-color:#3B82F6 !important; }
.doc-list li{ color:#CBD5E1 !important; border-bottom-color:#334155 !important; }
/* Popups */
.popup-card{ background:#1E293B !important; border-color:#334155 !important; }
.popup-head{ color:#FFFFFF !important; border-bottom-color:#334155 !important; }
.notif-title{ color:#FFFFFF !important; }
.notif-time{ color:#94A3B8 !important; }
.profile-name{ color:#FFFFFF !important; }
.profile-role-badge{ color:#CBD5E1 !important; }
.profile-detail-row{ border-bottom-color:#334155 !important; }
.pdr-label{ color:#CBD5E1 !important; }
.pdr-value{ color:#FFFFFF !important; }
/* Process steps */
.process-step .step-num{ background:#1E3A5F !important; color:#3B82F6 !important; }
/* Coming soon */
.coming-soon-card{ background:#1E293B !important; border-color:#334155 !important; }
.coming-soon-card h3{ color:#FFFFFF !important; }
.coming-soon-card p{ color:#CBD5E1 !important; }
/* Footer */
.footer{ color:#94A3B8 !important; border-top-color:#334155 !important; }
/* Main blocks */
.block-container{ background:var(--bg) !important; }
"""

COLLAPSED_SIDEBAR_CSS = """
/* Override the sidebar-width variable — all var(--sidebar-w) usages update automatically */
:root { --sidebar-w: 64px; }
section[data-testid="stSidebar"]{
  width: 64px !important;
  min-width: 64px !important;
  max-width: 64px !important;
  overflow: hidden !important;
  padding: 12px 6px !important;
}
/* Inner sidebar containers must also be constrained */
section[data-testid="stSidebar"] > div,
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] > div {
  width: 64px !important;
  min-width: 64px !important;
  max-width: 64px !important;
  overflow: hidden !important;
  padding-left: 0 !important;
  padding-right: 0 !important;
  box-sizing: border-box !important;
}
div[data-testid="stAppViewContainer"] {
  padding-left: 64px !important;
}
"""


def load_css():
    st.markdown(f'<style>{CSS}</style>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Startup backend readiness
# ---------------------------------------------------------------------------

_MAX_API_RETRIES  = 5
_API_RETRY_DELAY  = 2   # seconds between retries
_API_CONN_TIMEOUT = 4   # seconds for the health-check request


def _startup_health_check():
    """Try once; update session state. Returns True/False/None (None = still retrying)."""
    if st.session_state.get("api_ready") is True:
        return True
    if st.session_state.get("api_ready") is False:
        return False

    try:
        resp = requests.get(f"{API_BASE_URL}/health", timeout=_API_CONN_TIMEOUT)
        resp.raise_for_status()
        st.session_state["api_ready"]        = True
        st.session_state["api_retry_count"]  = 0
        return True
    except Exception:
        pass

    attempt = st.session_state.get("api_retry_count", 0)
    if attempt >= _MAX_API_RETRIES - 1:
        st.session_state["api_ready"] = False
        return False

    st.session_state["api_retry_count"] = attempt + 1
    return None  # still retrying


def _show_startup_screen(is_failed: bool = False) -> None:
    """Render a professional loading or failure card (no sidebar/header)."""
    attempt = st.session_state.get("api_retry_count", 0)
    title   = "Service Temporarily Unavailable" if is_failed else "LoanAdvisor AI"
    msg     = (
        "LoanAdvisor AI services are currently unavailable. Please try again in a few moments."
        if is_failed else
        f"Connecting to LoanAdvisor AI services\u2026 (attempt {attempt} of {_MAX_API_RETRIES})"
    )

    # Spinner only for loading state — inline style avoids indented code-block in Markdown
    spinner = (
        ""
        if is_failed else
        "<style>@keyframes _spin{to{transform:rotate(360deg)}}</style>"
        "<div style='width:44px;height:44px;border:4px solid #e8edf4;"
        "border-top-color:#1a5be8;border-radius:50%;"
        "animation:_spin 0.9s linear infinite;margin:0 auto 20px;'></div>"
    )

    bank_icon = (
        "<svg viewBox='0 0 24 24' fill='none' stroke='#fff' stroke-width='2'"
        " stroke-linecap='round' stroke-linejoin='round' style='width:30px;height:30px;'>"
        "<path d='M3 21h18'/><path d='M5 21V10'/>"
        "<path d='M19 21V10'/><path d='M12 21V10'/>"
        "<path d='M3 10l9-6 9 6'/></svg>"
    )

    # No indentation inside the f-string — prevents Markdown treating lines as code blocks
    html = (
        "<div style='min-height:80vh;display:flex;align-items:center;justify-content:center;'>"
        "<div style='background:#fff;border-radius:20px;padding:52px 56px;"
        "border:1px solid #e8edf4;box-shadow:0 8px 40px rgba(11,26,51,0.09);"
        "max-width:460px;width:100%;text-align:center;'>"
        f"<div style='width:68px;height:68px;border-radius:18px;"
        f"background:linear-gradient(135deg,#1a5be8,#1348b8);"
        f"display:flex;align-items:center;justify-content:center;"
        f"margin:0 auto 22px;'>{bank_icon}</div>"
        f"<div style='font-size:22px;font-weight:800;color:#0b1a33;margin-bottom:6px;'>{title}</div>"
        f"{spinner}"
        f"<div style='font-size:14px;color:#5a6d86;line-height:1.6;margin-top:8px;'>{msg}</div>"
        "</div></div>"
    )
    st.markdown(html, unsafe_allow_html=True)

    if is_failed:
        if st.button("\U0001f504  Try Again", key="startup_retry_btn"):
            st.session_state.pop("api_ready", None)
            st.session_state["api_retry_count"] = 0
            st.rerun()


# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------

def check_api_health():
    try:
        resp = requests.get(f"{API_BASE_URL}/health", timeout=3)
        resp.raise_for_status()
        return True, resp.json()
    except requests.exceptions.ConnectionError:
        return False, "Backend offline"
    except Exception as e:
        return False, str(e)


def ask_policy_question(question):
    try:
        resp = requests.post(
            f"{API_BASE_URL}/ask-policy-question",
            json={"question": question},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        answer = (
            data.get("answer")
            or data.get("response")
            or data.get("result")
            or "No answer returned."
        )
        sources = (
            data.get("sources")
            or data.get("citations")
            or data.get("retrieved_sources")
            or []
        )
        return True, answer, sources
    except requests.exceptions.ConnectionError:
        return False, "Unable to connect to the policy assistant service. Please check if the API server is running.", []
    except requests.exceptions.Timeout:
        return False, "The request timed out. Please try again.", []
    except Exception:
        return False, "An unexpected error occurred. Please try again.", []


def check_eligibility(payload):
    try:
        resp = requests.post(
            f"{API_BASE_URL}/check-eligibility",
            json=payload,
            timeout=30,
        )
        resp.raise_for_status()
        return True, resp.json()
    except requests.exceptions.ConnectionError:
        return False, {}
    except requests.exceptions.Timeout:
        return False, {}
    except Exception:
        return False, {}


def rebuild_index():
    """Admin only: triggers knowledge-base rebuild."""
    try:
        resp = requests.post(f"{API_BASE_URL}/rebuild-index", timeout=120)
        resp.raise_for_status()
        return True, resp.json()
    except Exception as e:
        return False, str(e)


def get_metrics():
    """Admin only: fetches system metrics."""
    try:
        resp = requests.get(f"{API_BASE_URL}/metrics", timeout=10)
        resp.raise_for_status()
        return True, resp.json()
    except Exception as e:
        return False, str(e)


# ---------------------------------------------------------------------------
# UI helpers
# ---------------------------------------------------------------------------

def sparkline(points, color):
    w, h, pad = 200, 28, 3
    n = len(points)
    step = (w - 2 * pad) / (n - 1)
    lo, hi = min(points), max(points)
    rng = (hi - lo) or 1
    coords = []
    for i, p in enumerate(points):
        x = pad + i * step
        y = pad + (1 - (p - lo) / rng) * (h - 2 * pad)
        coords.append(f"{x:.1f},{y:.1f}")
    path = " ".join(coords)
    area = f"{pad},{h-pad} " + path + f" {w-pad},{h-pad}"
    return (
        f'<svg class="spark" viewBox="0 0 {w} {h}" preserveAspectRatio="none">'
        f'<polyline points="{area}" fill="{color}" opacity="0.10" stroke="none"/>'
        f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'</svg>'
    )


def _render_citations(sources):
    if not sources:
        return ""
    tags = " ".join(f"<span class='citation-tag'>{s}</span>" for s in sources)
    return (
        f"<div class='api-citations'>{ICONS['shield']} "
        f"<strong>Sources:</strong> {tags}</div>"
    )


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

def sidebar():
    active = st.session_state.get("active_page", "AI Policy Assistant")
    collapsed = st.session_state.get("sidebar_collapsed", False)

    with st.sidebar:
        if collapsed:
            # Collapsed: only the expand button is visible
            if st.button("\u00bb", key="expand_sidebar_btn", use_container_width=True, help="Expand sidebar"):
                st.session_state["sidebar_collapsed"] = False
                st.rerun()
        else:
            # Brand row: logo on left, « collapse button on right
            c_brand, c_toggle = st.columns([5, 1])
            with c_brand:
                st.markdown(
                    f"<div class='brand'>"
                    f"<div class='brand-icon'>{ICONS['bank']}</div>"
                    f"<div class='brand-text'>LoanAdvisor AI"
                    f"<span class='sub'>Intelligent Banking Assistant</span></div>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
            with c_toggle:
                if st.button("\u00ab", key="collapse_sidebar_btn", use_container_width=True, help="Collapse sidebar"):
                    st.session_state["sidebar_collapsed"] = True
                    st.rerun()

            # Icon (HTML, visual) + real Streamlit button (functional) per menu item
            for i, (label, icon_name) in enumerate(MENU):
                is_active = active == label
                icon_color = "var(--blue)" if is_active else "#475569"
                icon_bg = "background:var(--blue-light);" if is_active else ""
                c_icon, c_btn = st.columns([1, 5])
                with c_icon:
                    st.markdown(
                        f"<div style='height:38px;display:flex;align-items:center;"
                        f"justify-content:center;color:{icon_color};{icon_bg}"
                        f"border-radius:8px 0 0 8px;pointer-events:none;'>"
                        f"<span style='width:17px;height:17px;display:inline-flex;"
                        f"align-items:center;'>{ICONS[icon_name]}</span></div>",
                        unsafe_allow_html=True,
                    )
                with c_btn:
                    if st.button(
                        label,
                        key=f"nav_{i}",
                        type="primary" if is_active else "secondary",
                        use_container_width=True,
                    ):
                        st.session_state["active_page"] = label
                        st.rerun()

            st.markdown("<div class='sidebar-spacer'></div>", unsafe_allow_html=True)
            st.markdown(
                f"<div class='system-status'>{ICONS['shield']}"
                f"<div><div class='ss-title'>Secure &amp; Compliant</div>"
                f"<div class='ss-body'>Your data is protected with bank-grade security.</div>"
                f"</div></div>",
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Header: notifications, profile/login, and page title
# ---------------------------------------------------------------------------

_NOTIFICATIONS = [
    ("New Home Loan Policy Updated",        "2 hours ago"),
    ("Personal Loan Criteria Updated",      "1 day ago"),
    ("Banking SOP Updated",                 "2 days ago"),
    ("Interest Rate Information Revised",   "3 days ago"),
]

_PAGE_META = {
    "AI Policy Assistant": ("Policy Workspace \u2756", "BFS loan guidance grounded in approved reference documents"),
    "Eligibility Check":   ("Eligibility Check \u2756",  "Check your loan eligibility instantly"),
}


def _render_notification_popup():
    if _NOTIFICATIONS:
        notif_html = "".join(
            f"<div class='notif-item'><div class='notif-dot'></div>"
            f"<div><div class='notif-title'>{title}</div>"
            f"<div class='notif-time'>{time}</div></div></div>"
            for title, time in _NOTIFICATIONS
        )
    else:
        notif_html = "<div style='font-size:13px;color:var(--muted);padding:8px 0;'>No new notifications</div>"
    st.markdown(
        f"<div class='popup-card'>"
        f"<div class='popup-head'>Notifications</div>"
        f"{notif_html}</div>",
        unsafe_allow_html=True,
    )
    if st.button("\u2715 Close", key="close_notif_btn"):
        st.session_state["show_notifications"] = False
        st.rerun()


def _render_profile_popup():
    is_logged_in = st.session_state.get("is_logged_in", False)
    user = st.session_state.get("current_user") or {}

    if is_logged_in and user:
        full_name = user.get("full_name", "User")
        email     = user.get("email", "")
        username  = user.get("username", "")
        role      = user.get("role", "Loan Advisor")
        initials  = "".join(p[0].upper() for p in full_name.split()[:2])
        detail_rows = "".join(
            f"<div class='profile-detail-row'>"
            f"<span class='pdr-label'>{lbl}</span>"
            f"<span class='pdr-value'>{val}</span></div>"
            for lbl, val in [("Name", full_name), ("Email", email),
                             ("Username", username), ("Role", role)] if val
        )
        st.markdown(
            f"<div class='popup-card'>"
            f"<div class='popup-head'>Profile Information</div>"
            f"<div class='profile-info-row'>"
            f"<div class='profile-avatar-lg'>{initials}</div>"
            f"<div><div class='profile-name'>{full_name}</div>"
            f"<span class='profile-role-badge'>{role}</span></div></div>"
            f"{detail_rows}</div>",
            unsafe_allow_html=True,
        )
        if st.button("Logout", key="logout_btn"):
            st.session_state.is_logged_in = False
            st.session_state.current_user = None
            st.session_state.auth_mode = "login"
            st.session_state.show_profile = False
            st.rerun()
        if user.get("is_admin", False):
            st.divider()
            if st.button("Rebuild Knowledge Base", key="rebuild_btn"):
                with st.spinner("Rebuilding..."):
                    ok, result = rebuild_index()
                st.success("Rebuild complete.") if ok else st.error(f"Failed: {result}")
            if st.button("View Metrics", key="metrics_btn"):
                ok, data = get_metrics()
                st.json(data) if ok else st.error(f"Failed: {data}")
    else:
        auth_mode = st.session_state.get("auth_mode", "login")
        st.markdown("<div class='popup-card'><div class='popup-head'>Account</div>", unsafe_allow_html=True)

        # Tab buttons — st.rerun() forces immediate rerender so button type matches the displayed form
        st.markdown("<div class='auth-tab-active'></div>", unsafe_allow_html=True)
        tc1, tc2 = st.columns(2)
        with tc1:
            if st.button("Login", key="tab_login_btn", use_container_width=True,
                         type="primary" if auth_mode == "login" else "secondary"):
                st.session_state.auth_mode = "login"
                st.rerun()
        with tc2:
            if st.button("Sign Up", key="tab_signup_btn", use_container_width=True,
                         type="primary" if auth_mode == "signup" else "secondary"):
                st.session_state.auth_mode = "signup"
                st.rerun()

        # Re-read after possible tab click on this run
        auth_mode = st.session_state.get("auth_mode", "login")

        if st.session_state.get("_signup_msg") and auth_mode == "login":
            st.success(st.session_state.pop("_signup_msg"))

        if auth_mode == "login":
            with st.form("login_form"):
                login_id  = st.text_input("Username or Email", placeholder="Enter username or email")
                login_pwd = st.text_input("Password", type="password", placeholder="Enter password")
                submitted = st.form_submit_button("Login", use_container_width=True, type="primary")
            if submitted:
                users = st.session_state.get("users", {})
                candidate = users.get(login_id)
                if candidate is None:
                    candidate = next(
                        (u for u in users.values() if u["email"] == login_id.strip().lower()),
                        None,
                    )
                if candidate is None and login_id in ("admin", "admin@bank.com") and \
                        login_pwd == os.getenv("ADMIN_PASSWORD", "admin123"):
                    candidate = {"full_name": "Admin", "email": "admin@bank.com",
                                 "username": "admin", "role": "Loan Advisor",
                                 "is_admin": True, "password": ""}
                if candidate and candidate["password"] == login_pwd:
                    st.session_state.is_logged_in = True
                    st.session_state.current_user = candidate
                    st.session_state.show_profile = False
                    st.rerun()
                else:
                    st.error("Invalid username/email or password.")

        else:
            with st.form("signup_form"):
                su_name  = st.text_input("Full Name",         placeholder="Enter your full name")
                su_email = st.text_input("Email Address",     placeholder="Enter your email address")
                su_uname = st.text_input("Username",          placeholder="Choose a username")
                su_pwd   = st.text_input("Password",          type="password", placeholder="Create a password")
                st.caption("ℹ️ Password must be 8+ chars with uppercase, lowercase, number and special character.")
                su_pwd2  = st.text_input("Confirm Password",  type="password", placeholder="Re-enter your password")
                submitted = st.form_submit_button("Create Account", use_container_width=True, type="primary")
            if submitted:
                errs   = []
                name_s  = su_name.strip()
                email_s = su_email.strip().lower()
                uname_s = su_uname.strip()

                if not name_s:                           errs.append("Full Name is required.")
                elif len(name_s) < 3:                   errs.append("Full Name must be at least 3 characters.")

                if not email_s:                          errs.append("Email is required.")
                elif not re.match(r"^[\w.\-+]+@[\w\-]+\.[a-zA-Z]{2,}$", email_s):
                                                         errs.append("Enter a valid email address.")

                if not uname_s:                          errs.append("Username is required.")
                elif len(uname_s) < 5:                  errs.append("Username must be at least 5 characters.")
                elif len(uname_s) > 20:                 errs.append("Username must be at most 20 characters.")
                elif not re.match(r"^\w+$", uname_s):  errs.append("Username must contain only letters, numbers and underscore.")

                if not su_pwd:                           errs.append("Password is required.")
                elif len(su_pwd) < 8:                   errs.append("Password must be at least 8 characters.")
                elif not (re.search(r"[A-Z]", su_pwd) and re.search(r"[a-z]", su_pwd)
                          and re.search(r"\d", su_pwd) and re.search(r"[^A-Za-z0-9]", su_pwd)):
                                                         errs.append("Password must contain uppercase, lowercase, number and special character.")

                if su_pwd and su_pwd2 and su_pwd != su_pwd2:
                    errs.append("Passwords do not match.")

                if not errs:
                    users = st.session_state.get("users", {})
                    if any(u["email"] == email_s for u in users.values()):
                        errs.append("An account with this email already exists.")
                    if uname_s.lower() in {k.lower() for k in users}:
                        errs.append("This username is already taken.")

                if errs:
                    for msg in errs:
                        st.error(msg)
                else:
                    new_user = {"full_name": name_s, "email": email_s,
                                "username": uname_s, "password": su_pwd,
                                "role": "Loan Advisor", "is_admin": False}
                    users = st.session_state.get("users", {})
                    users[uname_s] = new_user
                    st.session_state.users     = users
                    st.session_state.auth_mode = "login"
                    st.session_state["_signup_msg"] = "Account created successfully. Please log in."
                    st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)


def header():
    active = st.session_state.get("active_page", "AI Policy Assistant")
    title, subtitle = _PAGE_META.get(active, ("LoanAdvisor AI \u2756", ""))

    is_logged_in = st.session_state.get("is_logged_in", False)
    user = st.session_state.get("current_user") or {}
    if is_logged_in and user:
        full_name = user.get("full_name", "User")
        initials  = "".join(p[0].upper() for p in full_name.split()[:2])
        role      = user.get("role", "Loan Advisor")
    else:
        full_name, initials, role = "Admin", "MS", "Loan Advisor"

    is_dark = st.session_state.get("theme_mode") == "dark"
    theme_icon = "\u2600\ufe0f" if is_dark else "\U0001f319"
    theme_help = "Switch to Light Mode" if is_dark else "Switch to Dark Mode"

    h_title, h_bell, h_theme, h_profile = st.columns([5, 1, 1, 2])
    with h_title:
        st.markdown(
            f"<div class='hdr-left'>"
            f"<div class='page-title'>{title}</div>"
            f"<div class='subtitle'>{subtitle}</div></div>",
            unsafe_allow_html=True,
        )
    with h_bell:
        if st.button("\U0001f514", key="bell_btn", use_container_width=True, help="Notifications"):
            st.session_state["show_notifications"] = not st.session_state.get("show_notifications", False)
            st.session_state["show_profile"] = False
            st.rerun()
    with h_theme:
        if st.button(theme_icon, key="theme_btn", use_container_width=True, help=theme_help):
            st.session_state["theme_mode"] = "light" if is_dark else "dark"
            st.rerun()
    with h_profile:
        if st.button(
            f"{initials}  {full_name}",
            key="profile_btn",
            use_container_width=True,
            help=f"{full_name} | {role}",
        ):
            st.session_state["show_profile"] = not st.session_state.get("show_profile", False)
            st.session_state["show_notifications"] = False
            st.rerun()

    if st.session_state.get("show_notifications"):
        _render_notification_popup()
    if st.session_state.get("show_profile"):
        _render_profile_popup()


# ---------------------------------------------------------------------------
# Page: AI Policy Assistant
# ---------------------------------------------------------------------------

_DEFAULT_QUESTIONS = [
    "What documents are required for a home loan?",
    "What are the eligibility criteria for a personal loan?",
    "Compare home loan rate bands.",
    "Explain foreclosure conditions.",
]

def page_assistant():
    recent = st.session_state.get("recent_questions", [])
    display_qs = recent if recent else _DEFAULT_QUESTIONS
    qs_label = "Recent Questions" if recent else "Suggested Questions"

    st.markdown("<div class='main-panels'>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='card assistant-feature'>"
        f"<div class='card-head'>"
        f"<div class='card-icon' style='background:#f0ebff;color:#6c3bd6'>{ICONS['sparkle']}</div>"
        "<div><h3>AI Policy Assistant</h3>"
        "<p>Clear, policy-aligned answers across the full loan journey</p></div></div>"
        f"<div class='source-strip'>{ICONS['shield']} "
        "Grounded in 9 BFS loan policy and product references</div></div>",
        unsafe_allow_html=True,
    )

    ask_col, btn_col = st.columns([11, 1])
    with ask_col:
        question = st.text_input(
            "Policy question",
            placeholder="Ask about eligibility, rates, documents, or repayment...",
            key="policy_question",
            label_visibility="collapsed",
        )
    with btn_col:
        ask_clicked = st.button("→", key="ask_btn", use_container_width=True, help="Ask")

    st.markdown(f"<div class='pq-label'>{qs_label}</div>", unsafe_allow_html=True)
    chip_cols = st.columns(2)
    chip_clicked = None
    for i, q in enumerate(display_qs[:4]):
        with chip_cols[i % 2]:
            if st.button(q, key=f"chip_{i}", use_container_width=True):
                chip_clicked = q

    final_question = chip_clicked or (question if ask_clicked and question else None)

    if final_question:
        recent_list = st.session_state.get("recent_questions", [])
        if final_question in recent_list:
            recent_list.remove(final_question)
        recent_list.insert(0, final_question)
        st.session_state["recent_questions"] = recent_list[:5]

        with st.spinner("Fetching answer..."):
            ok, answer, sources = ask_policy_question(final_question)

        if ok:
            st.markdown(
                f"<div class='api-response'>"
                f"<div class='api-answer-text'>{answer}</div>"
                f"{_render_citations(sources)}</div>",
                unsafe_allow_html=True,
            )
        else:
            st.error(answer)

    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page: Eligibility Check
# ---------------------------------------------------------------------------

_CRITERIA_BY_TYPE = {
    "Home Loan": [
        "Age generally between 21 and 60 years",
        "Stable monthly income required",
        "Good credit score improves approval chances",
        "Existing EMI affects repayment capacity",
        "Property and document verification are required",
        "Final approval depends on bank policy and underwriting checks",
    ],
    "Personal Loan": [
        "Stable income source required",
        "Credit score should be within acceptable range",
        "Existing EMI and obligations affect FOIR",
        "Employment type and repayment history matter",
        "Final approval depends on bank policy",
    ],
    "Car Loan": [
        "Applicant should have regular income",
        "Credit score and repayment history are considered",
        "Vehicle quotation or invoice may be required",
        "Existing obligations affect eligibility",
        "Final approval depends on bank policy",
    ],
    "Education Loan": [
        "Admission or course details may be required",
        "Co-applicant income may be considered",
        "Loan amount and repayment capacity matter",
        "Documents and policy checks are required",
    ],
}

_COMMON_FACTORS = [
    "Age", "Monthly income", "Credit score", "Existing EMI",
    "Loan amount", "Loan tenure", "Loan type",
    "FOIR / repayment capacity", "Document verification",
]


def _render_criteria_card():
    sections_html = ""
    for loan_type, items in _CRITERIA_BY_TYPE.items():
        rows = "".join(
            f"<div class='criteria-item'>"
            f"<span class='criteria-icon'>{ICONS['check-circle']}</span>"
            f"<span class='criteria-desc'>{c}</span></div>"
            for c in items
        )
        sections_html += (
            f"<div class='criteria-type-section'>"
            f"<div class='criteria-type-title'>{loan_type}</div>"
            f"{rows}</div>"
        )
    common_tags = "".join(
        f"<span class='common-tag'>{f}</span>" for f in _COMMON_FACTORS
    )
    st.markdown(
        f"<div class='card criteria-popup'>"
        f"<div class='card-head'>"
        f"<div class='card-icon' style='background:#e8f5e9;color:#0f973d'>{ICONS['shield']}</div>"
        "<div><h3>Eligibility Criteria</h3>"
        "<p>Key factors that determine your loan eligibility, by loan type</p></div></div>"
        f"<div class='criteria-types-grid'>{sections_html}</div>"
        "<div class='common-criteria-section'>"
        "<div class='common-criteria-title'>Common Eligibility Factors Assessed</div>"
        f"<div class='common-tags'>{common_tags}</div></div></div>",
        unsafe_allow_html=True,
    )


def page_eligibility():
    if "show_criteria" not in st.session_state:
        st.session_state["show_criteria"] = False

    h_col, btn_col = st.columns([3, 1])
    with h_col:
        st.markdown(
            "<p style='font-size:13px;color:var(--muted);margin:0 0 12px;'>"
            "Check basic loan eligibility based on income, credit score, "
            "existing EMI and loan amount.</p>",
            unsafe_allow_html=True,
        )
    with btn_col:
        toggle_label = "\u25b2 Hide Criteria" if st.session_state["show_criteria"] else "View Eligibility Criteria"
        if st.button(toggle_label, key="criteria_toggle_btn", use_container_width=True):
            st.session_state["show_criteria"] = not st.session_state["show_criteria"]
            st.rerun()

    if st.session_state["show_criteria"]:
        _render_criteria_card()

    # Form card header
    st.markdown(
        f"<div class='card'><div class='card-head'>"
        f"<div class='card-icon' style='background:#e8effd;color:#1a5be8'>{ICONS['user']}</div>"
        "<div><h3>Check Your Eligibility</h3>"
        "<p>Fill in your details to get an instant eligibility assessment</p></div></div></div>",
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        full_name       = st.text_input("Full Name", placeholder="Enter your full name", key="e_name")
        age             = st.number_input("Age", min_value=18, max_value=80, value=30, step=1, key="e_age")
        monthly_income  = st.number_input("Monthly Income (\u20b9)", min_value=0, value=50000, step=1000, key="e_income")
        existing_emi    = st.number_input("Existing Monthly EMI (\u20b9)", min_value=0, value=0, step=500, key="e_emi")
        employment_type = st.selectbox("Employment Type", ["Salaried", "Self-Employed", "Business Owner", "Professional"], key="e_emp")
    with c2:
        loan_type    = st.selectbox("Loan Type", ["Home Loan", "Personal Loan", "Vehicle Loan", "Education Loan"], key="e_loan")
        loan_amount  = st.number_input("Requested Loan Amount (\u20b9)", min_value=0, value=500000, step=10000, key="e_amount")
        credit_score = st.number_input("Credit Score", min_value=300, max_value=900, value=720, step=1, key="e_credit")
        tenure_years = st.number_input("Loan Tenure (Years)", min_value=1, max_value=30, value=5, step=1, key="e_tenure")

    if st.button("Check Eligibility \u2192", key="elig_btn", use_container_width=True):
        payload = {
            "full_name":       full_name,
            "age":             int(age),
            "monthly_income":  monthly_income,
            "credit_score":    int(credit_score),
            "existing_emi":    existing_emi,
            "employment_type": employment_type,
            "loan_type":       loan_type,
            "loan_amount":     loan_amount,
            "tenure_years":    int(tenure_years),
        }
        with st.spinner("Checking eligibility..."):
            ok, data = check_eligibility(payload)

        if not ok:
            st.error("Unable to connect to the eligibility service. Please check if the API server is running.")
        else:
            eligible_val   = data.get("eligible") or data.get("status") or data.get("decision") or "Review Required"
            reason         = data.get("reason") or data.get("message") or ""
            recommendation = data.get("recommendation") or ""
            foir           = data.get("foir") or ""
            risk_grade     = data.get("risk_grade") or ""

            ev = str(eligible_val).lower()
            if "not" in ev or "reject" in ev or "ineligible" in ev:
                badge_color, badge_bg, badge_text = "#e84545", "#fef2f2", "Not Eligible \u2717"
            elif "eligible" in ev or "approved" in ev or ev == "yes" or ev == "true":
                badge_color, badge_bg, badge_text = "#0f973d", "#e8f5e9", "Eligible \u2713"
            else:
                badge_color, badge_bg, badge_text = "#e8851a", "#fff7ed", "Review Required"

            details = ""
            if reason:         details += f"<div class='elig-detail'><strong>Reason:</strong> {reason}</div>"
            if recommendation: details += f"<div class='elig-detail'><strong>Recommendation:</strong> {recommendation}</div>"
            if foir:           details += f"<div class='elig-detail'><strong>FOIR:</strong> {foir}</div>"
            if risk_grade:     details += f"<div class='elig-detail'><strong>Risk Grade:</strong> {risk_grade}</div>"

            st.markdown(
                f"<div class='api-response'>"
                f"<div class='elig-badge' style='background:{badge_bg};color:{badge_color};'>"
                f"{badge_text}</div>"
                f"{details}</div>",
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Page: Loan Products
# ---------------------------------------------------------------------------

_LOAN_PRODUCTS = [
    ("Home Loan",      "home",   "Up to \u20b95 Crore",  "8.5% \u2013 9.5% p.a.",  "Up to 30 years", "Purchase or construction of residential property"),
    ("Personal Loan",  "user",   "Up to \u20b950 Lakh",  "10.5% \u2013 14% p.a.",  "Up to 7 years",  "Unsecured loan for personal financial needs"),
    ("Vehicle Loan",   "cpu",    "Up to \u20b91 Crore",  "9% \u2013 11% p.a.",     "Up to 7 years",  "Financing for new or used four-wheelers"),
    ("Education Loan", "doc",    "Up to \u20b975 Lakh",  "8% \u2013 10% p.a.",     "Up to 15 years", "Higher education in India or abroad"),
]


def page_loan_products():
    cards_html = "".join(
        f"<div class='product-card'>"
        f"<div style='display:flex;align-items:center;gap:10px;margin-bottom:6px;'>"
        f"<span style='width:30px;height:30px;border-radius:8px;background:var(--blue-light);display:flex;align-items:center;justify-content:center;flex-shrink:0;'>"
        f"<span style='color:var(--blue);'>{ICONS[icon_key]}</span></span>"
        f"<h4 style='margin:0;'>{name}</h4></div>"
        f"<div class='p-amount'>{limit}</div>"
        f"<div class='p-rate'>{rate}</div>"
        f"<div class='p-tenure'>{tenure}</div>"
        f"<span class='p-desc'>{desc}</span>"
        f"</div>"
        for name, icon_key, limit, rate, tenure, desc in _LOAN_PRODUCTS
    )
    st.markdown(
        f"<div class='card'><div class='card-head'>"
        f"<div class='card-icon' style='background:#e8effd;color:#1a5be8'>{ICONS['folder']}</div>"
        "<div><h3>Loan Products</h3>"
        "<p>Key highlights of available loan offerings</p></div></div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(f"<div class='product-cards'>{cards_html}</div>", unsafe_allow_html=True)
    st.markdown(
        "<p class='info-note'>Rates and limits are indicative. Final terms are subject to bank policy and applicant profile.</p>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Page: Document Checklist
# ---------------------------------------------------------------------------

_DOC_CHECKLIST = {
    "Common Documents (All Loans)": [
        "Identity proof (Aadhaar / PAN / Passport / Voter ID)",
        "Address proof (Aadhaar / Utility bill / Rent agreement)",
        "Recent passport-size photographs",
        "Duly filled and signed loan application form",
    ],
    "Income Documents \u2014 Salaried": [
        "Last 3 months salary slips",
        "Last 6 months bank statements",
        "Form 16 or last 2 years ITR",
        "Employment letter or HR confirmation",
    ],
    "Income Documents \u2014 Self-Employed / Business": [
        "Last 2\u20133 years ITR with computation",
        "Audited financials or P&L and balance sheet",
        "GST registration and returns (if applicable)",
        "Business proof (registration, licence, etc.)",
    ],
    "Property Documents (Home Loan)": [
        "Sale deed or agreement to sell",
        "Property registration documents",
        "Approved building plan and NOC",
        "Property tax receipts",
    ],
    "Vehicle / Education Loan": [
        "Vehicle: proforma invoice / quotation from dealer",
        "Education: admission letter, fee structure, course details",
        "Co-applicant income documents (if applicable)",
    ],
}


def page_document_checklist():
    st.markdown(
        f"<div class='card'><div class='card-head'>"
        f"<div class='card-icon' style='background:#e8effd;color:#1a5be8'>{ICONS['doc']}</div>"
        "<div><h3>Document Checklist</h3>"
        "<p>Required documents for your loan application</p></div></div></div>",
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    items = list(_DOC_CHECKLIST.items())
    for idx, (section, docs) in enumerate(items):
        li_html = "".join(
            f"<li>{ICONS['check-circle']}{doc}</li>" for doc in docs
        )
        html = (
            f"<div class='doc-section-title'>{section}</div>"
            f"<ul class='doc-list'>{li_html}</ul>"
        )
        with cols[idx % 2]:
            st.markdown(html, unsafe_allow_html=True)
    st.markdown(
        "<p class='info-note'>Exact document requirements may vary based on loan type, applicant profile, and bank policy.</p>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Page: Rates & Fees
# ---------------------------------------------------------------------------

_RATES = [
    ("Home Loan",                "8.5% \u2013 9.5% p.a."),
    ("Personal Loan",            "10.5% \u2013 14% p.a."),
    ("Vehicle Loan",             "9% \u2013 11% p.a."),
    ("Education Loan",           "8% \u2013 10% p.a."),
]
_FEES = [
    ("Processing Fee",           "0.5% \u2013 1% of loan amount"),
    ("Prepayment Charges",       "Nil for floating rate loans"),
    ("Late Payment Penalty",     "2% per month on overdue amount"),
    ("Documentation Charges",    "As applicable per policy"),
    ("Legal / Valuation Charges","Applicable for home loans"),
    ("Stamp Duty / Registration","As per state regulations"),
]


def page_rates_fees():
    rate_items = "".join(
        f"<div class='rate-item'><span class='label'>{label}</span><span class='value'>{val}</span></div>"
        for label, val in _RATES
    )
    fee_items = "".join(
        f"<div class='rate-item'><span class='label'>{label}</span><span class='value'>{val}</span></div>"
        for label, val in _FEES
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f"<div class='card'><div class='card-head'>"
            f"<div class='card-icon' style='background:#e8effd;color:#1a5be8'>{ICONS['badge']}</div>"
            "<div><h3>Interest Rates</h3><p>Indicative annual rates</p></div></div>"
            f"<div class='rates-grid'>{rate_items}</div></div>",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"<div class='card'><div class='card-head'>"
            f"<div class='card-icon' style='background:#fff7ed;color:#e8851a'>{ICONS['percent']}</div>"
            "<div><h3>Fees &amp; Charges</h3><p>Applicable charges overview</p></div></div>"
            f"<div class='rates-grid'>{fee_items}</div></div>",
            unsafe_allow_html=True,
        )
    st.markdown(
        "<p class='info-note'>Rates and fees are indicative and subject to change. Final terms are confirmed at the time of sanction.</p>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Page: EMI & Repayment
# ---------------------------------------------------------------------------

def page_emi_repayment():
    highlights = [
        ("EMI Formula", "EMI = P \u00d7 r \u00d7 (1+r)\u207f / ((1+r)\u207f \u2212 1)",    "P = Principal, r = monthly rate, n = tenure in months"),
        ("Part Payment", "Allowed after the lock-in period for most loan types",            "Reduces outstanding principal and total interest outgo"),
        ("Foreclosure",  "Pre-closure of loan before tenure end",                           "Check applicable charges and notice period with the bank"),
        ("ECS / NACH",   "EMI deducted automatically via ECS or NACH mandate",              "Ensure sufficient balance in your registered account"),
    ]
    cards_html = "".join(
        f"<div class='loan-card'>"
        f"<h4>{title}</h4>"
        f"<div style='font-size:13px;font-weight:700;color:var(--blue);margin:6px 0 2px;'>{value}</div>"
        f"<div style='font-size:11.5px;color:var(--muted);'>{note}</div>"
        f"</div>"
        for title, value, note in highlights
    )
    st.markdown(
        f"<div class='card'><div class='card-head'>"
        f"<div class='card-icon' style='background:#e8effd;color:#1a5be8'>{ICONS['percent']}</div>"
        "<div><h3>EMI &amp; Repayment Guide</h3>"
        "<p>Key concepts about equated monthly instalments and repayment options</p></div></div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(f"<div class='loan-products'>{cards_html}</div>", unsafe_allow_html=True)
    st.markdown(
        "<p class='info-note'>Use an EMI calculator or speak to a loan advisor for precise repayment projections.</p>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Page: Application Status
# ---------------------------------------------------------------------------

def page_application_status():
    steps = [
        ("Application",    "Submit your loan application with required documents"),
        ("Verification",   "Bank verifies documents and applicant details"),
        ("Credit Check",   "Credit bureau check and internal credit assessment"),
        ("Sanction",       "Loan sanction letter issued with approved terms"),
        ("Disbursement",   "Loan amount credited to your account"),
    ]
    steps_html = "".join(
        f"<div class='process-step'>"
        f"<div class='step-num'>{i+1}</div>"
        f"<div class='step-label'><strong>{title}</strong><br/>"
        f"<span style='font-size:10px;color:var(--muted);'>{desc}</span></div>"
        f"</div>"
        + ("<div class='process-arrow'>\u203a</div>" if i < len(steps) - 1 else "")
        for i, (title, desc) in enumerate(steps)
    )
    st.markdown(
        f"<div class='card'><div class='card-head'>"
        f"<div class='card-icon' style='background:#e8effd;color:#1a5be8'>{ICONS['clock']}</div>"
        "<div><h3>Application Process</h3>"
        "<p>Typical stages in a loan application</p></div></div>"
        f"<div class='process-flow'>{steps_html}</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"<div class='card'><div class='card-head'>"
        f"<div class='card-icon' style='background:#f0ebff;color:#6c3bd6'>{ICONS['bell']}</div>"
        "<div><h3>Track Your Application</h3>"
        "<p>For real-time application status, contact your branch or relationship manager</p></div></div></div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Page: Policy References
# ---------------------------------------------------------------------------

_POLICY_REFS = [
    ("BFS-LA-001", "Loan Products Overview",           "Home, personal, education, and vehicle loans"),
    ("BFS-LA-002", "Policy and Approval Guidelines",   "Underwriting, deviations, and reconsideration"),
    ("BFS-LA-003", "Eligibility and Credit Assessment","Income, obligations, score, and risk rules"),
    ("BFS-LA-004", "KYC and Documentation",            "Identity, income, and verification checklist"),
    ("BFS-LA-005", "Rates and Repayment",              "Pricing bands, EMI, part payment, foreclosure"),
    ("BFS-LA-006", "Application and Disbursement",     "Processing, sanction, and disbursement steps"),
    ("BFS-LA-007", "Compliance and Regulatory",        "RBI guidelines and internal compliance norms"),
    ("BFS-LA-008", "Customer Grievances",              "Escalation matrix and redressal process"),
    ("BFS-LA-009", "Special Schemes",                  "Priority sector and government-linked schemes"),
]


def page_policy_references():
    topics_html = "".join(
        f"<div class='topic'>{ref_id} &mdash; {title}<small>{desc}</small></div>"
        for ref_id, title, desc in _POLICY_REFS
    )
    st.markdown(
        f"<div class='card'><div class='card-head'>"
        f"<div class='card-icon' style='background:#e8f5e9;color:#0f973d'>{ICONS['shield']}</div>"
        "<div><h3>Policy Reference Library</h3>"
        "<p>BFS loan policy and product reference documents</p></div></div>"
        f"<section class='policy-library'>"
        f"<div class='topic-grid'>{topics_html}</div></section></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p class='info-note'>For detailed policy documents, contact your branch or use the AI Policy Assistant.</p>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

def footer():
    st.markdown(
        "<div class='footer'>\u00a9 2024 Bank. All rights reserved.</div>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    load_css()

    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "AI Policy Assistant"
    if "recent_questions" not in st.session_state:
        st.session_state["recent_questions"] = []
    if "is_logged_in" not in st.session_state:
        st.session_state.is_logged_in = False
    if "current_user" not in st.session_state:
        st.session_state.current_user = None
    if "users" not in st.session_state:
        st.session_state.users = {}  # keyed by username
    if "auth_mode" not in st.session_state:
        st.session_state.auth_mode = "login"
    if "show_notifications" not in st.session_state:
        st.session_state.show_notifications = False
    if "show_profile" not in st.session_state:
        st.session_state.show_profile = False
    if "theme_mode" not in st.session_state:
        st.session_state["theme_mode"] = "light"
    if "sidebar_collapsed" not in st.session_state:
        st.session_state["sidebar_collapsed"] = False
    if "api_ready" not in st.session_state:
        st.session_state["api_ready"] = None
    if "api_retry_count" not in st.session_state:
        st.session_state["api_retry_count"] = 0

    # Inject dark mode or collapsed sidebar CSS after base CSS
    if st.session_state.get("theme_mode") == "dark":
        st.markdown(f"<style>{DARK_CSS}</style>", unsafe_allow_html=True)
    if st.session_state.get("sidebar_collapsed"):
        st.markdown(f"<style>{COLLAPSED_SIDEBAR_CSS}</style>", unsafe_allow_html=True)

    # Non-blocking API check: app always loads; banner shown if backend is unreachable
    if st.session_state["api_ready"] is None:
        try:
            resp = requests.get(f"{API_BASE_URL}/health", timeout=2)
            resp.raise_for_status()
            st.session_state["api_ready"] = True
        except Exception:
            st.session_state["api_ready"] = False

    if st.session_state["api_ready"] is False:
        st.markdown(
            "<div style='background:#fff3cd;border:1px solid #ffc107;border-radius:8px;"
            "padding:8px 14px;margin-bottom:12px;font-size:12.5px;color:#856404;'>"
            "⚠️ AI assistant and eligibility features require the backend service. "
            "Static pages are available below."
            "</div>",
            unsafe_allow_html=True,
        )

    sidebar()
    header()

    _routing = {
        "AI Policy Assistant": page_assistant,
        "Eligibility Check":   page_eligibility,
    }
    _routing.get(st.session_state["active_page"], page_assistant)()

    footer()


if __name__ == "__main__":
    main()
