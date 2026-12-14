"""Step-by-step search on the campus grid.

BFS uses the circular queue. DFS uses the stack. Dijkstra uses the min-heap.
Visited cells, distances, and parent links live in the hash table so each
lookup is expected O(1).
"""

from core.hash_table import HashTable
from core.heap import MinHeap
from core.queue import CircularQueue
from core.stack import Stack

ALGORITHMS = ("bfs", "dfs", "dijkstra")


def cell_key(point):
    return f"{point[0]},{point[1]}"


def route_metrics(campus, path):
    """Steps and travel cost of a finished path. The start cell is free."""
    if len(path) < 2:
        return {"steps": 0, "cost": 0}
    return {
        "steps": len(path) - 1,
        "cost": sum(campus.cost(point) for point in path[1:]),
    }


class RouteSearch:
    def __init__(self, campus, start, goal, algorithm):
        if algorithm not in ALGORITHMS:
            raise ValueError(f"unknown algorithm {algorithm}")
        if campus.is_wall(start) or campus.is_wall(goal):
            raise ValueError("start and goal must be walkable")
        self.campus = campus
        self.start = start
        self.goal = goal
        self.algorithm = algorithm
        self.visited = HashTable()
        self.settled = HashTable()
        self.parent = HashTable()
        self.dist = HashTable()
        self.queue = CircularQueue()
        self.stack = Stack()
        self.heap = MinHeap()
        self.current = None
        self.path = []
        self.done = False
        self.found = False
        self.steps = 0
        self.message = _intro(algorithm, campus.label(start), campus.label(goal))
        origin = cell_key(start)
        self.parent.put(origin, "")
        self.dist.put(origin, 0)
        if algorithm == "bfs":
            self.queue.enqueue(start)
            self.visited.put(origin, True)
        elif algorithm == "dfs":
            self.stack.push(start)
            self.visited.put(origin, True)
        else:
            self.heap.push((0, start[0], start[1]))

    def step(self):
        if self.done:
            return self.snapshot()
        self.steps += 1
        if self.algorithm == "bfs":
            self._step_bfs()
        elif self.algorithm == "dfs":
            self._step_dfs()
        else:
            self._step_dijkstra()
        return self.snapshot()

    def run(self, limit=5000):
        guard = 0
        while not self.done and guard < limit:
            self.step()
            guard += 1
        return self.snapshot()

    def snapshot(self):
        return {
            "algorithm": self.algorithm,
            "steps": self.steps,
            "done": self.done,
            "found": self.found,
            "current": self.current,
            "path": list(self.path),
            "visited": _keys(self.visited),
            "frontier": self._frontier(),
            "message": self.message,
            "cost": self.dist.get(cell_key(self.goal), None) if self.found else None,
        }

    def _step_bfs(self):
        if len(self.queue) == 0:
            self._give_up()
            return
        cell = self.queue.dequeue()
        self.current = cell
        if cell == self.goal:
            self._finish(cell)
            return
        fresh = []
        for nxt in self.campus.neighbors(cell):
            key = cell_key(nxt)
            if self.visited.get(key):
                continue
            self.visited.put(key, True)
            self.parent.put(key, cell_key(cell))
            self.dist.put(key, self.dist.get(cell_key(cell), 0) + 1)
            self.queue.enqueue(nxt)
            fresh.append(self.campus.label(nxt))
        self.message = (
            f"Checked {self.campus.label(cell)}. "
            f"Added to the back of the queue: { _join(fresh) }."
        )

    def _step_dfs(self):
        if len(self.stack) == 0:
            self._give_up()
            return
        cell = self.stack.pop()
        self.current = cell
        if cell == self.goal:
            self._finish(cell)
            return
        fresh = []
        for nxt in reversed(self.campus.neighbors(cell)):
            key = cell_key(nxt)
            if self.visited.get(key):
                continue
            self.visited.put(key, True)
            self.parent.put(key, cell_key(cell))
            self.dist.put(key, self.dist.get(cell_key(cell), 0) + 1)
            self.stack.push(nxt)
            fresh.append(self.campus.label(nxt))
        self.message = (
            f"Checked {self.campus.label(cell)}. "
            f"Pushed onto the stack: { _join(fresh) }."
        )

    def _step_dijkstra(self):
        cell = None
        distance = None
        while len(self.heap):
            distance, r, c = self.heap.pop()
            key = cell_key((r, c))
            if self.settled.get(key):
                continue
            if distance != self.dist.get(key, distance):
                continue
            cell = (r, c)
            break
        if cell is None:
            self._give_up()
            return
        self.settled.put(cell_key(cell), True)
        self.visited.put(cell_key(cell), True)
        self.current = cell
        if cell == self.goal:
            self._finish(cell)
            return
        improved = []
        for nxt in self.campus.neighbors(cell):
            extra = self.campus.cost(nxt)
            offer = distance + extra
            key = cell_key(nxt)
            previous = self.dist.get(key)
            if previous is None or offer < previous:
                self.dist.put(key, offer)
                self.parent.put(key, cell_key(cell))
                self.heap.push((offer, nxt[0], nxt[1]))
                improved.append(f"{self.campus.label(nxt)} (cost {offer})")
        self.message = (
            f"Settled {self.campus.label(cell)} at cost {distance}. "
            f"Heap updates: { _join(improved) }."
        )

    def _finish(self, cell):
        self.done = True
        self.found = True
        self.path = _rebuild(self.parent, cell)
        places = _place_names(self.campus, self.path)
        hops = max(0, len(self.path) - 1)
        if self.algorithm == "dijkstra":
            cost = self.dist.get(cell_key(cell), 0)
            self.message = (
                f"Route found. {hops} steps, total cost {cost}. "
                f"Passes {_join(places)}."
            )
        else:
            self.message = f"Route found. {hops} steps. Passes {_join(places)}."

    def _give_up(self):
        self.done = True
        self.found = False
        self.message = "No route. Buildings block every road between these two places."

    def _frontier(self):
        if self.algorithm == "bfs":
            return list(self.queue.items())
        if self.algorithm == "dfs":
            return list(self.stack.items())
        waiting = []
        for distance, r, c in self.heap._data:
            key = cell_key((r, c))
            if self.settled.get(key):
                continue
            if self.dist.get(key) != distance:
                continue
            waiting.append((r, c))
        return waiting


def _rebuild(parent, goal):
    path = []
    key = cell_key(goal)
    guard = 0
    while key and guard < 10000:
        r, c = key.split(",")
        path.append((int(r), int(c)))
        key = parent.get(key, "")
        guard += 1
    path.reverse()
    return path


def _keys(table):
    return [key for key, _ in table.items()]


def _place_names(campus, path):
    names = []
    for point in path:
        if campus.cell(point).isalpha():
            label = campus.label(point)
            if label not in names:
                names.append(label)
    return names


def _join(parts):
    if not parts:
        return "nothing new"
    return ", ".join(parts)


def _intro(algorithm, start_name, goal_name):
    if algorithm == "bfs":
        return (
            f"From {start_name} to {goal_name}. "
            "The queue holds the start. Next step takes the front of the queue."
        )
    if algorithm == "dfs":
        return (
            f"From {start_name} to {goal_name}. "
            "The stack holds the start. Next step follows one road, then turns back if it dead-ends."
        )
    return (
        f"From {start_name} to {goal_name}. "
        "The heap holds the start at cost 0. Tan roads cost 4. Next step settles the cheapest cell."
    )
