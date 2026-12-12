"""
Emergency priority management.

Greedy rule: always evacuate the most urgent person next, where urgency is
    1. group (injured > elderly > children > general)
    2. less time left (earliest deadline first)
    3. higher risk at their location
A hand-written min-heap gives us "most urgent next" in O(log n).
Ordering everyone: n pushes + n pops = O(n log n).
"""
from .heap import MinHeap

GROUP_RANK = {"injured": 0, "elderly": 1, "children": 2, "general": 3}
GROUP_LABEL = {"injured": "Injured", "elderly": "Elderly",
               "children": "Children", "general": "General"}
# value per person, used later by resource allocation
GROUP_VALUE = {"injured": 10, "elderly": 7, "children": 6, "general": 3}


def urgency_key(person):
    return (GROUP_RANK[person["group"]], person["minutes_left"], -person["risk"])


def evacuation_order(people):
    heap = MinHeap()
    for p in people:
        heap.push(urgency_key(p), p)
    order = []
    while not heap.is_empty():
        _, p = heap.pop()
        order.append(p)
    return order
