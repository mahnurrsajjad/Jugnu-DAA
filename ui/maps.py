"""Draws the city, the danger level of each road and Jugnu's route on a real map."""
import folium
from branca.element import Element
from folium.plugins import AntPath

from .mascot import mascot_svg, as_img

ROUTE = "#6E66E8"
SAFE = "#2F80ED"
LOW, MID, HIGH, BLOCKED = "#B9BDD3", "#E8A33D", "#E5603F", "#D93A5B"

# tiny white glyphs drawn inside the safe-zone markers
GLYPH = {
    "hospital": '<path d="M5 2h2v3h3v2H7v3H5V7H2V5h3z" fill="#fff"/>',
    "shelter": '<path d="M6 1.5 1.5 6H3v4.5h6V6h1.5z" fill="#fff"/>',
}


def _risk_colour(r):
    if r >= 0.7:
        return HIGH
    if r >= 0.4:
        return MID
    return LOW


def _marker(p, safe, is_end):
    if p.is_safe_zone:
        size = 30 if is_end else 24
        bg = SAFE if safe else "#B4B7C7"
        halo = "0 0 0 6px rgba(47,128,237,.18)," if is_end else ""
        glyph = GLYPH.get(p.kind, "")
        return (f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{bg};border:2px solid #fff;'
                f'display:flex;align-items:center;justify-content:center;'
                f'box-shadow:{halo}0 1px 4px rgba(31,35,64,.25);">'
                f'<svg width="{size-10}" height="{size-10}" viewBox="0 0 12 12">{glyph}</svg></div>'), size
    size = 14
    edge = HIGH if p.kind == "industrial" else "#1F2340"
    return (f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:#fff;'
            f'border:3px solid {edge};box-shadow:0 1px 3px rgba(31,35,64,.25)"></div>'), size


def build_map(graph, disaster, route=None, start=None, old_route=None):
    lats = [p.lat for p in graph.places.values()]
    lons = [p.lon for p in graph.places.values()]
    m = folium.Map(location=[sum(lats) / len(lats), sum(lons) / len(lons)], zoom_start=13.25,
                   tiles="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png",
                   attr="&copy; OpenStreetMap contributors &copy; CARTO", zoom_snap=0.25)
    bounds = [[min(lats), min(lons)], [max(lats), max(lons)]]
    # A map inside a hidden tab is drawn at size 0. Re-measure it whenever it becomes visible.
    m.get_root().html.add_child(Element(f"""<script>
      (function() {{
        var b = {bounds}, lastW = 0;
        setInterval(function() {{
          var mp = window["{m.get_name()}"];
          if (!mp) return;
          var w = mp.getContainer().clientWidth;
          if (w > 0 && w !== lastW) {{ lastW = w; mp.invalidateSize(); mp.fitBounds(b, {{padding: [28, 28]}}); }}
        }}, 250);
      }})();</script>"""))

    for road in graph.roads.values():
        a, b = graph.places[road.a], graph.places[road.b]
        pts = [[a.lat, a.lon], [b.lat, b.lon]]
        risk = road.risk.get(disaster, 0)
        tip = (f"{a.name} – {b.name}<br>{road.distance_km} km · traffic {int(road.traffic*100)}%"
               f" · danger {int(risk*100)}%")
        if road.blocked:
            folium.PolyLine(pts, color=BLOCKED, weight=4, dash_array="6 7", tooltip="Closed: " + tip).add_to(m)
        else:
            folium.PolyLine(pts, color=_risk_colour(risk), weight=4, opacity=0.85, tooltip=tip).add_to(m)

    if old_route and len(old_route) > 1:
        folium.PolyLine([[graph.places[n].lat, graph.places[n].lon] for n in old_route],
                        color="#8A8EA6", weight=5, opacity=0.7, dash_array="1 9",
                        tooltip="Previous route").add_to(m)

    for p in graph.places.values():
        if p.id == start:
            html = as_img(mascot_svg("happy", 64), 50)
            folium.Marker([p.lat, p.lon], tooltip=f"You are here: {p.name}",
                          icon=folium.DivIcon(html=html, icon_size=(50, 50), icon_anchor=(25, 38))).add_to(m)
            continue
        safe = p.safe_during(disaster)
        is_end = bool(route) and p.id == route[-1]
        html, size = _marker(p, safe, is_end)
        note = " · not safe in this disaster" if (p.is_safe_zone and not safe) else (" · safe zone" if safe else "")
        folium.Marker([p.lat, p.lon], tooltip=p.name + note,
                      icon=folium.DivIcon(html=html, icon_size=(size, size),
                                          icon_anchor=(size // 2, size // 2))).add_to(m)

    # the route goes last, so the places still show even if the animation plugin can't load
    if route and len(route) > 1:
        coords = [[graph.places[n].lat, graph.places[n].lon] for n in route]
        folium.PolyLine(coords, color=ROUTE, weight=14, opacity=0.18).add_to(m)
        folium.PolyLine(coords, color=ROUTE, weight=6, opacity=1).add_to(m)
        AntPath(coords, color=ROUTE, pulse_color="#FFFFFF", weight=6, delay=900,
                dash_array=[10, 24], opacity=0.9, tooltip="Jugnu's route").add_to(m)
    return m


LEGEND = f"""<div class="jg-legend">
<span><i class="jg-line" style="background:{ROUTE}"></i>Your route</span>
<span><i class="jg-line" style="background:{LOW}"></i>Low danger</span>
<span><i class="jg-line" style="background:{MID}"></i>Medium</span>
<span><i class="jg-line" style="background:{HIGH}"></i>High</span>
<span><i class="jg-line" style="background:{BLOCKED}"></i>Closed</span>
<span><i class="jg-dot" style="background:{SAFE}"></i>Safe zone</span>
<span><i class="jg-dot" style="background:#B4B7C7"></i>Unsafe right now</span>
</div>"""
