# Campus Route Finder

**Course:** CS233AI Data Structures, Semester III  
**College:** RV College of Engineering  
**Run:** `streamlit run ui/app.py`

This is the end-to-end description of the project: the problem, why it matches the syllabus, what the program does, and how the code is arranged.

## 1. Problem statement

A student wants a walking route between two places on campus. Buildings cannot be crossed. Ordinary roads cost 1. A short alley between the Hostel and the CS Lab is crowded, so each cell of that alley costs 4.

The program must:

1. Let the user choose a start and a destination from the college places.
2. Search the road graph with BFS, DFS, or Dijkstra, one cell at a time or straight through to the end.
3. Draw the route on the map.
4. Let the user close one or more roads and search again.
5. Say when no route exists.
6. Use the course structures directly. `collections.deque` and `heapq` are not used.

The campus is a grid graph. Each open road cell is a vertex. Two cells share an edge when they share a side. Named buildings are vertices only for the door of the start and the door of the destination. Every other building cell is missing from the graph.

## 2. Why this project

Unit V asks for BFS and DFS on a graph, including a shortest path, and for a heap used as a priority queue. Unit III asks for a circular queue and for a priority queue. Unit II asks for a stack. Unit V also asks for hashing, with collisions stored in a linked list from Unit I.

Those are the structures that answer "how do I walk from the Hostel to the CS Lab?"

- The **queue** expands the oldest cell first, so BFS takes the fewest steps and uses the alley.
- The **stack** expands the newest cell first, so DFS follows one corridor and the route is longer.
- The **min-heap** expands the cheapest cell first, so Dijkstra walks around the alley when that costs less.
- The **hash table** remembers which cells are done, the best cost so far, and the parent used to draw the line back to the start.

Compare makes this visible. Hostel to CS Lab draws two routes. Main Gate to Admin Block draws one, because every road on that walk costs 1.

## 3. What the program does

| Control | Effect |
| --- | --- |
| Start / Destination | Thirteen places. The same place cannot be both. |
| BFS / DFS / Dijkstra | Which search Next step, Play, and Full route will run. |
| Next step | Expand one cell. A blue dot is a checked road. A gold dot is still waiting. |
| Play | Expand until the search finishes. |
| Full route | Run the selected search to the end. One green line. |
| Compare | Run BFS and Dijkstra. Green is only BFS, blue is only Dijkstra, purple is shared. Steps and cost are shown for each. |
| Click a road or the alley | Close that cell and keep every road already closed. The set is stored in the page address, so the next click adds a road. Click a red cell to open it. |
| Close the whole alley | Close all four crowded cells, on top of any roads already closed. |
| Reset | Open every closed road and clear the search. |

Places you can choose: Main Gate, Hostel, CS Lab, Library, Canteen, Admin Block, Auditorium, Mechanical, ECE Block, Workshop, Parking, Medical Centre, Sports Ground.

**Same walk.** Main Gate to Admin Block is 19 steps and cost 19. The line is purple. Fewest steps and lowest cost are the same route.

**Two walks.** Hostel to CS Lab. BFS: 5 steps, cost 17, through the alley. Dijkstra: 7 steps, cost 10, on ordinary roads. Green and blue are the parts that differ.

**Buildings.** Medical Centre to CS Lab goes around the auditorium. The line may stand on the Medical door and the CS Lab door only. Library, Auditorium, ECE, and the other blocks are solid.

## 4. Syllabus topics

| Topic | Unit | Where |
| --- | --- | --- |
| Circular queue | III | BFS frontier in `core/queue.py`. Front and rear wrap with modulo. The array doubles when it is full. |
| Stack | II | DFS frontier in `core/stack.py`. |
| Binary min-heap | V | Dijkstra in `core/heap.py`. Each item is `(cost, row, column)`. |
| Priority queue | III and V | The heap is the priority queue. The cheapest unfinished cell is expanded next. |
| Hashing, separate chaining | V | Visited, settled, distance, and parent in `core/hash_table.py`. A collision is a singly linked list on that bucket. The table doubles past load factor 0.75. |
| Linked list | I | Those hash chains. |
| Graph, BFS, DFS, shortest path | V | `engine/pathfinder.py` on the campus grid. |

## 5. Architecture

```
ui/app.py
    |
    v
engine/pathfinder.py     RouteSearch.step() and RouteSearch.run()
    |
    +-- data/campus.py   Campus, CampusView (closed roads), WalkMap (buildings)
    |
    +-- core/queue.py
    +-- core/stack.py
    +-- core/heap.py
    +-- core/hash_table.py
```

