"""Circular queue stored in a fixed array.

The front and rear indexes wrap around with modulo, so deleting from the
front does not shift every item. When the array is full the queue grows.
This is the Unit III circular queue.
"""


class CircularQueue:
    def __init__(self, capacity=8):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self._data = [None] * capacity
        self._front = 0
        self._rear = 0
        self.size = 0

    def __len__(self):
        return self.size

    def enqueue(self, item):
        if self.size == self.capacity:
            self._grow()
        self._data[self._rear] = item
        self._rear = (self._rear + 1) % self.capacity
        self.size += 1

    def dequeue(self):
        if self.size == 0:
            raise IndexError("dequeue from empty queue")
        item = self._data[self._front]
        self._data[self._front] = None
        self._front = (self._front + 1) % self.capacity
        self.size -= 1
        return item

    def front(self):
        if self.size == 0:
            raise IndexError("front of empty queue")
        return self._data[self._front]

    def items(self):
        """Front of the queue first."""
        out = []
        index = self._front
        for _ in range(self.size):
            out.append(self._data[index])
            index = (index + 1) % self.capacity
        return out

    def _grow(self):
        larger = [None] * (self.capacity * 2)
        index = self._front
        for slot in range(self.size):
            larger[slot] = self._data[index]
            index = (index + 1) % self.capacity
        self._data = larger
        self.capacity = len(larger)
        self._front = 0
        self._rear = self.size
