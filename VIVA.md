# Viva book: Campus Route Finder

Read this in order. Start with the presentation chapter, then the technical chapters. Each chapter ends with questions you should be able to answer without looking at the screen.

Course: CS233AI Data Structures. The program is a walking-route finder on a college map. The code you must be able to open is `ui/app.py`, `engine/pathfinder.py`, `data/campus.py`, and the four files in `core/`.

## How to present

Stand, open the page, and talk in this order. Do not start with the queue or the hash function. Start with the problem, then what you built, then why these structures.

### 1. Problem statement (about 40 seconds)

Say this, almost as written:

"A student wants to walk from one place on campus to another. Some cells are buildings, so they cannot be crossed. Ordinary roads take one unit of effort. The short alley between the Hostel and the CS Lab is crowded, so each cell of that alley costs four. The program has to find a route, show it on the map, and let me close a road and search again."

If they ask you to write it, use three lines:

- **Input:** a start place and a destination on the campus grid.
- **Constraints:** no crossing buildings; road cost 1; alley cost 4; closed roads are removed.
- **Output:** a route, its number of steps, and its total cost, or a clear message that no route exists.

### 2. What we did (about one minute)

Say this while the map is visible:

"We modelled the campus as a graph. Each open cell is a vertex. Cells that share a side have an edge. We wrote three searches ourselves: BFS with a circular queue, DFS with a stack, and Dijkstra with a min-heap. A hash table stores which cells we have seen, the best cost, and the parent of each cell so the route can be drawn. The page lets you step through a search, play it, compare BFS with Dijkstra, and close roads."

Then point at the map once:

"The line stays on roads. It enters a building only if that building is the start or the destination. That is why Medical Centre to CS Lab goes around the auditorium."

### 3. Why we did it this way (about one minute)

This is the "sell". Connect the problem to the syllabus in one breath, then to the demo.

"The syllabus asks for a graph traversal and a shortest path, a circular queue, a stack, a heap used as a priority queue, and hashing with chaining. A campus walk needs exactly those. A queue answers 'fewest steps'. A heap answers 'lowest cost' when the alley is expensive. A stack shows a route that exists but is not short. A hash table is how the search remembers a cell without scanning a list. Compare on Hostel to CS Lab shows the difference on the screen: BFS is 5 steps at cost 17 through the alley, Dijkstra is 7 steps at cost 10 around it."

Then one sentence on the second demo:

"Main Gate to Admin Block is one purple line, 19 steps and cost 19, because every road costs 1. Both algorithms should agree there. That shows we understand when they differ and when they do not."

### 4. The order in the room

| Minute | You do this | You say this |
| --- | --- | --- |
| 0:00 | Page is open on Hostel to CS Lab | The problem statement above |
| 0:40 | Press Compare | "Green is BFS, 5 steps, cost 17. Blue is Dijkstra, 7 steps, cost 10." |
| 1:30 | Point at the queue idea, then the heap | "Oldest cell first versus cheapest cell first." |
| 2:30 | Switch to Main Gate and Admin Block, press Compare | "Same walk. Every cell costs 1." |
| 3:30 | Close the alley, Compare again from Hostel | "The graph changed. The queue and the heap did not. BFS can no longer take the alley." |
| 4:30 | Stop, and wait for questions | Do not keep adding features |

If they ask "where is the code?", open only the file they named: `core/queue.py` for the modulo, `core/heap.py` for the parent index, `core/hash_table.py` for the linked-list node, `engine/pathfinder.py` for the search.

### 5. Sentences that make the project sound finished

- "We did not call a library search. The queue, stack, heap, and hash table are our code."
- "Steps and cost are different questions, so they need different structures."
- "Closing a road deletes vertices. It does not require a new algorithm."
- "The parent pointer is how the line is drawn after the search ends."

### 6. What you do not open with

Do not start with load factor, the number 31, or the resize rule. Those are answers to follow-up questions in the later chapters. The first three minutes are problem, what we built, and why the demo proves it.

**Questions**

1. Say the problem statement out loud in under 40 seconds.
2. Say what you built in four sentences, without naming a hash formula.
3. Why is Hostel to CS Lab the first demo, and Main Gate to Admin Block the second?
4. What will you do in the room if they ask to see the code?

## Architecture, and how to explain it

If they say "explain the architecture", use this chapter. Draw the four layers on the board as you speak. Do not start from a function name.

