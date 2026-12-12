"""
Binary min-heap, written by hand (no heapq).

Used in three places:
  - Dijkstra and A* (pick the cheapest node next)
  - Emergency priority queue (pick the most urgent person next)

push / pop  -> O(log n)
peek        -> O(1)
"""


class MinHeap:
    def __init__(self):
        self._data = []      # list of (key, order, item)
        self._order = 0      # tie-breaker so equal keys keep insertion order

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        return len(self._data) == 0

    def push(self, key, item):
        self._data.append((key, self._order, item))
        self._order += 1
        self._sift_up(len(self._data) - 1)

    def peek(self):
        if self.is_empty():
            raise IndexError("peek from empty heap")
        key, _, item = self._data[0]
        return key, item

    def pop(self):
        if self.is_empty():
            raise IndexError("pop from empty heap")
        last = len(self._data) - 1
        self._swap(0, last)
        key, _, item = self._data.pop()
        if self._data:
            self._sift_down(0)
        return key, item

    # ---- helpers -------------------------------------------------------
    def _less(self, i, j):
        a, b = self._data[i], self._data[j]
        return (a[0], a[1]) < (b[0], b[1])

    def _swap(self, i, j):
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def _sift_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self._less(i, parent):
                self._swap(i, parent)
                i = parent
            else:
                break

    def _sift_down(self, i):
        n = len(self._data)
        while True:
            left, right = 2 * i + 1, 2 * i + 2
            smallest = i
            if left < n and self._less(left, smallest):
                smallest = left
            if right < n and self._less(right, smallest):
                smallest = right
            if smallest == i:
                break
            self._swap(i, smallest)
            i = smallest
