# Campus Route Finder

Data Structures project for **CS233AI**. You pick two places on a small campus and watch a route get drawn.

The full write-up is in [PROJECT.md](PROJECT.md): problem statement, why this project, what it does, syllabus topics, and the architecture.

There is nothing to type. **Hostel** and **CS Lab** are already selected.

## Run

```bash
pip install -r requirements.txt
streamlit run ui/app.py
```

## What to do on the screen

1. Leave the start as Hostel and the destination as CS Lab.
2. Press **Next step**. The cell you just checked turns blue. Gold cells are still waiting.
3. Press **Show full route** when you want the green path at once.
4. Switch the search and press **Reset**, then **Show full route** again.

| Choice | What you see |
| --- | --- |
| BFS | A queue. The green path goes through the tan alley. Fewest steps. |
| DFS | A stack. The path is longer because it follows one road until it dead-ends. |
| Dijkstra | A min-heap. Tan cells cost 4, so the green path walks around the alley. |

The gold chip in the panel is the front of the queue, the top of the stack, or the cheapest heap cell.

## What to say

- BFS uses a circular queue. The oldest cell is checked first, so every road costs one step and the path is shortest in steps.
- DFS uses a stack. The newest cell is checked first, so it dives down one corridor.
- Dijkstra uses a min-heap. Crowded alley cells cost 4. The heap always settles the cheapest unfinished cell.
- A hash table stores which cells are already checked and which cell led there, so the green path can be drawn back to the start. Collisions use a linked list.

## Tests

```bash
python -m unittest tests.test_structures -v
```

## Files

- `core/queue.py` — circular queue
- `core/stack.py` — array stack
- `core/heap.py` — min-heap
- `core/hash_table.py` — hash table with chaining
- `data/campus.py` — the map
- `engine/pathfinder.py` — one step of BFS, DFS, or Dijkstra
- `ui/app.py` — the page