### The four layers

```text
ui/app.py                  the page: buttons, colours, closed roads
        |
        v
engine/pathfinder.py       RouteSearch: one step of BFS, DFS, or Dijkstra
        |
        +-- data/campus.py Campus, CampusView, WalkMap
        |
        +-- core/queue.py
        +-- core/stack.py
        +-- core/heap.py
        +-- core/hash_table.py
```

Say: "The page does not search. The search does not draw. The map does not know which algorithm is running. The queue, stack, heap, and hash table do not know there is a campus."

That separation is the architecture. Each box has one job.

| Layer | File | Its only job | What it must not do |
| --- | --- | --- | --- |
| Page | `ui/app.py` | Read the two place names, the chosen algorithm, and the closed roads. Ask for one step or a full run. Paint the line and the numbers. | Decide which neighbor to expand. |
| Search | `engine/pathfinder.py` | Run BFS, DFS, or Dijkstra. Keep visited, cost, and parent. Return a snapshot: current cell, frontier, path, and one sentence. | Draw pixels. Know about Streamlit. |
| Map | `data/campus.py` | Say which cells exist, what they cost, and who their neighbors are. | Store the queue or the heap. |
| Structures | `core/` | Queue, stack, heap, hash table, each with its own operations. | Know what a Hostel is. |

`demo.py` is the same search with no page. It calls `RouteSearch` and prints each step. If they ask "is the logic trapped in the website?", the answer is no.

### The three map objects

This is the part students skip. There are three views of one grid.

1. **`Campus`** is the drawing in `data/campus.py`. `#` is a building, `.` is a road of cost 1, `~` is the alley of cost 4, a letter is a place.
2. **`CampusView`** is that grid plus the roads you clicked closed. A closed cell answers `is_wall` as true. The queue code never changes.
3. **`WalkMap`** sits on top of that. Every letter cell is a wall except the start door and the destination door. That is why the line cannot cross the auditorium.

The page builds them in that order: campus, then closed roads, then the walk rule, then `RouteSearch(walk_map, start, goal, algorithm)`.

### What one click on Compare does

Speak this as a story.

1. The page reads Start and Destination, for example Hostel and CS Lab.
2. It builds a `WalkMap` for that pair.
3. It creates two `RouteSearch` objects, one `"bfs"` and one `"dijkstra"`, and calls `run` on each.
4. BFS uses only the circular queue and the hash tables. Dijkstra uses only the min-heap and the hash tables. They do not share a frontier.
5. Each search returns a path, which is a list of cells from the parent links.
6. `route_metrics` counts steps as `len(path) - 1` and cost as the sum of entering every cell after the start.
7. The page draws green, blue, or one purple line if the two cell lists are equal.

Next step is the same story, but it calls `step` once and returns. Play is `step` repeated until `done` is true.

### What lives inside one search

A `RouteSearch` owns these, and nothing else:

| Field | Structure | Meaning |
| --- | --- | --- |
| `queue` | circular queue | BFS frontier. Empty during Dijkstra. |
| `stack` | array stack | DFS frontier. |
| `heap` | min-heap | Dijkstra frontier. Items are `(cost, row, column)`. |
| `visited` | hash table | Cell has been seen. |
| `settled` | hash table | Dijkstra has finished this cell. |
| `dist` | hash table | Steps for BFS and DFS, total cost for Dijkstra. |
| `parent` | hash table | Previous cell. The start stores `""`. |

The key is the string `"row,column"`. When the goal is reached, the path is rebuilt by walking `parent` from the goal back to `""`, then reversing the list.

### The 45-second architecture answer

"There are four layers. The page collects the two places and the closed roads and draws the result. The search engine runs BFS, DFS, or Dijkstra. The map answers neighbors and cost, including closed roads and the rule that other buildings are walls. The core folder is only the queue, the stack, the heap, and the hash table. A hash table holds visited cells, cost, and parent. The parent chain is the route. The page never decides the next cell, and the heap does not know the name Hostel."

### Questions

1. Why is the search not written inside `ui/app.py`?
2. What is the difference between `Campus`, `CampusView`, and `WalkMap`?
3. Name the four hash tables on one search and what each stores.
4. What happens, step by step, when you press Compare?
5. How would you show that the algorithm is not trapped in the website?

## Chapter 1. The one-minute answer