`ui/app.py` does not search. It builds a `RouteSearch` on a `WalkMap`. `CampusView` is the grid plus the set of closed roads; those cells are walls. `WalkMap` then treats every named cell except the start door and the destination door as a wall. `route_metrics` reports steps as `len(path) - 1` and cost as the sum of entering each later cell, so BFS and Dijkstra can be compared on the same two numbers.

One step:

1. Take the next cell from the queue, the stack, or the heap.
2. If it is the destination, walk parent links backward and save the path.
3. Otherwise look at the four side neighbors that are not walls.
4. Record a neighbor when it is new, or when Dijkstra finds a cheaper cost.
5. Put that neighbor on the frontier.
6. Return a snapshot: current cell, visited keys, frontier, path, and one sentence.

The start cell's parent is an empty string, which ends the walk back.

### BFS

The start is enqueued and marked visited before the first step. Each step dequeues the oldest cell and enqueues unseen neighbors. On equal road costs, the first time the destination is dequeued the path has the fewest steps.

### DFS

The frontier is a stack, so the newest neighbor is explored next. The search goes down one corridor and backtracks when that corridor has no new cells.

### Dijkstra

The heap stores `(cost, row, column)`. A cell may be pushed again when a cheaper route is found. A pop is ignored when that cell is already settled, or when the cost in the heap is worse than the cost in the hash table. The weight of a step is the cost of the cell entered: 1 for a road or a door, 4 for `~`.

### Hash table

| Table | Value |
| --- | --- |
| `visited` | the cell has been seen |
| `settled` | Dijkstra has finished the cell |
| `dist` | steps for BFS and DFS, total cost for Dijkstra |
| `parent` | previous cell, or `""` at the start |

Lookup is expected O(1). Two keys in one bucket share a linked list.

## 6. The map

`data/campus.py` stores the grid as rows of characters.

| Character | Meaning |
| --- | --- |
| `#` | Building. Not a vertex. |
| `.` | Ordinary road. Cost 1. |
| `~` | Crowded alley. Cost 4. |
| A letter | A place. Cost 1, and only if it is the start door or the destination door. Otherwise it is a building. |

Letters: H Hostel, D CS Lab, L Library, C Canteen, A Admin Block, G Sports Ground, M Main Gate, U Auditorium, E Mechanical, K ECE Block, W Workshop, P Parking, N Medical Centre.

The alley is the four `~` cells between Hostel and CS Lab. A wall under the lab stops a traveler from stepping straight down out of the lab, so the cheap route goes around. The page draws grass, grey building blocks, pale roads, the tan alley, and the route as a line. Red stripes are closed roads.

## 7. Files

```
ui/app.py                 Streamlit page
engine/pathfinder.py      BFS, DFS, Dijkstra
data/campus.py            Map, CampusView, WalkMap
core/queue.py             Circular queue
core/stack.py             Array stack
core/heap.py              Binary min-heap
core/hash_table.py        Hash table, separate chaining
demo.py                   One BFS walk in the terminal
tests/test_structures.py
requirements.txt          streamlit
.streamlit/config.toml    Light theme
```

## 8. Tests

```bash
python -m unittest tests.test_structures -v
```

They check:

- The circular queue wraps and grows.
- The stack is last-in, first-out.
- The heap pops the smallest cost first.
- The hash table replaces a value, deletes a key, and chains collisions when every key shares one bucket.
- On a tiny map, the BFS path has fewer cells than the Dijkstra path, and the Dijkstra path costs less.
- DFS from the Hostel reaches the CS Lab.
- A closed alley cell is a wall and is not a neighbor of the Hostel.
- Medical Centre to CS Lab enters only those two buildings.
- A goal sealed behind walls produces an empty path.

## 9. Complexity

`N` is the number of walkable cells. Each cell has at most four neighbors.

| Algorithm | Time | Extra memory |
| --- | --- | --- |
| BFS | O(N) | queue and hash tables |
| DFS | O(N) | stack and hash tables |
| Dijkstra | O(N log N) with the binary heap, counting lazy duplicate entries | heap and hash tables |

A hash operation is expected O(1). One chain is O(length of that chain) in the worst case.

## 10. Viva

- The campus is a graph. Road cells are vertices. Shared sides are edges.
- BFS uses a queue. That is why the alley wins when every step counts as 1.
- DFS uses a stack. Reaching the goal does not mean the route is short.
- Dijkstra uses a min-heap because alley cells cost 4. The heap, not the order of discovery, decides the next cell.
- The hash table stores seen cells, best cost, and the parent of each cell.
- A collision does not erase the older key. Both keys live in the linked list for that bucket.
- Other buildings are not roads. The line may touch only the start and the destination.
- If every road is closed or the goal is walled off, the frontier becomes empty and the program reports that no route exists.
- Main Gate to Admin Block looking like one purple line is correct. Switch to Hostel and CS Lab when you want the two routes to separate.
