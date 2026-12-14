"""Tests for the queue, stack, heap, hash table, and campus search."""

import unittest

from core.hash_table import HashTable
from core.heap import MinHeap
from core.queue import CircularQueue
from core.stack import Stack
from data.campus import Campus, CampusView, WalkMap, default_campus
from engine.pathfinder import RouteSearch


class QueueTests(unittest.TestCase):
    def test_wraps_and_grows(self):
        queue = CircularQueue(capacity=3)
        queue.enqueue("a")
        queue.enqueue("b")
        queue.enqueue("c")
        self.assertEqual(queue.dequeue(), "a")
        queue.enqueue("d")
        self.assertEqual(queue.items(), ["b", "c", "d"])
        queue.enqueue("e")
        self.assertEqual(queue.items(), ["b", "c", "d", "e"])

    def test_empty_dequeue_raises(self):
        with self.assertRaises(IndexError):
            CircularQueue().dequeue()


class StackTests(unittest.TestCase):
    def test_lifo_and_empty_pop(self):
        stack = Stack()
        stack.push(1)
        stack.push(2)
        self.assertEqual(stack.pop(), 2)
        self.assertEqual(stack.peek(), 1)
        stack.pop()
        with self.assertRaises(IndexError):
            stack.pop()


class HeapTests(unittest.TestCase):
    def test_pops_smallest_first(self):
        heap = MinHeap()
        for item in ((5, 0, 0), (1, 1, 1), (4, 2, 2), (2, 3, 3)):
            heap.push(item)
        popped = [heap.pop()[0] for _ in range(4)]
        self.assertEqual(popped, [1, 2, 4, 5])

    def test_empty_pop_raises(self):
        with self.assertRaises(IndexError):
            MinHeap().pop()


class HashTableTests(unittest.TestCase):
    def test_put_get_replace_delete(self):
        table = HashTable(capacity=4)
        table.put("1,1", 0)
        table.put("1,2", 4)
        table.put("1,1", 1)
        self.assertEqual(table.get("1,1"), 1)
        self.assertEqual(table.get("missing", 0), 0)
        self.assertTrue(table.delete("1,2"))
        self.assertFalse(table.contains("1,2"))
        self.assertEqual(table.size, 1)

    def test_chaining_records_collisions(self):
        table = HashTable(capacity=1, autogrow=False)
        table.put("alpha", 1)
        table.put("beta", 2)
        table.put("gamma", 3)
        self.assertGreater(table.collisions, 0)
        self.assertEqual(sorted(key for key, _ in table.items()), ["alpha", "beta", "gamma"])


class RouteTests(unittest.TestCase):
    def _split_map(self):
        return Campus(
            [
                "#######",
                "#S~~~G#",
                "#.....#",
                "#######",
            ]
        )

    def test_bfs_is_shorter_in_steps_than_dijkstra_is_in_cost(self):
        campus = self._split_map()
        start, goal = (1, 1), (1, 5)
        bfs = RouteSearch(campus, start, goal, "bfs").run()
        dijkstra = RouteSearch(campus, start, goal, "dijkstra").run()
        self.assertTrue(bfs["found"] and dijkstra["found"])
        self.assertLess(len(bfs["path"]), len(dijkstra["path"]))
        self.assertLess(dijkstra["cost"], _travel_cost(campus, bfs["path"]))

    def test_dfs_reaches_the_lab(self):
        campus = default_campus()
        snap = RouteSearch(
            campus, campus.landmarks["Hostel"], campus.landmarks["CS Lab"], "dfs"
        ).run()
        self.assertTrue(snap["found"])
        self.assertEqual(snap["path"][0], campus.landmarks["Hostel"])
        self.assertEqual(snap["path"][-1], campus.landmarks["CS Lab"])

    def test_route_does_not_cut_through_other_buildings(self):
        campus = default_campus()
        start = campus.landmarks["Medical Centre"]
        goal = campus.landmarks["CS Lab"]
        snap = RouteSearch(WalkMap(campus, start, goal), start, goal, "bfs").run()
        self.assertTrue(snap["found"])
        entered = {campus.cell(point) for point in snap["path"] if campus.cell(point).isalpha()}
        self.assertEqual(entered, {"N", "D"})

    def test_closed_road_is_a_wall(self):
        campus = default_campus()
        alley = (1, 2)
        view = CampusView(campus, {alley})
        self.assertTrue(view.is_wall(alley))
        self.assertNotIn(alley, view.neighbors((1, 1)))

    def test_blocked_goal_has_no_route(self):
        campus = Campus(["###", "#S#", "###", "#G#", "###"])
        snap = RouteSearch(campus, (1, 1), (3, 1), "bfs").run()
        self.assertFalse(snap["found"])
        self.assertEqual(snap["path"], [])


def _travel_cost(campus, path):
    return sum(campus.cost(point) for point in path[1:])


if __name__ == "__main__":
    unittest.main()