**What is the project?**  
A student picks two places on campus. The program finds a walking route. Buildings cannot be crossed. Ordinary roads cost 1. A short alley between the Hostel and the CS Lab costs 4 per cell.

**Which structures, and why those?**

| Structure | Algorithm | Why |
| --- | --- | --- |
| Circular queue | BFS | Expand the oldest discovered cell first. That gives the fewest steps when every step counts as 1. |
| Stack | DFS | Expand the newest cell first. The search follows one road, then turns back. It finds a route. The route is often long. |
| Min-heap | Dijkstra | Expand the cheapest unfinished cell first. The alley is expensive, so the heap walks around it. |
| Hash table | All three | Remember visited cells, best cost, and the parent of each cell in expected O(1). Collisions sit in a linked list. |

**The demo you should run.**  
Start Hostel, destination CS Lab, press Compare. Say: "Green is BFS, 5 steps, cost 17, through the alley. Blue is Dijkstra, 7 steps, cost 10, around the alley. Purple cells are on both lines."

Then switch to Main Gate and Admin Block and press Compare. Say: "Every road costs 1, so fewest steps and lowest cost are the same walk. One purple line is the correct result."

**Questions**

1. In one sentence, what problem does the project solve?
2. Why are there three searches instead of one?
3. Which pair of places should you show first, and what numbers do you quote?

## Chapter 2. The campus is a graph

A **vertex** is one walkable cell. An **edge** joins two cells that share a side. You cannot move diagonally.

| Map character | Graph meaning | Cost to enter |
| --- | --- | --- |
| `#` | No vertex. A building. | — |
| `.` | Road vertex | 1 |
| `~` | Crowded alley vertex | 4 |
| A letter | A place | 1, and only for the start door and the destination door |

`WalkMap` in `data/campus.py` makes every other letter a wall. Medical Centre to CS Lab therefore goes around the auditorium. The line may stand on the Medical door and the CS Lab door. It may not travel through the Library, the Auditorium, or ECE.

The four alley cells sit on the top row: Hostel, then `~~~~`, then CS Lab. A wall under the lab blocks a step straight down, so the cheap route has to go around.

Closed roads are the same idea. `CampusView` treats each closed cell as `#`. The queue, stack, and heap do not change. The graph lost those vertices.

**Questions**

1. What is a vertex and an edge on this map?
2. Why can the path not cross the auditorium?
3. What changes in the data structures when you close a road?
4. Why does the alley cost 4 instead of 1?

## Chapter 3. What the page is showing

You do not type a query. The controls are:

- **Next step** expands one cell. A blue dot has been checked. A gold dot is still waiting.
- **Play** keeps expanding until the search finishes.
- **Full route** finishes the selected search and draws one green line.
- **Compare** runs BFS and Dijkstra. Green is only BFS. Blue is only Dijkstra. Purple is on both.
- **Click a road** closes it and keeps roads you already closed. The whole set is stored in the page address, so the next click adds a cell instead of replacing the last one. A red striped cell is closed. Click it again to open it.
- **Close the whole alley** closes all four `~` cells.
- **Reset** opens every closed road and clears the search.

Steps are `len(path) - 1`. The start cell is free. Cost is the sum of the cost of every cell after the start. That is `route_metrics` in `engine/pathfinder.py`. BFS itself only counts steps while it searches. The page still computes the travel cost of the finished path so the two numbers can be compared.

Worked costs for Hostel to CS Lab:

- BFS path enters four alley cells and then the lab: `4 + 4 + 4 + 4 + 1 = 17`, in 5 steps.
- Dijkstra avoids most of that alley. Its path is 7 steps and costs 10.

**Questions**

1. What does a purple cell mean?
2. Why can Main Gate to Admin Block be one purple line and still be correct?
3. What is the difference between steps and cost?
4. How can you close three roads, not just one?

## Chapter 4. The circular queue and BFS

**File:** `core/queue.py`, used by `_step_bfs` in `engine/pathfinder.py`.

A queue is FIFO: the first cell in is the first cell out. This one is stored in an array. `front` is the next cell to remove. `rear` is the next empty slot. Both move with

```text
index = (index + 1) % capacity
```

so the array is never shifted. Deleting from the front of an ordinary array would move every item, which is O(n). The circular form is O(1). The queue starts at capacity 8 and doubles when it is full. The items are copied into the new array in front-to-back order, then `front` is 0 again.

BFS on this map:

