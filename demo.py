"""Step through a campus route in the terminal.

    python demo.py
"""

from data.campus import default_campus
from engine.pathfinder import RouteSearch


def main():
    campus = default_campus()
    names = list(campus.landmarks)
    print("Places:", ", ".join(names))
    start = campus.landmarks["Hostel"]
    goal = campus.landmarks["CS Lab"]
    print("Walking from Hostel to CS Lab with BFS. Press Enter for the next step.\n")
    search = RouteSearch(campus, start, goal, "bfs")
    while not search.done:
        try:
            input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        snap = search.step()
        print(snap["message"])
    print("Done.")


if __name__ == "__main__":
    main()
