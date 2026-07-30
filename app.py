# app.py
import streamlit as st

st.set_page_config(page_title="LoanAdvisor AI", layout="wide", initial_sidebar_state="expanded")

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
    ("Loan Products", "folder"),
    ("Eligibility Check", "user"),
    ("Document Checklist", "doc"),
    ("Rates & Fees", "badge"),
  ("EMI & Repayment", "percent"),
  ("Application Status", "clock"),
  ("Policy References", "shield"),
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
[data-testid="collapsedControl"],
button[kind="header"]{
  display:none !important;
}

div[data-testid="stAppViewContainer"] {
  margin-left: 0 !important;
  padding-left: var(--sidebar-w) !important;
  width: 100% !important;
  box-sizing: border-box !important;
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
"""


def load_css():
    st.markdown(f'<style>{CSS}</style>', unsafe_allow_html=True)


def sparkline(points, color):
    """Render a tiny static SVG sparkline given a list of y-values (0-100)."""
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


def sidebar():
    with st.sidebar:
        st.markdown(
            f"<div class='brand'>"
            f"<div class='brand-icon'>{ICONS['bank']}</div>"
            f"<div class='brand-text'>LoanAdvisor AI<span class='sub'>Intelligent Banking Assistant</span></div>"
            f"</div>",
            unsafe_allow_html=True,
        )
        rows = "".join(
            f"<div class='menu-item{' active' if i == 0 else ''}'>{ICONS[icon_name]}<span>{label}</span></div>"
            for i, (label, icon_name) in enumerate(MENU)
        )
        st.markdown(f"<div class='menu'>{rows}</div>", unsafe_allow_html=True)
        st.markdown("<div class='sidebar-spacer'></div>", unsafe_allow_html=True)
        st.markdown(
            f"<div class='system-status'>{ICONS['shield']}"
            f"<div><div class='ss-title'>Secure &amp; Compliant</div>"
            f"<div class='ss-body'>Your data is protected with bank-grade security.</div></div></div>",
            unsafe_allow_html=True,
        )


def header():
    st.markdown(
        "<div class='content-header'>"
    "<div><div class='page-title'>Policy Workspace <span class='wave'>✦</span></div>"
    "<div class='subtitle'>BFS loan guidance grounded in approved reference documents</div></div>"
        f"<div class='user-area'><div class='icon-btn'>{ICONS['bell']}<span class='dot'></span></div>"
        f"<div class='user-chip'><div class='avatar'>MS</div><div class='user-meta'><div class='username'>Admin</div><span class='role'>Loan Advisor</span></div>{ICONS['chevron-down']}</div></div></div>",
        unsafe_allow_html=True,
    )


def main_panels():
    chips = [
        "Compare home-loan rate bands",
        "Check eligibility and FOIR rules",
        "What documents are required?",
        "Explain foreclosure conditions",
    ]
    chips_html = "".join(f"<div class='chip'>{chip}{ICONS['arrow-right']}</div>" for chip in chips)
    topics = [
        ("Loan products", "Home, personal, education, and vehicle loans"),
        ("Policy and approval", "Underwriting, deviations, and reconsideration"),
        ("Eligibility and credit", "Income, obligations, score, and risk rules"),
        ("KYC and documents", "Identity, income, and verification checklist"),
        ("Rates and repayment", "Pricing bands, EMI, part payment, foreclosure"),
        ("Application support", "Processing, sanction, disbursement, and status"),
    ]
    topics_html = "".join(
        f"<div class='topic'>{title}<small>{description}</small></div>"
        for title, description in topics
    )
    st.markdown("<div class='main-panels'>", unsafe_allow_html=True)
    st.markdown(
        f"<div class='card assistant-feature'><div class='card-head'>"
        f"<div class='card-icon' style='background:#f0ebff;color:#6c3bd6'>{ICONS['sparkle']}</div>"
        "<div><h3>AI Policy Assistant</h3><p>Clear, policy-aligned answers across the full loan journey</p></div></div>"
        f"<div class='source-strip'>{ICONS['shield']} Grounded in 9 BFS loan policy and product references</div>"
        f"<div class='assistant-input'><input class='assist-input' placeholder='Ask about eligibility, rates, documents, or repayment...'/><button class='assist-btn'>{ICONS['send']}</button></div>"
        f"<div class='pq-label'>Suggested policy questions</div><div class='chips'>{chips_html}</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<section class='policy-library'><div class='library-head'><h3>Reference coverage</h3>"
        "<span>BFS-LA-001 to BFS-LA-009</span></div>"
        f"<div class='topic-grid'>{topics_html}</div></section>",
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


def footer():
    st.markdown(
        "<div class='footer'>© 2024 Bank. All rights reserved.</div>",
        unsafe_allow_html=True,
    )


def main():
    load_css()
    sidebar()
    header()
    main_panels()
    footer()


if __name__ == "__main__":
    main()