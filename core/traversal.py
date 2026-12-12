"""
Dynamic route updating: BFS / DFS connectivity checks.

When a road gets blocked we first ask a cheap question:
    "Can this place still reach ANY safe zone at all?"
BFS answers it in O(V + E). Only if the answer is yes do we re-run
Dijkstra/A*. If not, the place is cut off and needs an air/boat rescue.
"""
from collections import deque


def bfs_reachable(graph, source):
    """Return the set of places reachable from source (open roads only)."""
    seen = {source}
    queue = deque([source])
    while queue:
        u = queue.popleft()
        for v, _ in graph.neighbours(u):
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return seen


def dfs_reachable(graph, source):
    """Same answer as BFS, iterative DFS with an explicit stack."""
    seen = set()
    stack = [source]
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u)
        for v, _ in graph.neighbours(u):
            if v not in seen:
                stack.append(v)
    return seen


def connected_components(graph):
    """Groups of places that can reach each other (via repeated BFS)."""
    left = set(graph.places)
    groups = []
    while left:
        start = next(iter(left))
        comp = bfs_reachable(graph, start)
        groups.append(comp)
        left -= comp
    return groups


def cut_off_places(graph):
    """Places that cannot reach any safe zone any more."""
    safe = set(graph.safe_zones())
    stranded = []
    for comp in connected_components(graph):
        if not (comp & safe):
            stranded.extend(comp)
    return stranded
