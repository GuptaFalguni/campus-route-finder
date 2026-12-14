# Campus Route Finder

Data Structures project for **CS233AI**, Semester III, RV College of Engineering.

You choose two places on a college campus and watch a walking route get drawn. The full write-up — problem, syllabus map, and architecture — is in [PROJECT.md](PROJECT.md).  
The chapter-by-chapter viva book is in [VIVA.md](VIVA.md).

## Run

```bash
pip install -r requirements.txt
streamlit run ui/app.py
```

Tests:

```bash
python -m unittest tests.test_structures -v
```

Terminal version of one BFS walk:

```bash
python demo.py
```

## What the page does

Hostel and CS Lab are already selected. You do not type a search.

| Control | What happens |
| --- | --- |
| Start / Destination | Any of 13 places: Main Gate, Hostel, CS Lab, Library, Canteen, Admin Block, Auditorium, Mechanical, ECE Block, Workshop, Parking, Medical Centre, Sports Ground. |
| BFS | Circular queue. Fewest steps. Uses the tan alley when it is the short way. |
| DFS | Stack. Follows one road until it ends, then turns back. The route is often long. |
| Dijkstra | Min-heap. Lowest cost. Each tan alley cell costs 4, so the long way around can be cheaper. |
| Next step | Expand one cell. |
| Play | Keep expanding until the route is found. |
| Full route | Finish the selected search and draw one green line. |
| Compare | Draw BFS and Dijkstra together. Green is only BFS, blue is only Dijkstra, purple is on both. |
| Click a road | Close that cell. Earlier closed roads stay closed. Click a red cell to open it. |
| Close the whole alley | Close all four crowded cells at once. |
| Reset | Open every closed road and clear the search. |

The line stays on roads. It enters a building only when that building is the start or the destination, so it does not cut through the auditorium or the library.

**Hostel → CS Lab** is the pair that splits the searches: BFS is 5 steps through the alley (cost 17), Dijkstra walks around (7 steps, cost 10). **Main Gate → Admin Block** uses only cost-1 roads, so both searches draw the same purple line.

## Files

```
ui/app.py                 page
engine/pathfinder.py      one step of BFS, DFS, or Dijkstra
data/campus.py            map, closed roads, and the walk rule
core/queue.py             circular queue
core/stack.py             array stack
core/heap.py              binary min-heap
core/hash_table.py        hash table with chaining
tests/test_structures.py
demo.py
```
