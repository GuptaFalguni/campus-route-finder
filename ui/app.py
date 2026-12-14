"""Campus route finder.

Pick two places. Step, play, or compare BFS with Dijkstra.
Click a road to close it.

    streamlit run ui/app.py
"""

import sys
import time
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data.campus import PLACE_ORDER, CampusView, WalkMap, default_campus
from engine.pathfinder import RouteSearch, cell_key, route_metrics

BASE = default_campus()

SHORT = {
    "Hostel": "Hostel",
    "Main Gate": "Gate",
    "Canteen": "Canteen",
    "Library": "Library",
    "CS Lab": "CS Lab",
    "Admin Block": "Admin",
    "Sports Ground": "Ground",
    "Auditorium": "Audi",
    "Mechanical": "Mech",
    "ECE Block": "ECE",
    "Workshop": "Workshop",
    "Parking": "Parking",
    "Medical Centre": "Medical",
}

BLURB = {
    "bfs": "Queue. Fewest steps. The crowded alley wins when every step counts as one.",
    "dfs": "Stack. Follows one road until it dead-ends. The route is usually long.",
    "dijkstra": "Min-heap. Lowest cost. Each crowded cell costs 4, so the long way can be cheaper.",
}


def active_campus():
    blocked = {tuple(map(int, key.split(","))) for key in st.session_state.blocked}
    return CampusView(BASE, blocked)


def walk_map(start_name, goal_name):
    campus = active_campus()
    return WalkMap(campus, campus.landmarks[start_name], campus.landmarks[goal_name])


def parse_roads(raw):
    keys = set()
    if not raw:
        return keys
    for part in str(raw).split("|"):
        if "," not in part:
            continue
        r, c = (int(piece) for piece in part.split(","))
        if BASE.cell((r, c)) in {".", "~"}:
            keys.add(cell_key((r, c)))
    return keys


def write_roads(keys):
    """The URL holds every closed road, so a new click keeps the earlier ones."""
    st.session_state.blocked = set(keys)
    st.session_state.search = None
    st.session_state.compare = None
    st.session_state.playing = False
    encoded = "|".join(sorted(keys))
    if encoded:
        st.query_params["roads"] = encoded
    elif "roads" in st.query_params:
        del st.query_params["roads"]


def load_roads():
    if "roads" in st.query_params:
        st.session_state.blocked = parse_roads(st.query_params.get("roads"))
    elif "blocked" not in st.session_state:
        st.session_state.blocked = set()


def alley_keys():
    found = set()
    for r in range(BASE.height):
        for c in range(BASE.width):
            if BASE.cell((r, c)) == "~":
                found.add(cell_key((r, c)))
    return found


def href_for(key):
    keys = set(st.session_state.blocked)
    if key in keys:
        keys.remove(key)
    else:
        keys.add(key)
    encoded = "|".join(sorted(keys))
    return f"?roads={encoded}" if encoded else "?"


PLACE_FILL = {
    "H": "#c4785a",
    "D": "#3d6ea8",
    "M": "#3f7d55",
    "L": "#8a6a3b",
    "C": "#b86b3a",
    "A": "#5c538a",
    "G": "#6a8f4e",
    "U": "#8d4d6e",
    "E": "#4e6d7a",
    "K": "#3f6f8a",
    "W": "#7a6248",
    "P": "#6e6a62",
    "N": "#a34b4b",
}
CELL = 72


def _center(point, shift=(0, 0)):
    r, c = point
    return c * CELL + CELL / 2 + shift[0], r * CELL + CELL / 2 + shift[1]


def _line(path, shift=(0, 0)):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in (_center(point, shift) for point in path))


