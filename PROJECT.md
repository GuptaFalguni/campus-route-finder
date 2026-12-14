# Campus Route Finder

**Course:** CS233AI Data Structures, Semester III  
**College:** RV College of Engineering  
**What you run:** `streamlit run ui/app.py`

This document is the end-to-end description of the project: the problem, why this problem was chosen, what the program does, which syllabus topics it uses, and how the code is arranged.

## 1. Problem statement

A student wants to walk from one place on campus to another. Some cells are buildings and cannot be entered. Ordinary roads cost 1. A short alley between the Hostel and the CS Lab is crowded, so each cell of that alley costs 4.

The program must:

1. Let the user choose a start place and a destination.
2. Search the map with a graph algorithm the user can watch one cell at a time.
3. Draw the route when the destination is reached.
4. Say clearly when no route exists.
5. Use the course data structures directly. The Python libraries `collections.deque` and `heapq` are not used.

The map is a grid. Each open cell is a vertex. An edge exists between two open cells that share a side. Buildings are missing vertices. This is an unweighted graph for BFS and DFS, and a weighted graph for Dijkstra, where the weight is the cost of entering the next cell.

## 2. Why this project

The useful question is "how do I get from the Hostel to the CS Lab?" The answer is a path drawn on a map, so a viewer can check it without reading a list of words.

The same map also shows why the three searches are not interchangeable:

- **BFS** takes the crowded alley, because that route has the fewest steps.
- **DFS** also reaches the lab, but the route is longer, because a stack follows one road until it dead-ends.
- **Dijkstra** walks around the alley when the cheap roads cost less than the crowded cells.

Those three outcomes are the demonstration. The syllabus topics are the tools that produce them, not a separate screen of definitions.

## 3. What the program does

The page opens with **Hostel** as the start and **CS Lab** as the destination. The user does not type a query.

| Control | Effect |
| --- | --- |
| Start / Destination | Choose two named places. Choosing the same place twice is rejected. |
| BFS / DFS / Dijkstra | Choose which single search **Next step**, **Play**, and **Full route** will run. |
| Next step | Expand one cell. Checked cells turn blue. Cells still waiting turn gold. |
| Play | Keep expanding on its own until the search finishes or is reset. |
| Full route | Run the selected search to the end and paint that one route green. |
| Compare | Run BFS and Dijkstra on the same pair and draw both. |
| Click a road or the tan alley | Close that cell and keep every road already closed. The address bar stores the whole set, so the second and third clicks add roads instead of replacing the first. Click a red cell to open just that one. Places cannot be closed. |
| Close the whole alley | Close all four crowded cells in one press, on top of any roads already closed. |
| Reset | Open every closed road and clear the search. |

The map is drawn as a campus on grass: grey blocks are buildings, pale strips are roads, the tan strip is the alley, and colored blocks are places. The route is a line through those cells. The search itself is still the grid graph.

Colors on a compared map:

- **Purple** — the cell is on both routes.
- **Green** — only BFS walked here.
- **Blue** — only Dijkstra walked here.
- **Red stripes** — a road you closed.

**When the picture is one purple path.** Both numbers match, for example Main Gate to Admin at 19 steps and cost 19. That trip never enters the tan alley, so every cell costs 1. Fewest steps and lowest cost are the same walk. The page says this in the sentence under the map.

**When the picture splits.** Hostel to CS Lab. BFS takes the tan alley: 5 steps, and the cost is higher because each alley cell costs 4. Dijkstra walks around on ordinary roads: more steps, lower cost. Green and blue are the two different walks. Purple cells are the parts they share.

A building that occupies several cells is labeled once, on the cell stored as that place. The other cells of the Library, Canteen, Ground, or Admin stay blank so the name is not repeated.

## 4. Syllabus topics used

| Topic | Unit | Where it is used |
| --- | --- | --- |
| Circular queue | Unit III | BFS frontier. `core/queue.py` stores items in an array. `front` and `rear` wrap with modulo. The array doubles when it is full. |
| Stack | Unit II | DFS frontier. `core/stack.py` is an array. The last cell pushed is the next cell popped. |
| Binary min-heap | Unit V | Dijkstra's priority queue. `core/heap.py`. Each item is `(cost, row, column)`. `pop` returns the smallest cost. |
| Hashing with separate chaining | Unit V | Visited cells, settled cells, distance, and parent of each cell. `core/hash_table.py`. A collision is stored in a singly linked list on that bucket. The table doubles when the load factor passes 0.75. |
| Graph representation and traversal | Unit V | The campus grid is the graph. BFS and DFS are the traversals. |
| BFS / DFS for a path | Unit V | `engine/pathfinder.py` |
| Linked list | Unit I | The chain inside each hash bucket. |

Topics that are not part of this submission: tries, autocomplete, and the LRU cache. Those belonged to an earlier idea and have been removed so the code matches this problem.

## 5. Core architecture

```
ui/app.py                page: choices, buttons, map, panel
        |
        v
engine/pathfinder.py     RouteSearch.step() and RouteSearch.run()
        |
        +-- data/campus.py          grid, costs, place names, CampusView for closed roads
        |
        +-- core/queue.py           BFS
        +-- core/stack.py           DFS
        +-- core/heap.py            Dijkstra
        +-- core/hash_table.py      visited, settled, distance, parent
```

`ui/app.py` does not implement search. It builds a `RouteSearch` and asks for the next step, or it runs BFS and Dijkstra to the end for Compare. `data/campus.py` does not know which algorithm is running. `CampusView` is the same grid with a set of closed road cells. Those cells answer `is_wall` as true, so every algorithm avoids them without a second copy of the search code. `engine/pathfinder.py` is the only file that connects the map to the structures. `route_metrics` counts steps as `len(path) - 1` and cost as the sum of entering each cell after the start. BFS and Dijkstra therefore show a comparable cost even though BFS itself only counts steps while it searches.

