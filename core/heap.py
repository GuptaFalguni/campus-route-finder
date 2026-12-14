"""Binary min-heap. The smallest item sits at the root.

Dijkstra uses this as a priority queue: each entry is (cost, row, column),
and pop always returns the cheapest unfinished cell.
"""


class MinHeap:
    def __init__(self):
        self._data = []

    def __len__(self):
        return len(self._data)

    def peek(self):
        if not self._data:
            raise IndexError("peek from empty heap")
        return self._data[0]

    def push(self, item):
        self._data.append(item)
        self._sift_up(len(self._data) - 1)

    def pop(self):
        if not self._data:
            raise IndexError("pop from empty heap")
        last = self._data.pop()
        if not self._data:
            return last
        root = self._data[0]
        self._data[0] = last
        self._sift_down(0)
        return root

    def _sift_up(self, index):
        while index > 0:
            parent = (index - 1) // 2
            if not self._data[index] < self._data[parent]:
                break
            self._data[index], self._data[parent] = self._data[parent], self._data[index]
            index = parent

    def _sift_down(self, index):
        size = len(self._data)
        while True:
            left = 2 * index + 1
            right = left + 1
            smallest = index
            if left < size and self._data[left] < self._data[smallest]:
                smallest = left
            if right < size and self._data[right] < self._data[smallest]:
                smallest = right
            if smallest == index:
                return
            self._data[index], self._data[smallest] = self._data[smallest], self._data[index]
            index = smallest
