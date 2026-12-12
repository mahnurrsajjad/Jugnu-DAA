"""Jugnu the firefly: the app's mascot and logo, drawn as SVG."""
import base64

INK = "#1B1847"        # eyes / outlines
BODY = "#4B44B8"       # indigo body
BODY_EDGE = "#2E2A7A"
GOLD = "#FFB547"
GOLD_SOFT = "#FFE3A3"
HELMET = "#FF7A6B"
HELMET_RIM = "#C24E44"
WING = "#EEEDFE"
WING_EDGE = "#A9A4F5"

EYES = {
    "happy": (f'<path d="M47 58 Q52 52 57 58" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>'
              f'<path d="M63 58 Q68 52 73 58" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>'),
    "alert": (f'<circle cx="52" cy="57" r="5.5" fill="#fff"/><circle cx="68" cy="57" r="5.5" fill="#fff"/>'
              f'<circle cx="52" cy="57" r="3" fill="{INK}"/><circle cx="68" cy="57" r="3" fill="{INK}"/>'),
    "think": (f'<circle cx="52" cy="57" r="5" fill="#fff"/><circle cx="68" cy="57" r="5" fill="#fff"/>'
              f'<circle cx="54" cy="55" r="2.6" fill="{INK}"/><circle cx="70" cy="55" r="2.6" fill="{INK}"/>'),
}
MOUTH = {
    "happy": f'<path d="M53 66 Q60 73 67 66" stroke="{GOLD_SOFT}" stroke-width="2.6" fill="{GOLD_SOFT}" stroke-linecap="round"/>',
    "alert": f'<ellipse cx="60" cy="68" rx="3.5" ry="4" fill="{GOLD_SOFT}"/>',
    "think": f'<path d="M55 68 L65 67" stroke="{GOLD_SOFT}" stroke-width="2.6" stroke-linecap="round"/>',
}


def mascot_svg(mood="happy", size=120):
    mood = mood if mood in EYES else "happy"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="{size}" height="{size}">
  <circle cx="60" cy="88" r="30" fill="{GOLD}" opacity="0.18"/>
  <circle cx="60" cy="88" r="21" fill="{GOLD}" opacity="0.32"/>
  <ellipse cx="36" cy="42" rx="17" ry="10" fill="{WING}" stroke="{WING_EDGE}" stroke-width="2" transform="rotate(-28 36 42)" opacity="0.95"/>
  <ellipse cx="84" cy="42" rx="17" ry="10" fill="{WING}" stroke="{WING_EDGE}" stroke-width="2" transform="rotate(28 84 42)" opacity="0.95"/>
  <circle cx="60" cy="86" r="16" fill="{GOLD}"/>
  <circle cx="60" cy="86" r="9" fill="{GOLD_SOFT}"/>
  <circle cx="60" cy="58" r="22" fill="{BODY}"/>
  <circle cx="60" cy="58" r="22" fill="none" stroke="{BODY_EDGE}" stroke-width="2"/>
  <path d="M38 52 Q60 24 82 52 Z" fill="{HELMET}"/>
  <rect x="35" y="49" width="50" height="6" rx="3" fill="{HELMET_RIM}"/>
  <circle cx="60" cy="40" r="3.5" fill="{GOLD_SOFT}"/>
  <path d="M50 30 Q46 18 40 16" stroke="{BODY_EDGE}" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  <path d="M70 30 Q74 18 80 16" stroke="{BODY_EDGE}" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  <circle cx="40" cy="16" r="3.5" fill="{GOLD}"/><circle cx="80" cy="16" r="3.5" fill="{GOLD}"/>
  {EYES[mood]}
  {MOUTH[mood]}
  <circle cx="45" cy="64" r="3.2" fill="#FF9DB0" opacity="0.9"/>
  <circle cx="75" cy="64" r="3.2" fill="#FF9DB0" opacity="0.9"/>
</svg>'''


def logo_svg(width=260):
    m = mascot_svg("happy", 84).replace('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="84" height="84">',
                                        '<g transform="translate(0,2) scale(0.7)">').replace("</svg>", "</g>")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 88" width="{width}">
  {m}
  <text x="92" y="52" font-family="'Baloo 2', 'Nunito', sans-serif" font-size="44" font-weight="800" fill="#1F2340">Jugnu</text>
  <text x="94" y="74" font-family="'Nunito', sans-serif" font-size="13" fill="#B07A1E">a light through the dark</text>
</svg>'''


def as_img(svg, height=None, css=""):
    b64 = base64.b64encode(svg.encode()).decode()
    h = f"height:{height}px;" if height else ""
    return f'<img src="data:image/svg+xml;base64,{b64}" style="{h}{css}"/>'


def say(text, mood="happy", title="Jugnu"):
    """A speech bubble from Jugnu (HTML for st.markdown)."""
    return f'''<div class="jg-say">
  <div class="jg-say-face">{as_img(mascot_svg(mood), 78)}</div>
  <div class="jg-say-bubble jg-{mood}"><b>{title}:</b> {text}</div>
</div>'''
