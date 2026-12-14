"""Hash table with separate chaining.

Each bucket is a singly linked list (Unit I). Collisions — different keys
that land in the same bucket — are stored one after another in that list.
Lookup is expected O(1) when the table is resized to keep chains short.
"""


class _Node:
    def __init__(self, key, value, nxt=None):
        self.key = key
        self.value = value
        self.next = nxt


class HashTable:
    def __init__(self, capacity=16, autogrow=True):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.autogrow = autogrow
        self.buckets = [None] * capacity
        self.size = 0
        self.collisions = 0

    def _index(self, key):
        # Polynomial rolling hash, then modulo the bucket count.
        digest = 0
        for ch in str(key):
            digest = (digest * 31 + ord(ch)) & 0xFFFFFFFF
        return digest % self.capacity

    def put(self, key, value):
        """Insert or replace. Returns True when a new key was added."""
        index = self._index(key)
        node = self.buckets[index]
        if node is not None:
            self.collisions += 1
        while node is not None:
            if node.key == key:
                node.value = value
                return False
            node = node.next
        self.buckets[index] = _Node(key, value, self.buckets[index])
        self.size += 1
        if self.autogrow and self.size / self.capacity > 0.75:
            self._resize(self.capacity * 2)
        return True

    def get(self, key, default=None):
        node = self.buckets[self._index(key)]
        while node is not None:
            if node.key == key:
                return node.value
            node = node.next
        return default

    def contains(self, key):
        return self.get(key, _MISSING) is not _MISSING

    def delete(self, key):
        index = self._index(key)
        prev = None
        node = self.buckets[index]
        while node is not None:
            if node.key == key:
                if prev is None:
                    self.buckets[index] = node.next
                else:
                    prev.next = node.next
                self.size -= 1
                return True
            prev = node
            node = node.next
        return False

    def items(self):
        for head in self.buckets:
            node = head
            while node is not None:
                yield node.key, node.value
                node = node.next

    def chain_lengths(self):
        lengths = []
        for head in self.buckets:
            count = 0
            node = head
            while node is not None:
                count += 1
                node = node.next
            if count:
                lengths.append(count)
        return lengths

    def _resize(self, new_capacity):
        old_items = list(self.items())
        self.capacity = new_capacity
        self.buckets = [None] * new_capacity
        self.size = 0
        self.collisions = 0
        for key, value in old_items:
            self.put(key, value)


class _Missing:
    pass


_MISSING = _Missing()