def map_html(campus, start_name, goal_name, snap, compare):
    """Grass, building blocks, and a path line. The search is still the same grid."""
    start = campus.landmarks[start_name]
    goal = campus.landmarks[goal_name]
    visited, frontier, current = set(), set(), None
    solo, bfs_path, dij_path = [], [], []
    if compare:
        if compare.get("bfs") and compare["bfs"]["found"]:
            bfs_path = compare["bfs"]["path"]
        if compare.get("dijkstra") and compare["dijkstra"]["found"]:
            dij_path = compare["dijkstra"]["path"]
    elif snap:
        visited = set(snap["visited"])
        frontier = {cell_key(point) for point in snap["frontier"]}
        if snap["found"]:
            solo = snap["path"]
        current = snap["current"]

    shapes = []
    clicks = []
    pins = []
    for r in range(campus.height):
        for c in range(campus.width):
            point = (r, c)
            key = cell_key(point)
            kind = BASE.cell(point)
            x, y = c * CELL, r * CELL
            closed = key in st.session_state.blocked
            if kind == "#":
                shapes.append(
                    f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" fill="#5f6d64"/>'
                )
                continue
            pad = 14 if kind == "~" else 10
            fill = "#e0b15c" if kind == "~" else "#f4efe4"
            if kind.isalpha():
                fill = PLACE_FILL.get(kind, "#f4efe4")
                pad = 6
            shapes.append(
                f'<rect x="{x + pad}" y="{y + pad}" width="{CELL - 2 * pad}" height="{CELL - 2 * pad}" '
                f'rx="8" fill="{fill}"/>'
            )
            if key in visited and not compare and key not in {cell_key(p) for p in solo}:
                cx, cy = _center(point)
                color = "#e2c15a" if key in frontier else "#9eb8d4"
                shapes.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{color}"/>')
            if closed:
                shapes.append(
                    f'<rect x="{x + 8}" y="{y + 8}" width="{CELL - 16}" height="{CELL - 16}" rx="4" '
                    f'fill="url(#closed)"/>'
                )
            if current == point:
                cx, cy = _center(point)
                shapes.append(
                    f'<circle cx="{cx}" cy="{cy}" r="7" fill="none" stroke="#d4652f" stroke-width="3"/>'
                )
            if kind in {".", "~"} and point not in (start, goal):
                clicks.append(
                    f'<a href="{href_for(key)}" target="_self">'
                    f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" fill="transparent"/></a>'
                )
            label = BASE.label(point) if kind.isalpha() else ""
            if label and BASE.landmarks.get(label) == point:
                cx, cy = _center(point)
                name = SHORT.get(label, label)
                badge_w = max(52, len(name) * 9 + 18)
                pins.append(
                    f'<rect x="{cx - badge_w / 2}" y="{cy - 14}" width="{badge_w}" height="28" rx="8" '
                    f'fill="#241f1a"/>'
                    f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-size="15" font-weight="700" '
                    f'font-family="Segoe UI, sans-serif" fill="#fff">{name}</text>'
                )

    routes = []
    same_line = bfs_path and dij_path and bfs_path == dij_path
    if same_line:
        routes.append(
            f'<polyline points="{_line(bfs_path)}" fill="none" stroke="#6d4b8a" '
            f'stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    else:
        if dij_path:
            routes.append(
                f'<polyline points="{_line(dij_path, (3, 3))}" fill="none" stroke="#1d4e89" '
                f'stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        if bfs_path:
            routes.append(
                f'<polyline points="{_line(bfs_path, (-3, -3))}" fill="none" stroke="#1f7a4d" '
                f'stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        if solo:
            routes.append(
                f'<polyline points="{_line(solo)}" fill="none" stroke="#1f7a4d" '
                f'stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
            )
    if start == goal:
        ring = ""
    else:
        sx, sy = _center(start)
        gx, gy = _center(goal)
        ring = (
            f'<circle cx="{sx}" cy="{sy}" r="11" fill="none" stroke="#14663a" stroke-width="3"/>'
            f'<circle cx="{gx}" cy="{gy}" r="11" fill="none" stroke="#163e6b" stroke-width="3"/>'
        )

    width = campus.width * CELL
    height = campus.height * CELL
    body = "".join(shapes + routes) + ring + "".join(pins) + "".join(clicks)
    return (
        f'<div class="board"><svg viewBox="0 0 {width} {height}" role="img" aria-label="Campus map">'
        f'<defs><pattern id="closed" width="8" height="8" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)"><rect width="8" height="8" fill="#7a3030"/>'
        f'<rect width="4" height="8" fill="#e7b2ae"/></pattern></defs>'
        f'<rect width="{width}" height="{height}" fill="#d5e0c4"/>'
        f"{body}</svg></div>"
    )


def metrics_line(campus, snap):
    if not snap or not snap["found"]:
        return None
    numbers = route_metrics(campus, snap["path"])
    return numbers["steps"], numbers["cost"]


st.set_page_config(page_title="Campus Route Finder", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: #f4efe6; color: #241f1a; }
    .block-container { max-width: 1280px; padding-top: 1.2rem; }
    h1, h2, h3, p, label { color: #241f1a; }
    .intro { font-size: 1.05rem; line-height: 1.5; margin: 0 0 0.4rem 0; }
    .board {
        background: #d5e0c4;
        border-radius: 20px;
        padding: 12px;
        width: 100%;
        box-shadow: 0 16px 40px rgba(50, 60, 30, 0.12);
    }
    .board svg { width: 100%; height: auto; display: block; }
    .legend { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
    .chip {
        background: white; border-radius: 999px; padding: 5px 10px;
        font-size: 13px; color: #3c3834; display: inline-flex; gap: 6px; align-items: center;
    }
    .swatch { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
    .panel {
        background: white; border-radius: 18px; padding: 14px 16px 8px 16px;
        box-shadow: 0 10px 28px rgba(60, 45, 20, 0.06); margin-top: 12px;
    }
    .kicker { font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: #7a736a; margin: 0 0 4px 0; }
    .msg { font-size: 1.05rem; line-height: 1.45; margin: 0 0 8px 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "search" not in st.session_state:
    st.session_state.search = None
if "compare" not in st.session_state:
    st.session_state.compare = None
if "playing" not in st.session_state:
    st.session_state.playing = False
if "choice" not in st.session_state:
    st.session_state.choice = None

load_roads()
campus = active_campus()

st.markdown(
    '<h1 style="color:#241f1a;font-size:2.1rem;margin:0 0 0.2rem 0;">Campus Route Finder</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="intro">You are finding a walk between two places. '
    "Press <b>Compare</b>. Purple means both searches picked that cell. "
    "Green is only BFS. Blue is only Dijkstra. "
    "Hostel to CS Lab is the pair that splits them, because the tan alley is short but costs 4 per cell. "
    "A trip like Main Gate to Admin uses only cost-1 roads, so both searches draw the same path.</p>",
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns([1, 1, 1.3])
start_name = c1.selectbox("Start", PLACE_ORDER, index=PLACE_ORDER.index("Hostel"))
goal_name = c2.selectbox("Destination", PLACE_ORDER, index=PLACE_ORDER.index("CS Lab"))
algorithm = c3.radio(
    "Single search",
    ["bfs", "dfs", "dijkstra"],
    format_func=lambda name: {"bfs": "BFS", "dfs": "DFS", "dijkstra": "Dijkstra"}[name],
    horizontal=True,
)
st.caption(BLURB[algorithm])

choice = (algorithm, start_name, goal_name, tuple(sorted(st.session_state.blocked)))
if st.session_state.choice != choice:
    st.session_state.choice = choice
    st.session_state.search = None
    st.session_state.compare = None
    st.session_state.playing = False

trip = WalkMap(campus, campus.landmarks[start_name], campus.landmarks[goal_name])

same = start_name == goal_name
if same:
    st.warning("Pick two different places.")

b1, b2, b3, b4, b5 = st.columns(5)
if b1.button("Next step", type="primary", disabled=same, use_container_width=True):
    st.session_state.compare = None
    st.session_state.playing = False
    if st.session_state.search is None:
        st.session_state.search = RouteSearch(
            trip, trip.landmarks[start_name], trip.landmarks[goal_name], algorithm
        )
    st.session_state.search.step()
if b2.button("Play", disabled=same, use_container_width=True):
    st.session_state.compare = None
    if st.session_state.search is None:
        st.session_state.search = RouteSearch(
            trip, trip.landmarks[start_name], trip.landmarks[goal_name], algorithm
        )
    st.session_state.playing = True
if b3.button("Full route", disabled=same, use_container_width=True):
    st.session_state.playing = False
    st.session_state.compare = None
    search = RouteSearch(
        trip, trip.landmarks[start_name], trip.landmarks[goal_name], algorithm
    )
    search.run()
    st.session_state.search = search
if b4.button("Compare", disabled=same, use_container_width=True):
    st.session_state.playing = False
    st.session_state.search = None
    start = campus.landmarks[start_name]
    goal = campus.landmarks[goal_name]
    pair = {}
    for name in ("bfs", "dijkstra"):
        search = RouteSearch(trip, start, goal, name)
        pair[name] = search.run()
    st.session_state.compare = pair
if b5.button("Reset", use_container_width=True):
    write_roads(set())
    st.rerun()
closed_count = len(st.session_state.blocked)
alley = alley_keys()
if st.button(
    "Close the whole alley" if not alley <= st.session_state.blocked else "Alley is closed",
    disabled=alley <= st.session_state.blocked,
):
    write_roads(set(st.session_state.blocked) | alley)
    st.rerun()
if closed_count:
    st.caption(f"{closed_count} roads closed. Click more road cells to close them as well. Click a red cell to open it.")

search = st.session_state.search
compare = st.session_state.compare
if st.session_state.playing and search is not None and not search.done:
    time.sleep(0.16)
    search.step()
    if search.done:
        st.session_state.playing = False
    st.rerun()

snap = search.snapshot() if search is not None else None
st.markdown(map_html(campus, start_name, goal_name, snap, compare), unsafe_allow_html=True)
st.markdown(
    """
    <div class="legend">
      <span class="chip"><i class="swatch" style="background:#fbf7f0;border:1px solid #e4dccb"></i>road, cost 1</span>
      <span class="chip"><i class="swatch" style="background:#e4b15a"></i>alley, cost 4</span>
      <span class="chip"><i class="swatch" style="background:#5e6b62"></i>building</span>
      <span class="chip"><i class="swatch" style="background:#7a3030"></i>closed road</span>
      <span class="chip"><i class="swatch" style="background:#1f7a4d"></i>BFS</span>
      <span class="chip"><i class="swatch" style="background:#1d4e89"></i>Dijkstra</span>
      <span class="chip"><i class="swatch" style="background:#6d4b8a"></i>both routes</span>
    </div>
    """,
    unsafe_allow_html=True,
)

if compare:
    bfs_numbers = metrics_line(campus, compare["bfs"])
    dij_numbers = metrics_line(campus, compare["dijkstra"])
    same_route = (
        bfs_numbers
        and dij_numbers
        and compare["bfs"]["path"] == compare["dijkstra"]["path"]
    )
    if same_route:
        sentence = (
            f"Same walk. {start_name} to {goal_name} never needs the tan alley, "
            f"so every cell costs 1. Fewest steps and lowest cost are the same "
            f"{bfs_numbers[0]}-step route, drawn in purple. "
            "Set Start to Hostel and Destination to CS Lab, then press Compare, to see two different routes."
        )
    elif bfs_numbers and dij_numbers:
        sentence = (
            f"Two different walks. BFS (green) takes {bfs_numbers[0]} steps and costs {bfs_numbers[1]}, "
            f"because it counts each cell as one step and uses the alley. "
            f"Dijkstra (blue) takes {dij_numbers[0]} steps and costs {dij_numbers[1]}, "
            "because each alley cell costs 4 and the long way is cheaper. Purple cells are on both routes."
        )
    else:
        sentence = "One of the searches could not find a walk. A closed road may be blocking every path."
    st.markdown(
        f'<div class="panel"><p class="kicker">What this picture means</p><p class="msg">{sentence}</p></div>',
        unsafe_allow_html=True,
    )
    left, right = st.columns(2)
    if bfs_numbers:
        left.metric("BFS steps", bfs_numbers[0])
        left.metric("BFS cost", bfs_numbers[1])
    else:
        left.metric("BFS", "no route")
    if dij_numbers:
        right.metric("Dijkstra steps", dij_numbers[0])
        right.metric("Dijkstra cost", dij_numbers[1])
    else:
        right.metric("Dijkstra", "no route")
elif snap:
    numbers = metrics_line(campus, snap)
    m1, m2, m3 = st.columns(3)
    m1.metric("Cells checked", snap["steps"])
    m2.metric("Steps on the route", numbers[0] if numbers else "—")
    m3.metric("Cost", numbers[1] if numbers else "—")
    st.markdown(
        f'<div class="panel"><p class="kicker">{snap["algorithm"]}</p><p class="msg">{snap["message"]}</p></div>',
        unsafe_allow_html=True,
    )
else:
    closed = len(st.session_state.blocked)
    extra = f" {closed} road cell{'s' if closed != 1 else ''} closed." if closed else ""
    st.markdown(
        f'<div class="panel"><p class="msg">From {start_name} to {goal_name}.{extra} '
        "Press Play, or Compare to see both routes at once.</p></div>",
        unsafe_allow_html=True,
    )
