"""Campus route finder.

Pick two places, then step through BFS, DFS, or Dijkstra on the map.

    streamlit run ui/app.py
"""

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from data.campus import PLACE_ORDER, default_campus
from engine.pathfinder import RouteSearch, cell_key

CAMPUS = default_campus()

SHORT = {
    "Hostel": "Hostel",
    "Main Gate": "Gate",
    "Canteen": "Cafe",
    "Library": "Library",
    "CS Lab": "Lab",
    "Admin": "Admin",
    "Ground": "Ground",
}

BLURB = {
    "bfs": "Uses a queue. Checks roads in the order they were seen, so it takes the fewest steps. On this map that is the tan alley.",
    "dfs": "Uses a stack. Follows one road until it dead-ends, then turns back. It does find the lab. The route is usually long.",
    "dijkstra": "Uses a min-heap. Always extends the cheapest route. Tan cells cost 4, so it walks around the alley when that costs less.",
}

STRUCTURE = {"bfs": "Queue", "dfs": "Stack", "dijkstra": "Min-heap"}


def spot_name(point):
    kind = CAMPUS.cell(point)
    if kind.isalpha():
        return CAMPUS.label(point)
    if kind == "~":
        return "alley"
    return f"{point[0]},{point[1]}"


def map_html(start_name, goal_name, snap):
    start = CAMPUS.landmarks[start_name]
    goal = CAMPUS.landmarks[goal_name]
    visited = set(snap["visited"]) if snap else set()
    frontier = {cell_key(point) for point in snap["frontier"]} if snap else set()
    path = {cell_key(point) for point in snap["path"]} if snap else set()
    current = cell_key(snap["current"]) if snap and snap["current"] else ""
    cells = []
    for r in range(CAMPUS.height):
        for c in range(CAMPUS.width):
            point = (r, c)
            key = cell_key(point)
            kind = CAMPUS.cell(point)
            classes = ["cell"]
            if kind == "#":
                classes.append("wall")
                text = ""
            else:
                classes.append("slow" if kind == "~" else "road")
                text = SHORT.get(CAMPUS.label(point), "") if kind.isalpha() else ""
            if key in visited:
                classes.append("visited")
            if key in frontier:
                classes.append("frontier")
            if key in path:
                classes.append("path")
            if point == start:
                classes.append("start")
            if point == goal:
                classes.append("goal")
            if key == current:
                classes.append("current")
            cells.append(f'<div class="{" ".join(classes)}">{text}</div>')
    width = CAMPUS.width
    return (
        f'<div class="map-wrap"><div class="map" '
        f'style="grid-template-columns: repeat({width}, 42px);">'
        + "".join(cells)
        + "</div></div>"
    )


