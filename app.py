"""
Jugnu — Smart Evacuation Route Planner
CSC301 Design and Analysis of Algorithms project, COMSATS University Islamabad (Wah Campus)

Run:  streamlit run app.py
"""
import time

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from core.routing import dijkstra, a_star, floyd_warshall, floyd_lookup, brute_force
from core.traversal import bfs_reachable, dfs_reachable, cut_off_places
from core.priority import evacuation_order, GROUP_LABEL, GROUP_VALUE
from core.allocation import allocate_dp, allocate_greedy
from core.benchmark import routing_benchmark, allocation_benchmark
from data import db
from ui.mascot import logo_svg, as_img, say
from ui.maps import build_map, LEGEND
from ui.style import CSS

st.set_page_config(page_title="Jugnu · Evacuation Planner", page_icon="assets/jugnu_icon.png", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

DISASTER_LABEL = {"flood": "Flood", "fire": "Fire", "earthquake": "Earthquake"}
DISASTER_TIP = {
    "flood": "Stay away from low ground and roads near the nullah.",
    "fire": "Keep clear of the factories and the industrial area.",
    "earthquake": "Avoid old buildings and bridges, and head for open ground.",
}

# ---------------------------------------------------------------- state ----
db.init_db()
for key in ("blocked", "jam", "danger"):
    st.session_state.setdefault(key, set())


def city(disaster):
    """Load the graph from SQLite and apply the live changes the user made."""
    g = db.load_graph()
    for rid in st.session_state.blocked:
        g.roads[rid].blocked = True
    for rid in st.session_state.jam:
        g.roads[rid].traffic = 1.0
    for rid in st.session_state.danger:
        g.roads[rid].risk[disaster] = 1.0
    return g


def road_label(g, rid):
    r = g.roads[rid]
    return f"{g.places[r.a].name} ↔ {g.places[r.b].name}"


def timed(fn, *args):
    t = time.perf_counter()
    out = fn(*args)
    return out, (time.perf_counter() - t) * 1000


def show_map(m, height):
    """Render a folium map as a self-contained HTML block."""
    m.get_root().height = f"{height}px"
    components.html(m.get_root().render(), height=height + 4)


def html_table(df, num_cols=(), mono_cols=()):
    """Render a small DataFrame as a plain HTML table that stays readable in any theme."""
    import html as _h
    head = "".join(f"<th>{_h.escape(str(c))}</th>" for c in df.columns)
    rows = []
    for _, r in df.iterrows():
        cells = []
        for c in df.columns:
            cls = "num" if c in num_cols else ("mono" if c in mono_cols else "")
            cells.append(f'<td class="{cls}">{_h.escape(str(r[c]))}</td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    st.markdown(f'<table class="jg-table"><tr>{head}</tr>{"".join(rows)}</table>', unsafe_allow_html=True)


def stat(col, number, label):
    col.markdown(f'<div class="jg-stat"><div class="bar"></div><div class="n">{number}</div><div class="l">{label}</div></div>',
                 unsafe_allow_html=True)


def steps_html(g, path):
    items = []
    for i, n in enumerate(path):
        p = g.places[n]
        if i == 0:
            items.append(f"<li>Start at <b>{p.name}</b></li>")
        elif i == len(path) - 1:
            road = g.road_between(path[i - 1], n)
            items.append(f'<li class="end">Arrive at <b>{p.name}</b> <small>· {road.distance_km} km · safe zone</small></li>')
        else:
            road = g.road_between(path[i - 1], n)
            items.append(f"<li>Go to {p.name} <small>· {road.distance_km} km</small></li>")
    return '<ul class="jg-steps">' + "".join(items) + "</ul>"


# --------------------------------------------------------------- header ----
head_l, head_r = st.columns([3, 2])
with head_l:
    st.markdown(as_img(logo_svg(330), 110), unsafe_allow_html=True)
    st.markdown('<div class="jg-sub">Smart Evacuation Route Planner · Wah Cantt &amp; Taxila</div>',
                unsafe_allow_html=True)
with head_r:
    st.markdown('<div style="height:18px"></div>', unsafe_allow_html=True)
    base = db.load_graph()
    starts = {p.name: p.id for p in base.places.values() if not p.is_safe_zone}
    start_name = st.selectbox("Where are you?", list(starts),
                              index=list(starts).index("COMSATS Wah Campus"))
    disaster = st.segmented_control("What's happening?", list(DISASTER_LABEL),
                                    format_func=DISASTER_LABEL.get, default="flood") or "flood"

start = starts[start_name]
g = city(disaster)
targets = g.safe_zones(disaster)

tab_route, tab_live, tab_people, tab_fleet, tab_engine = st.tabs(
    ["Find my route", "Live updates", "Who goes first", "Send vehicles", "Under the hood"])

# ============================================================ 1. ROUTE =====
with tab_route:
    best, a_ms = timed(a_star, g, start, targets, disaster)
    col_map, col_info = st.columns([3, 2], gap="large")

    with col_map:
        show_map(build_map(g, disaster, best["path"], start), 500)
        st.markdown(LEGEND, unsafe_allow_html=True)

    with col_info:
        if not best["path"]:
            st.markdown(say("Oh no! There's no safe road left from here. Stay where you are and call "
                            "<b>Rescue 1122</b>. Your location is marked for the rescue team.", "alert"),
                        unsafe_allow_html=True)
        else:
            stats = g.path_stats(best["path"], disaster)
            dest = g.places[best["path"][-1]].name
            st.markdown(say(f"Don't worry, I've got you! <b>{dest}</b> is your safest place to go. "
                            f"{DISASTER_TIP[disaster]}"), unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            stat(c1, stats["distance_km"], "km away")
            stat(c2, f'{stats["minutes"]:.0f}', "minutes")
            stat(c3, f'{stats["safety"]}%', "safe")
            st.markdown(steps_html(g, best["path"]), unsafe_allow_html=True)

            with st.expander("Is this really the best route? Checked by 4 algorithms"):
                d, d_ms = timed(dijkstra, g, start, targets, disaster)
                table, f_build = timed(floyd_warshall, g, disaster)
                f, f_ms = timed(floyd_lookup, table, start, targets)
                b, b_ms = timed(brute_force, g, start, targets, disaster)
                rows = [
                    ("A* (main)", best, a_ms, "places checked"),
                    ("Dijkstra", d, d_ms, "places checked"),
                    ("Floyd–Warshall lookup", f, f_ms, "safe zones looked up"),
                    ("Brute force", b, b_ms, "full paths tried"),
                ]
                df = pd.DataFrame([{
                    "Algorithm": name, "Cost": round(r["cost"], 3),
                    "Work done": f'{r["explored"]} {what}', "Time (ms)": round(ms, 3),
                } for name, r, ms, what in rows])
                html_table(df, num_cols=("Cost", "Time (ms)"))
                if len({round(r["cost"], 6) for _, r, _, _ in rows}) == 1:
                    st.markdown('<span class="jg-ok">All four agree on the same cost, so this route is '
                                'the true best.</span>', unsafe_allow_html=True)
                st.caption(f"The Floyd–Warshall table was built once in {f_build:.2f} ms. After that, "
                           "every question is just a lookup.")

# ============================================================= 2. LIVE =====
with tab_live:
    all_roads = sorted(g.roads, key=lambda rid: road_label(g, rid))
    st.markdown(say("Things change fast on the ground. Tell me which roads are closed, jammed or more "
                    "dangerous now, and I'll find you a new way out right away.", "think"),
                unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        blocked = st.multiselect("Road closed", all_roads, default=sorted(st.session_state.blocked),
                                 format_func=lambda r: road_label(g, r), placeholder="Pick roads")
    with c2:
        jam = st.multiselect("Traffic jam", all_roads, default=sorted(st.session_state.jam),
                             format_func=lambda r: road_label(g, r), placeholder="Pick roads")
    with c3:
        danger = st.multiselect("Danger went up", all_roads, default=sorted(st.session_state.danger),
                                format_func=lambda r: road_label(g, r), placeholder="Pick roads")
    if (set(blocked), set(jam), set(danger)) != (st.session_state.blocked, st.session_state.jam,
                                                  st.session_state.danger):
        st.session_state.blocked, st.session_state.jam, st.session_state.danger = set(blocked), set(jam), set(danger)
        st.rerun()

    if st.button("Reset all roads"):
        st.session_state.blocked, st.session_state.jam, st.session_state.danger = set(), set(), set()
        st.rerun()

    clean = db.load_graph()                      # the city before any change
    before = a_star(clean, start, clean.safe_zones(disaster), disaster)
    reach, bfs_ms = timed(bfs_reachable, g, start)
    reach_dfs, dfs_ms = timed(dfs_reachable, g, start)
    stranded = cut_off_places(g)
    after = a_star(g, start, targets, disaster)
    changed = before["path"] != after["path"]

    col_map, col_info = st.columns([3, 2], gap="large")
    with col_map:
        show_map(build_map(g, disaster, after["path"], start, before["path"] if changed else None), 470)
        st.markdown(LEGEND + '<div class="jg-legend"><span><i class="jg-line" style="background:#8A8EA6">'
                    '</i>Previous route</span></div>', unsafe_allow_html=True)
    with col_info:
        st.markdown("#### Step 1 · Can you still reach safety?")
        safe_reachable = [t for t in targets if t in reach]
        if safe_reachable:
            st.markdown(f'<div class="jg-card">BFS checked <b>{len(reach)}</b> places in {bfs_ms:.3f} ms. '
                        f'<span class="jg-ok">Yes</span>, {len(safe_reachable)} safe zones can still be reached.'
                        f'<br><span class="jg-muted">DFS gave the same answer: {len(reach_dfs)} places, '
                        f'{dfs_ms:.3f} ms</span></div>', unsafe_allow_html=True)
        else:
            st.markdown(say("Your area is cut off from the rest of the city. No open road leads to a safe "
                            "zone. You need a helicopter or boat rescue, so call 1122 now.", "alert"),
                        unsafe_allow_html=True)
        if stranded:
            names = ", ".join(g.places[s].name for s in stranded)
            st.markdown(f'<div class="jg-card"><b>Cut-off places:</b> {names}</div>', unsafe_allow_html=True)

        st.markdown("#### Step 2 · Your new route")
        if after["path"]:
            s_new = g.path_stats(after["path"], disaster)
            if changed and before["path"]:
                s_old = clean.path_stats(before["path"], disaster)
                st.markdown(say(f"Route changed! Head to <b>{g.places[after['path'][-1]].name}</b> instead. "
                                f"{s_new['distance_km']} km, about {s_new['minutes']:.0f} min "
                                f"(it was {s_old['distance_km']} km before).", "alert"), unsafe_allow_html=True)
            else:
                st.markdown(say("Your old route is still the best one. Keep going!", "happy"),
                            unsafe_allow_html=True)
            st.markdown(steps_html(g, after["path"]), unsafe_allow_html=True)

# =========================================================== 3. PEOPLE =====
with tab_people:
    people = db.load_people()
    order = evacuation_order(people)
    left, right = st.columns([3, 2], gap="large")

    with right:
        st.markdown(say("We can't move everyone at once, so I make a fair line. Injured first, then the "
                        "elderly, then children, then everyone else. Whoever has less time moves up.", "think"),
                    unsafe_allow_html=True)
        with st.form("add_person", clear_on_submit=True):
            st.markdown("#### Add a group")
            name = st.text_input("Name", placeholder="Rehman family")
            grp = st.selectbox("Who are they?", list(GROUP_LABEL), format_func=GROUP_LABEL.get)
            place = st.selectbox("Where are they?", list(starts))
            cc1, cc2 = st.columns(2)
            count = cc1.number_input("How many people?", 1, 40, 3)
            minutes = cc2.number_input("Minutes left", 5, 180, 45, step=5)
            risk = st.slider("Danger at their location", 0, 100, 50, format="%d%%")
            if st.form_submit_button("Add to the line", type="primary"):
                if not name.strip():
                    st.error("Enter a name first.")
                else:
                    db.add_person(name.strip(), grp, starts[place], int(minutes), risk / 100, int(count))
                    st.rerun()

    with left:
        total = sum(p["count"] for p in people)
        st.markdown(f"#### Evacuation line · {len(people)} groups, {total} people")
        for i, p in enumerate(order, 1):
            c_row, c_btn = st.columns([12, 1])
            c_row.markdown(f'''<div class="jg-row">
  <div class="jg-rank">{i}</div>
  <div style="flex:1">
    <b>{p["name"]}</b> <span class="jg-badge b-{p["group"]}">{GROUP_LABEL[p["group"]]}</span><br>
    <span class="jg-muted">{g.places[p["place_id"]].name} · {p["count"]} people · {p["minutes_left"]} min left</span>
  </div>
  <div class="jg-muted" style="text-align:right">danger<div class="jg-bar"><span style="width:{int(p["risk"]*100)}%"></span></div></div>
</div>''', unsafe_allow_html=True)
            if c_btn.button("✕", key=f"del{p['id']}", help="Remove from the line"):
                db.delete_person(p["id"])
                st.rerun()

# ============================================================ 4. FLEET =====
with tab_fleet:
    people = db.load_people()
    vehicles = db.load_vehicles()
    table = floyd_warshall(g, disaster)                  # one O(V^3) build ...
    requests = []
    for p in people:
        drop = floyd_lookup(table, p["place_id"], targets)   # ... then instant lookups
        requests.append({"id": p["id"], "name": p["name"], "group": p["group"],
                         "place": g.places[p["place_id"]].name, "weight": p["count"],
                         "value": round(p["count"] * GROUP_VALUE[p["group"]] * (1 + p["risk"])),
                         "drop": g.places[drop["path"][-1]].name if drop["path"] else "Stranded"})

    seats = sum(v["capacity"] for v in vehicles)
    waiting = sum(r["weight"] for r in requests)
    st.markdown(say(f"We have <b>{len(vehicles)} vehicles</b> with <b>{seats} seats</b>, but "
                    f"<b>{waiting} people</b> are waiting. I'll make two plans and we'll see which one "
                    f"helps more people.", "think"), unsafe_allow_html=True)

    vc = st.columns(len(vehicles))
    for col, v in zip(vc, vehicles):
        col.markdown(f'<div class="jg-stat"><div class="bar"></div><div class="n">{v["capacity"]} <span style="font-size:14px;font-weight:500;color:#6B6F86">seats</span></div>'
                     f'<div class="l">{v["name"]}</div></div>', unsafe_allow_html=True)
    st.write("")

    dp = allocate_dp(requests, vehicles)
    gr = allocate_greedy(requests, vehicles)
    if dp["total_value"] == gr["total_value"]:
        winner = None
    else:
        winner = "dp" if dp["total_value"] > gr["total_value"] else "greedy"

    def plan_card(title, res, tag, note):
        crown = " · best" if tag == winner else ""
        html = [f'<div class="jg-card"><h4>{title}{crown}</h4><div class="jg-muted">{note}</div>'
                f'<p style="margin:8px 0"><b>{res["people_moved"]}</b> people moved · urgency score '
                f'<b>{res["total_value"]}</b> · {res["ms"]:.3f} ms</p>']
        for slot in res["plan"]:
            names = ", ".join(f'{r["name"]} ({r["weight"]}) → {r["drop"]}' for r in slot["picked"]) or "empty"
            html.append(f'<div style="margin:6px 0"><b>'
                        f'{slot["vehicle"]["name"]}</b> <span class="jg-muted">'
                        f'{slot["seats"]}/{slot["vehicle"]["capacity"]} seats</span><br>'
                        f'<span style="font-size:14px">{names}</span></div>')
        if res["left"]:
            html.append('<div class="jg-muted" style="margin-top:8px">Next trip: '
                        + ", ".join(r["name"] for r in res["left"]) + "</div>")
        html.append("</div>")
        return "".join(html)

    c1, c2 = st.columns(2, gap="large")
    c1.markdown(plan_card("Plan A · Dynamic Programming", dp, "dp",
                          "Merge sort, then a 0/1 knapsack for each vehicle: the best mix of groups per vehicle."),
                unsafe_allow_html=True)
    c2.markdown(plan_card("Plan B · Greedy", gr, "greedy",
                          "Seat the group with the highest score per seat first. Very fast."),
                unsafe_allow_html=True)

    diff = dp["total_value"] - gr["total_value"]
    if diff > 0:
        msg = f"DP covered {diff} more urgency points. For small cases, DP gives the better plan."
    elif diff < 0:
        msg = (f"This time Greedy is ahead by {-diff} points, because DP fills each vehicle on its own, "
               "not the whole fleet together. The full problem is NP-hard, which is why we compare both.")
    else:
        msg = "Both plans give the same result, but Greedy was faster. For a big city, Greedy is good enough."
    st.markdown(say(msg, "happy"), unsafe_allow_html=True)

    if dp["table"]:
        with st.expander("See the knapsack DP table (first vehicle)"):
            t = dp["table"]
            cap = t["vehicle"]["capacity"]
            labels = ["(none)"] + [f'{it["name"]} w={it["weight"]} v={it["value"]}' for it in t["items"]]
            df = pd.DataFrame(t["table"], index=labels, columns=[f"c={c}" for c in range(cap + 1)])
            st.caption(f'{t["vehicle"]["name"]}, capacity {cap}. dp[i][c] = max(dp[i-1][c], '
                       'dp[i-1][c-w] + v). The bottom-right cell is the best value.')
            st.dataframe(df, width="stretch")

# =========================================================== 5. ENGINE =====
with tab_engine:
    st.markdown(say("This is my engine room. Every feature runs on an algorithm, and every one of them is "
                    "written by hand, with no ready-made library.", "think"), unsafe_allow_html=True)
    algo = pd.DataFrame([
        ["Dijkstra", "Find my route", "Greedy", "O((V+E) log V)", "O(V)"],
        ["A* Search", "Find my route (main)", "Greedy + heuristic", "O((V+E) log V)", "O(V)"],
        ["Floyd–Warshall", "Drop-off point for each group", "Dynamic Programming", "O(V³)", "O(V²)"],
        ["Brute force", "Checking the results", "Brute force", "O(V!)", "O(V)"],
        ["BFS / DFS", "Live updates", "Graph traversal", "O(V+E)", "O(V)"],
        ["Binary min-heap", "Who goes first, Dijkstra, A*", "Data structure", "O(log n) per push/pop", "O(n)"],
        ["Merge sort", "Send vehicles", "Divide and conquer", "O(n log n)", "O(n)"],
        ["0/1 Knapsack", "Send vehicles", "Dynamic Programming", "O(n·C)", "O(n·C)"],
        ["Greedy allocation", "Send vehicles", "Greedy", "O(n log n + n·k)", "O(n)"],
    ], columns=["Algorithm", "Used in", "Technique", "Time", "Space"])
    html_table(algo, mono_cols=("Time", "Space"))
    st.caption("V = places, E = roads, n = groups, C = vehicle seats, k = vehicles. "
               "Merge sort: T(n) = 2T(n/2) + n → Master Theorem case 2 → Θ(n log n).")

    cA, cB = st.columns(2, gap="large")
    with cA:
        st.markdown("#### Routing speed test")
        if st.button("Run speed test", key="bench1", type="primary"):
            st.session_state.bench1_rows = routing_benchmark()
        if "bench1_rows" in st.session_state:
            rows = st.session_state.bench1_rows
            long = []
            for r in rows:
                for k in ("Dijkstra", "A*", "Floyd (build)", "Brute force"):
                    if r[k] is not None:
                        long.append({"Places": r["places"], "Algorithm": k, "ms": max(r[k], 1e-4)})
            chart = alt.Chart(pd.DataFrame(long)).mark_line(point=True, strokeWidth=3).encode(
                x=alt.X("Places:Q"), y=alt.Y("ms:Q", scale=alt.Scale(type="log"), title="time (ms, log scale)"),
                color=alt.Color("Algorithm:N", scale=alt.Scale(
                    domain=["A*", "Brute force", "Dijkstra", "Floyd (build)"],
                    range=["#6E66E8", "#E5603F", "#2F80ED", "#E8A33D"]))).properties(height=300, background="#FFFFFF"
                ).configure_axis(labelColor="#1F2340", titleColor="#1F2340", gridColor="#ECE7DC", domainColor="#B9BDD3"
                ).configure_legend(labelColor="#1F2340", titleColor="#1F2340").configure_view(stroke="#ECE7DC")
            st.altair_chart(chart, width="stretch")
            st.caption("Brute force only runs up to 14 places; after that it gets far too slow. "
                       "A* usually checks fewer places than Dijkstra (A* vs Dijkstra): "
                       + ", ".join(f'{r["places"]} places → {r["astar_nodes"]} vs {r["dijkstra_nodes"]}'
                                   for r in rows[-3:]))
    with cB:
        st.markdown("#### DP vs Greedy")
        if st.button("Run comparison", key="bench2", type="primary"):
            st.session_state.bench2_rows = allocation_benchmark()
        if "bench2_rows" in st.session_state:
            df = pd.DataFrame(st.session_state.bench2_rows)
            df["DP ms"] = df["DP ms"].round(3)
            df["Greedy ms"] = df["Greedy ms"].round(3)
            html_table(df, num_cols=tuple(df.columns))
            st.caption("DP is more accurate, Greedy is much faster. For big real-time cases, Greedy wins.")

    with st.expander("Floyd–Warshall distance table for this disaster"):
        t = floyd_warshall(g, disaster)
        names = [g.places[n].name for n in t["nodes"]]
        fw = pd.DataFrame([[round(x, 1) if x != float("inf") else None for x in row] for row in t["dist"]],
                          index=names, columns=names)
        st.dataframe(fw, width="stretch")

st.markdown('<div class="jg-muted" style="text-align:center;margin-top:28px">Jugnu · CSC301 Design and '
            'Analysis of Algorithms · COMSATS University Islamabad, Wah Campus · '
            'In an emergency, call Rescue 1122</div>', unsafe_allow_html=True)