1. Put the start cell in the queue and mark it visited. Its distance is 0.
2. Remove the front cell.
3. If it is the destination, stop. This is the first time you reached it, and every edge you followed cost one step, so the path is shortest in steps.
4. Otherwise enqueue each neighbor that is not yet visited, mark it visited as it enters the queue, and store the current cell as its parent.

A cell is marked when it is enqueued, not when it is dequeued. That stops the same cell from entering the queue many times.

**Questions**

1. Why is the queue circular instead of a Python list with `pop(0)`?
2. What do `front` and `rear` do when they reach the end of the array?
3. Why is BFS the fewest steps, and why is that not the same as the lowest cost?
4. When is a cell marked visited in your BFS?

## Chapter 5. The stack and DFS

**File:** `core/stack.py`, used by `_step_dfs`.

A stack is LIFO. `push` appends. `pop` removes the last item. The campus stack is an array.

DFS uses the same neighbor rule as BFS, but the frontier is a stack. The newest neighbor is explored next, so the search walks down one corridor. When that corridor has no new cells, the next pop returns to an earlier junction. That is backtracking.

Reaching the CS Lab with DFS means a route exists. It does not mean the route is short. On this map DFS from the Hostel still reaches the lab, and the path is longer than BFS.

**Questions**

1. State LIFO in one sentence and point at `push` and `pop`.
2. Why can DFS reach the destination and still be a bad walking route?
3. What is backtracking on this map?

## Chapter 6. The min-heap and Dijkstra

**File:** `core/heap.py`, used by `_step_dijkstra`.

A binary min-heap is a complete binary tree stored in an array. The smallest item is at index 0.

For an item at index `i`:

- parent is `(i - 1) // 2`
- left child is `2 * i + 1`
- right child is `2 * i + 2`

`push` places the item at the end and sifts it up while it is smaller than its parent. `pop` removes the root, moves the last item to the root, and sifts it down toward the smaller child. Both are O(log n).

Each heap item is `(cost, row, column)`. Python compares tuples from the left, so the smallest cost is at the root. This heap is the priority queue from the syllabus: the priority is the cost so far.

Dijkstra on the campus:

1. Push `(0, start row, start column)`.
2. Pop the cheapest pair.
3. Ignore it if that cell was already settled, or if the cost in the heap is worse than the cost stored in the hash table. A cell can be pushed more than once. There is no decrease-key. This is lazy Dijkstra.
4. Otherwise settle the cell. If it is the destination, its stored cost is the cheapest way to reach it.
5. For each neighbor, let `offer = distance + cost(neighbor)`. If that is better than the stored distance, update the hash table and push the new pair.

The weight of a step is the cost of the cell you enter. Roads and doors cost 1. Alley cells cost 4. Four alley cells cost 16 before you even enter the lab, which is why the heap prefers the longer cheap road.

**Questions**

1. Where is the smallest item, and how do you find a parent in the array?
2. Why is a heap the right structure for Dijkstra, and a queue the right structure for BFS?
3. What does "lazy" mean in your Dijkstra? What do you do with a stale heap entry?
4. Compute 4 × 4 + 1 and say which algorithm pays that cost.

## Chapter 7. The hash table and the linked list

**File:** `core/hash_table.py`.

Four tables live on every search:

| Table | What it stores |
| --- | --- |
| `visited` | The cell has been seen |
| `settled` | Dijkstra has finished this cell |
| `dist` | Steps for BFS and DFS, total cost for Dijkstra |
| `parent` | The previous cell. The start's parent is `""` |

The key of a cell is the string `"row,column"`.

The hash is a polynomial rolling hash. For each character, `digest = digest * 31 + code`, then `digest % capacity`. The bucket is an array slot. If two keys land in the same slot, that is a collision. The bucket holds a singly linked list. A new key is inserted at the head. Lookup walks that list until the key matches. That is separate chaining, which is the Unit I list used inside the Unit V hash table.

The table starts at 16 buckets. When `size / capacity` is greater than 0.75, the capacity doubles and every key is inserted again. That keeps chains short, so a lookup stays expected O(1). The worst case of one chain is O(length of that chain).

Replacing a value does not add a second node. `put` walks the chain and overwrites the value when the key is already there. That is how distance and parent are updated.

**Questions**

1. What is a collision, and where does the second key go?
2. Why multiply by 31?
3. Why resize at load factor 0.75?
4. Which four facts does the search remember in hash tables?
5. Why is the parent's value for the start an empty string?

