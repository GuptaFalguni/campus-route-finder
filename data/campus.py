"""A small campus drawn as a grid.

'#' is a building you cannot walk through.
'.' is an ordinary road (cost 1).
'~' is a crowded shortcut (cost 4).
Letters are named places you can walk on (cost 1).
"""

# 20 columns. The crowded '~' alley is a short cut in steps but expensive.
# The long way around the library is cheaper for Dijkstra and longer for BFS.
# Top row: Hostel, four crowded cells, then CS Lab. That alley is few steps but costly.
# The wall under the lab forces the cheap route to walk the long way around.
_ROWS = [
    "############################",
    "#H~~~~D......UUUU..........#",
    "#.....#......UUUU.......PP.#",
    "#.....#..................P.#",
    "#EEE..#..LLLL....KKKK......#",
    "#EEE..#..LLLL....KKKK......#",
    "#EEE.....CCCC.AAAA.........#",
    "#........CCCC.AAAA....NN...#",
    "#.............GGGGGG.......#",
    "#.............GGGGGG....WW.#",
    "#M.........................#",
    "############################",
]

PLACE_ORDER = [
    "Main Gate",
    "Hostel",
    "CS Lab",
    "Library",
    "Canteen",
    "Admin Block",
    "Auditorium",
    "Mechanical",
    "ECE Block",
    "Workshop",
    "Parking",
    "Medical Centre",
    "Sports Ground",
]

PLACES = {
    "H": "Hostel",
    "C": "Canteen",
    "L": "Library",
    "D": "CS Lab",
    "A": "Admin Block",
    "G": "Sports Ground",
    "M": "Main Gate",
    "U": "Auditorium",
    "E": "Mechanical",
    "K": "ECE Block",
    "W": "Workshop",
    "P": "Parking",
    "N": "Medical Centre",
}


class Campus:
    def __init__(self, rows=None):
        self.rows = [list(row) for row in (rows or _ROWS)]
        width = len(self.rows[0])
        if any(len(row) != width for row in self.rows):
            raise ValueError("every map row must be the same width")
        self.height = len(self.rows)
        self.width = width
        self.landmarks = {}
        for r, row in enumerate(self.rows):
            for c, cell in enumerate(row):
                if cell in PLACES:
                    self.landmarks[PLACES[cell]] = (r, c)

    def cell(self, point):
        r, c = point
        return self.rows[r][c]

    def in_bounds(self, point):
        r, c = point
        return 0 <= r < self.height and 0 <= c < self.width

    def is_wall(self, point):
        return (not self.in_bounds(point)) or self.cell(point) == "#"

    def cost(self, point):
        """Cost of stepping onto this cell."""
        if self.cell(point) == "~":
            return 4
        return 1

    def label(self, point):
        cell = self.cell(point)
        if cell in PLACES:
            return PLACES[cell]
        if cell == "~":
            return "crowded road"
        return "road"

    def neighbors(self, point):
        r, c = point
        found = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if not self.is_wall(nxt):
                found.append(nxt)
        return found


class CampusView:
    """The same map with chosen road cells closed.

    Closed cells behave as buildings. Landmarks are never closed here;
    the page only offers ordinary roads and the alley.
    """

    def __init__(self, base, blocked):
        self._base = base
        self.blocked = set(blocked)
        self.height = base.height
        self.width = base.width
        self.landmarks = base.landmarks
        self.rows = base.rows

    def cell(self, point):
        if point in self.blocked:
            return "#"
        return self._base.cell(point)

    def in_bounds(self, point):
        return self._base.in_bounds(point)

    def is_wall(self, point):
        return (not self.in_bounds(point)) or self.cell(point) == "#"

    def cost(self, point):
        return self._base.cost(point)

    def label(self, point):
        if point in self.blocked:
            return "closed road"
        return self._base.label(point)

    def neighbors(self, point):
        r, c = point
        found = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if not self.is_wall(nxt):
                found.append(nxt)
        return found


class WalkMap:
    """Roads plus only the start and destination buildings.

    Every other named block is a building you cannot cut through.
    The door cell of the start and of the destination stays open.
    """

    def __init__(self, base, start, goal):
        self._base = base
        self.start = start
        self.goal = goal
        self.height = base.height
        self.width = base.width
        self.landmarks = base.landmarks
        self.rows = base.rows

    def cell(self, point):
        return self._base.cell(point)

    def in_bounds(self, point):
        return self._base.in_bounds(point)

    def is_wall(self, point):
        if self._base.is_wall(point):
            return True
        kind = self._base.cell(point)
        if kind.isalpha() and point not in (self.start, self.goal):
            return True
        return False

    def cost(self, point):
        return self._base.cost(point)

    def label(self, point):
        return self._base.label(point)

    def neighbors(self, point):
        r, c = point
        found = []
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if not self.is_wall(nxt):
                found.append(nxt)
        return found


def default_campus():
    return Campus()