One step does this:

1. Take the next cell from the queue, the stack, or the heap.
2. If that cell is the destination, walk the parent links backward and save the path.
3. Otherwise look at the four side neighbors that are not buildings.
4. Record a neighbor in the hash table when it is new, or when Dijkstra finds a cheaper cost.
5. Put that neighbor into the frontier structure.
6. Return a snapshot: current cell, visited keys, frontier cells, path, and one sentence.

Parent links are how the green path is recovered. The key of a cell is `"row,column"`. The start cell's parent is an empty string, which ends the walk.

### BFS

The start cell is enqueued and marked visited before the first step. Each step dequeues the oldest cell and enqueues unseen neighbors. A cell is marked visited when it enters the queue, so it is never enqueued twice. On a map where every road costs 1, the first time the destination is dequeued the path has the fewest steps.

### DFS

The same marking rule is used, but the frontier is a stack. The newest neighbor is explored next, so the search goes down one corridor and backtracks when that corridor has no new cells.

### Dijkstra

The heap stores `(cost, row, column)`. A cell may be pushed more than once if a cheaper route is found later. A pop is ignored when that cell was already settled, or when the cost in the heap is worse than the cost stored in the hash table. This is the usual lazy version of Dijkstra: there is no decrease-key operation. The first time a cell is settled, its stored cost is the cheapest way to reach it. Edge weight is `Campus.cost` of the cell being entered. Ordinary roads and named places cost 1. A `~` cell costs 4.

### Hash table

Four tables are kept on the search object:

| Table | Key | Value |
| --- | --- | --- |
| `visited` | cell | true once the cell has been seen |
| `settled` | cell | true once Dijkstra has finished that cell |
| `dist` | cell | steps for BFS and DFS, total cost for Dijkstra |
| `parent` | cell | key of the previous cell, or `""` for the start |

Lookup and update are expected O(1). If two keys land in the same bucket, the second is inserted at the head of that bucket's linked list.

## 6. The map

`data/campus.py` holds the grid as rows of characters.

| Character | Meaning |
| --- | --- |
| `#` | Building. No vertex. |
| `.` | Ordinary road. Entering it costs 1. |
| `~` | Crowded alley. Entering it costs 4. |
| `H D L C A G M U E K W P N` | Hostel, CS Lab, Library, Canteen, Admin Block, Sports Ground, Main Gate, Auditorium, Mechanical, ECE Block, Workshop, Parking, Medical Centre. Walkable, cost 1. |

A route may enter only the start building and the destination building. Every other named block is solid, so the line stays on roads and cannot cut through the auditorium, library, or any other block. The alley sits on the top row between the Hostel and the CS Lab. A wall under the lab stops a traveler from stepping straight down out of the lab, so the cheap route has to go around. Closing a `.` or `~` cell adds it to the blocked set on `CampusView`. Named places are not closable.

## 7. File layout

```
ui/app.py                 Streamlit page
engine/pathfinder.py      BFS, DFS, Dijkstra, one step at a time
data/campus.py            Map, place names, and CampusView for closed roads
core/queue.py             Circular queue
core/stack.py             Array stack
core/heap.py              Binary min-heap
core/hash_table.py        Hash table, separate chaining
demo.py                   Same search, stepped in the terminal
tests/test_structures.py  Queue, stack, heap, hash table, and routes
requirements.txt          streamlit
.streamlit/config.toml    Light theme so labels stay readable
```

## 8. How to run and test

```bash
pip install -r requirements.txt
streamlit run ui/app.py
python -m unittest tests.test_structures -v
python demo.py
```

The tests check:

- The circular queue wraps and grows.
- The stack is last-in, first-out.
- The heap pops the smallest cost first.
- The hash table replaces a value, deletes a key, and chains collisions when the capacity is 1.
- On a tiny map, the BFS path has fewer cells than the Dijkstra path, and the Dijkstra path has a lower travel cost than the BFS path.
- DFS from the Hostel reaches the CS Lab.
- A closed alley cell is a wall and is not a neighbor of the Hostel.
- A goal sealed behind walls produces an empty path.

## 9. Complexity

`N` is the number of walkable cells. Each cell has at most 4 neighbors.

| Algorithm | Time | Extra memory |
| --- | --- | --- |
| BFS | O(N) | the queue, plus the hash tables |
| DFS | O(N) | the stack, plus the hash tables |
| Dijkstra | O(N log N) with the binary heap, counting lazy duplicate entries | the heap, plus the hash tables |

Hash-table operations are expected O(1). A single chain is O(length of that chain) in the worst case. Resizing copies every key once when the load factor exceeds 0.75.

## 10. What to say in a viva

- The campus is a graph. Open cells are vertices. Shared sides are edges.
- BFS uses a queue, so the oldest discovery is expanded first. That is why the alley wins when every step counts as 1.
- DFS uses a stack, so it commits to one direction. Reaching the goal does not mean the route is short.
- Dijkstra uses a min-heap because the alley cells are not cost 1. The heap, not the order of discovery, decides the next cell.
- The hash table is the memory of the search: seen cells, best cost, and the parent used to draw the path.
- Chaining means a collision does not erase the older key. Both keys live in the linked list for that bucket.
- If the destination is walled off, or every road is closed, the frontier becomes empty and the program reports that no route exists.
- Main Gate to Admin Block looking identical is the correct result. Say that both algorithms agree when every road costs 1. Then switch to Hostel and CS Lab, where the alley makes them disagree.