## Chapter 8. How the green line is drawn

When the destination is settled, `_rebuild` starts at the goal and follows `parent` until the empty string. The cells are collected goal-first, then reversed, so the list runs from the start to the goal.

The page turns that list into a polyline. Compare draws the Dijkstra line shifted slightly one way and the BFS line shifted the other way, so you can see both when they separate. If the two lists of cells are equal, one purple line is drawn.

`ui/app.py` does not contain the search. It only builds a `RouteSearch` and asks for `step` or `run`.

**Questions**

1. How do you recover the path after the search ends? You do not store the path during BFS.
2. Why is the list reversed?
3. Which file searches, and which file only draws?

## Chapter 9. Numbers you must not mix up

| Claim | True for |
| --- | --- |
| Fewest steps | BFS, when every step is one edge |
| Lowest travel cost | Dijkstra, when alley cells cost 4 |
| A route exists, not necessarily a short one | DFS |
| 5 steps, cost 17 | BFS, Hostel to CS Lab, alley open |
| 7 steps, cost 10 | Dijkstra, Hostel to CS Lab, alley open |
| 19 steps, cost 19, one purple line | Main Gate to Admin Block |
| No route | The goal is walled off, or every connecting road is closed |

If someone closes the alley and searches Hostel to CS Lab again, BFS can no longer take those four cells. Both searches must use the roads that remain. Say that out loud: closing a road deletes vertices. It does not change the code of the queue.

**Questions**

1. Quote the Hostel to CS Lab numbers for both searches.
2. What happens to BFS if the alley is closed?
3. A friend says Dijkstra is always fewer steps. What do you answer?

## Chapter 10. Complexity

Let `N` be the number of walkable cells. Each cell has at most 4 neighbors.

| Algorithm | Time | Memory besides the map |
| --- | --- | --- |
| BFS | O(N) | queue + hash tables |
| DFS | O(N) | stack + hash tables |
| Dijkstra | O(N log N), counting duplicate heap entries | heap + hash tables |

Queue enqueue and dequeue are O(1). Stack push and pop are O(1). Heap push and pop are O(log n). Hash get and put are expected O(1).

A linear scan of every cell for each step would be slower and is not what this program does. The hash table is why "have I seen this cell?" is not a walk down a list of all visited cells.

**Questions**

1. Why is Dijkstra O(N log N) while BFS is O(N)?
2. Why is one hash-table lookup expected O(1) and not guaranteed O(1)?

## Chapter 11. Short answers for the room

**Why this project for the syllabus?**  
Unit V asks for BFS, DFS, and a shortest path on a graph, and for a heap as a priority queue. Unit III asks for a circular queue. The campus is that graph, and Compare shows the queue and the heap choosing different roads.

**Did you use library search code?**  
No. The queue, stack, heap, and hash table are written in `core/`. The search is `RouteSearch` in `engine/pathfinder.py`.

**Why not a trie?**  
A trie answers prefix search. This problem is a path on a graph. The structures are the ones the path needs.

**What is the parent pointer for?**  
To draw the route after the search. The search decides the next cell. The parent chain is the route.

**What if start and destination are the same?**  
The page rejects that. You must pick two places.

**What if there is no route?**  
The frontier becomes empty. `found` stays false. The page says no walk was found.

**Is the map the real RVCE layout, to scale?**  
No. It is a grid model of a college: the places a student walks between, with one expensive shortcut. The graph rules are what the viva is about.

**Name the places.**  
Main Gate, Hostel, CS Lab, Library, Canteen, Admin Block, Auditorium, Mechanical, ECE Block, Workshop, Parking, Medical Centre, Sports Ground.

## Chapter 12. A 15-minute viva order

1. Open the page. Say the problem in two sentences.
2. Compare Hostel to CS Lab. Point at green, blue, and the numbers 5/17 and 7/10.
3. Explain the queue, then the heap, using those two numbers.
4. Compare Main Gate to Admin Block. Explain why one purple line is correct.
5. Click two road cells closed, or close the alley, and run the search again. Say that the graph changed and the structures did not.
6. If asked about code: open `core/queue.py` for modulo, `core/heap.py` for parent index `(i - 1) // 2`, `core/hash_table.py` for the linked-list node, and `engine/pathfinder.py` for the parent walk.

Stop there. Do not describe a structure you did not use.
