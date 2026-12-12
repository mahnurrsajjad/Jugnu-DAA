"""Light, calm theme: warm off-white, white cards, firefly gold accent, soft indigo."""
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stMarkdown, p, li, label, input, textarea, button, td, th {
  font-family: 'Plus Jakarta Sans', sans-serif !important;
}
h1, h2, h3, h4 { font-family: 'Plus Jakarta Sans', sans-serif !important; font-weight: 700 !important;
  color:#1F2340; letter-spacing:-.2px; }
.stApp { background: #FAF8F3; }
.block-container { padding-top: 1.4rem; max-width: 1240px; }
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"], [data-testid="stDecoration"] { display: none; }

.jg-sub { color:#6B6F86; font-size:14px; margin-top:-4px; }
.jg-muted { color:#6B6F86; font-size:13px; }
.jg-ok { color:#2F7A55; font-weight:600; }

/* cards */
.jg-card { background:#FFFFFF; border:1px solid #ECE7DC; border-radius:16px; padding:16px 18px; margin-bottom:12px;
  box-shadow: 0 1px 2px rgba(31,35,64,.04); }
.jg-card h4 { margin:0 0 4px 0; font-size:17px; }
.jg-stat { background:#FFFFFF; border:1px solid #ECE7DC; border-radius:14px; padding:12px 14px; text-align:left; }
.jg-stat .n { font-size:26px; font-weight:700; color:#1F2340; line-height:1.15; }
.jg-stat .l { font-size:12.5px; color:#6B6F86; }
.jg-stat .bar { height:3px; width:28px; background:#E8A33D; border-radius:2px; margin-bottom:8px; }

/* speech bubble */
.jg-say { display:flex; align-items:center; gap:10px; margin: 2px 0 14px 0; }
.jg-say-face img { animation: jg-float 3.2s ease-in-out infinite; }
.jg-say-bubble { background:#FFFFFF; color:#1F2340; border:1px solid #ECE7DC; border-left:4px solid #E8A33D;
  border-radius:4px 14px 14px 4px; padding:11px 15px; font-size:14.5px; line-height:1.55; flex:1; }
.jg-say-bubble.jg-alert { border-left-color:#E5603F; background:#FFF8F5; }
.jg-say-bubble.jg-think { border-left-color:#6E66E8; }
.jg-say-bubble b:first-child { color:#6E66E8; }
@keyframes jg-float { 0%,100% { transform: translateY(0) } 50% { transform: translateY(-4px) } }

/* route steps */
.jg-steps { list-style:none; padding-left:0; margin:10px 0 6px; }
.jg-steps li { position:relative; padding:5px 0 12px 26px; border-left:2px solid #DCD8F7; margin-left:7px;
  color:#1F2340; font-size:14.5px; }
.jg-steps li:before { content:""; position:absolute; left:-7px; top:8px; width:12px; height:12px; border-radius:50%;
  background:#fff; border:2px solid #6E66E8; }
.jg-steps li:first-child:before { background:#E8A33D; border-color:#E8A33D; }
.jg-steps li.end:before { background:#2F80ED; border-color:#2F80ED; }
.jg-steps li.end { border-left-color: transparent; }
.jg-steps small { color:#6B6F86; }

/* people rows */
.jg-row { display:flex; align-items:center; gap:14px; background:#FFFFFF; border:1px solid #ECE7DC;
  border-radius:12px; padding:10px 14px; margin-bottom:8px; }
.jg-rank { font-size:15px; font-weight:700; color:#1F2340; background:#FBEFD9; width:32px; height:32px;
  border-radius:50%; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.jg-badge { border-radius:6px; padding:2px 8px; font-size:11.5px; font-weight:600; margin-left:4px; }
.b-injured { background:#FDECE7; color:#A63A1F; } .b-elderly { background:#EEEDFE; color:#3C3489; }
.b-children { background:#FCEFF5; color:#93305C; } .b-general { background:#EAF2FD; color:#245A9E; }
.jg-bar { height:5px; background:#F0ECE3; border-radius:4px; overflow:hidden; width:80px; margin-top:4px; }
.jg-bar span { display:block; height:100%; background:#E5603F; }

/* tabs */
.stTabs [role="tablist"] { gap:6px; flex-wrap:wrap; border-bottom:1px solid #ECE7DC !important; padding-bottom:8px; }
.stTabs [role="tab"] { background:transparent !important; border-radius:10px !important; padding:7px 16px !important;
  border:1px solid transparent !important; height:auto; }
.stTabs [role="tab"]:hover { background:#F3F0E8 !important; }
.stTabs [role="tab"][aria-selected="true"] { background:#1F2340 !important; }
.stTabs [role="tab"][aria-selected="true"] p { color:#FFFFFF !important; }
.stTabs [role="tab"] p { font-size:14.5px; font-weight:600; color:#4A4E68; }
.stTabs .react-aria-SelectionIndicator, .stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] { display:none !important; }

/* buttons */
.stButton > button, .stFormSubmitButton > button { border-radius:10px; font-weight:600; }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background:#1F2340; color:#fff; border-color:#1F2340; }
iframe { border-radius:16px; border:1px solid #ECE7DC !important; }
.jg-legend { margin-top:6px; }
.jg-legend span { margin-right:14px; font-size:12.5px; color:#4A4E68; white-space:nowrap; }
.jg-dot { display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:5px; vertical-align:-1px; }
.jg-line { display:inline-block; width:18px; height:4px; border-radius:2px; margin-right:5px; vertical-align:2px; }
</style>
"""