st.set_page_config(page_title="Campus Route Finder", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: #f3efe6; color: #241f1a; }
    .block-container { padding-top: 1.3rem; max-width: 1080px; }
    h1, h2, h3, p, label, li { color: #241f1a; }
    [data-testid="stHeading"] h1,
    h1 { letter-spacing: -0.03em; font-weight: 700; color: #241f1a !important; opacity: 1 !important; }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"] p,
    [data-testid="stRadio"] label,
    [data-testid="stRadio"] p { color: #241f1a !important; }
    .intro { font-size: 1.06rem; color: #3e3934; line-height: 1.5; margin: 0 0 0.6rem 0; }
    .map-wrap {
        background: #e6dfd1; border-radius: 18px; padding: 14px;
        display: inline-block; box-shadow: 0 12px 28px rgba(70, 55, 30, 0.08);
    }
    .map { display: grid; gap: 3px; }
    .cell {
        width: 42px; height: 42px; border-radius: 8px;
        display: flex; align-items: center; justify-content: center;
        font-size: 10px; font-weight: 700; color: #2c2825; text-align: center; line-height: 1.05;
    }
    .wall { background: #7f8c82; }
    .road { background: #fbf8f2; }
    .slow { background: #e6c078; }
    .visited { background: #c5daf2; }
    .frontier { background: #f4e3a1; }
    .path { background: #2f8f62; color: #fff; }
    .start { box-shadow: inset 0 0 0 3px #145c38; }
    .goal { box-shadow: inset 0 0 0 3px #1b3f6d; }
    .current { outline: 3px solid #d4652f; }
    .legend { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
    .chip {
        display: inline-flex; align-items: center; gap: 6px;
        background: #fff; border-radius: 999px; padding: 5px 10px;
        font-size: 13px; color: #3e3934;
    }
    .swatch { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
    .panel {
        background: #fff; border-radius: 18px; padding: 16px 18px 6px 18px;
        box-shadow: 0 12px 28px rgba(70, 55, 30, 0.06); margin-top: 14px;
    }
    .kicker {
        font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase;
        color: #7d766d; margin: 0 0 6px 0;
    }
    .msg { font-size: 1.05rem; line-height: 1.45; color: #2c2825; margin: 0 0 10px 0; }
    .wait { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 12px 0; }
    .token { background: #f6f1e6; border-radius: 8px; padding: 4px 8px; font-size: 13px; }
    .token.front { background: #f4e3a1; font-weight: 700; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    '<h1 style="color:#241f1a;font-size:2.2rem;margin:0 0 0.3rem 0;">Campus Route Finder</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="intro">Walk from one place to another. '
    "The <b>green outline</b> is the start. The <b>blue outline</b> is the destination. "
    "Press <b>Next step</b>. Blue cells are already checked. Gold cells are still waiting.</p>",
    unsafe_allow_html=True,
)

if "search" not in st.session_state:
    st.session_state.search = None
if "choice" not in st.session_state:
    st.session_state.choice = None

c1, c2, c3 = st.columns([1, 1, 1.4])
start_name = c1.selectbox("Start", PLACE_ORDER, index=PLACE_ORDER.index("Hostel"))
goal_name = c2.selectbox("Destination", PLACE_ORDER, index=PLACE_ORDER.index("CS Lab"))
algorithm = c3.radio(
    "How to search",
    ["bfs", "dfs", "dijkstra"],
    format_func=lambda name: {
        "bfs": "BFS, fewest steps",
        "dfs": "DFS, any route",
        "dijkstra": "Dijkstra, lowest cost",
    }[name],
    horizontal=True,
)
st.caption(BLURB[algorithm])

choice = (algorithm, start_name, goal_name)
if st.session_state.choice != choice:
    st.session_state.choice = choice
    st.session_state.search = None

same_place = start_name == goal_name
if same_place:
    st.warning("Pick two different places.")

b1, b2, b3, _space = st.columns([1, 1, 1, 2])
next_step = b1.button("Next step", type="primary", disabled=same_place, use_container_width=True)
show_all = b2.button("Show full route", disabled=same_place, use_container_width=True)
if b3.button("Reset", use_container_width=True):
    st.session_state.search = None
    st.rerun()


def begin():
    return RouteSearch(
        CAMPUS,
        CAMPUS.landmarks[start_name],
        CAMPUS.landmarks[goal_name],
        algorithm,
    )


if next_step:
    if st.session_state.search is None:
        st.session_state.search = begin()
    st.session_state.search.step()
elif show_all:
    if st.session_state.search is None:
        st.session_state.search = begin()
    st.session_state.search.run()

search = st.session_state.search
snap = search.snapshot() if search is not None else None

st.markdown(map_html(start_name, goal_name, snap), unsafe_allow_html=True)
st.markdown(
    """
    <div class="legend">
      <span class="chip"><i class="swatch" style="background:#fbf8f2;border:1px solid #e4dccb"></i>ordinary road, cost 1</span>
      <span class="chip"><i class="swatch" style="background:#e6c078"></i>crowded alley, cost 4</span>
      <span class="chip"><i class="swatch" style="background:#7f8c82"></i>building</span>
      <span class="chip"><i class="swatch" style="background:#c5daf2"></i>checked</span>
      <span class="chip"><i class="swatch" style="background:#f4e3a1"></i>waiting</span>
      <span class="chip"><i class="swatch" style="background:#2f8f62"></i>the route</span>
    </div>
    """,
    unsafe_allow_html=True,
)

if snap is None:
    message = f"From {start_name} to {goal_name}. Press Next step to leave the start."
    waiting = []
    title = STRUCTURE[algorithm]
    detail = "Not started"
else:
    message = snap["message"]
    waiting = [spot_name(cell) for cell in snap["frontier"]]
    title = STRUCTURE[snap["algorithm"]]
    if snap["done"] and snap["found"]:
        detail = f"Finished in {snap['steps']} checks"
    elif snap["done"]:
        detail = "No route"
    else:
        detail = f"Check {snap['steps']}"

shown = waiting[:10]
extra = len(waiting) - len(shown)
tokens = "".join(
    f'<span class="token{" front" if index == 0 else ""}">{label}</span>'
    for index, label in enumerate(shown)
)
if extra > 0:
    tokens += f'<span class="token">+{extra} more</span>'
if not tokens:
    tokens = '<span class="token">empty</span>'
front_word = {"Queue": "front of the queue", "Stack": "top of the stack", "Min-heap": "cheapest in the heap"}[title]

st.markdown(
    f"""
    <div class="panel">
      <p class="kicker">{title} · {front_word} is gold</p>
      <p class="msg">{message}</p>
      <div class="wait">{tokens}</div>
      <p class="kicker">{detail}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if snap and snap["found"]:
    names = []
    for point in snap["path"]:
        if CAMPUS.cell(point).isalpha():
            label = CAMPUS.label(point)
            if label not in names:
                names.append(label)
    uses_crowded = any(CAMPUS.cell(point) == "~" for point in snap["path"])
    how = "This route cuts through the crowded alley." if uses_crowded else "This route stays on ordinary roads."
    st.subheader("Route")
    st.write(" → ".join(names))
    st.caption(f"{max(0, len(snap['path']) - 1)} steps. {how}")
