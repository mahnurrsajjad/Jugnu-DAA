"""
Route optimisation module (all hand-written).

Every function answers the same question:
    "From `source`, what is the cheapest path to ANY safe zone?"
so their answers can be compared against each other.

Each returns a dict:
    path      list of node ids (empty if no safe zone is reachable)
    cost      total weight of that path
    explored  how many nodes / paths the algorithm had to look at
"""
from .heap import MinHeap

INF = float("inf")


def _rebuild(parent, end):
    path = []
    while end is not None:
        path.append(end)
        end = parent[end]
    return path[::-1]


# ------------------------------------------------------------------------
# 1) Dijkstra  -  greedy edge relaxation
#    Time  O((V + E) log V) with a binary heap
#    Space O(V)
# ------------------------------------------------------------------------
def dijkstra(graph, source, targets, disaster):
    targets = set(targets)
    dist = {n: INF for n in graph.places}
    parent = {n: None for n in graph.places}
    dist[source] = 0.0
    heap = MinHeap()
    heap.push(0.0, source)
    done = set()
    explored = 0

    while not heap.is_empty():
        d, u = heap.pop()
        if u in done:
            continue                      # stale heap entry
        done.add(u)
        explored += 1
        if u in targets:                  # first safe zone popped = nearest
            return {"path": _rebuild(parent, u), "cost": d, "explored": explored}
        for v, road in graph.neighbours(u):
            nd = d + road.cost(disaster)
            if nd < dist[v]:              # relaxation
                dist[v] = nd
                parent[v] = u
                heap.push(nd, v)
    return {"path": [], "cost": INF, "explored": explored}


# ------------------------------------------------------------------------
# 2) A*  -  Dijkstra + a heuristic that "points" towards safety
#    h(n) = straight-line km to the closest safe zone.
#    Road cost >= road distance >= straight-line distance, so h never
#    over-estimates (admissible)  ->  A* still returns the optimal path.
#    Worst case same as Dijkstra, usually explores fewer nodes.
# ------------------------------------------------------------------------
def a_star(graph, source, targets, disaster):
    targets = set(targets)

    def h(n):
        return min(graph.straight_km(n, t) for t in targets) if targets else 0.0

    g = {n: INF for n in graph.places}
    parent = {n: None for n in graph.places}
    g[source] = 0.0
    heap = MinHeap()
    heap.push(h(source), source)
    done = set()
    explored = 0

    while not heap.is_empty():
        _, u = heap.pop()
        if u in done:
            continue
        done.add(u)
        explored += 1
        if u in targets:
            return {"path": _rebuild(parent, u), "cost": g[u], "explored": explored}
        for v, road in graph.neighbours(u):
            ng = g[u] + road.cost(disaster)
            if ng < g[v]:
                g[v] = ng
                parent[v] = u
                heap.push(ng + h(v), v)
    return {"path": [], "cost": INF, "explored": explored}


# ------------------------------------------------------------------------
# 3) Floyd-Warshall  -  all-pairs shortest paths (Dynamic Programming)
#    dist_k[i][j] = min(dist_{k-1}[i][j], dist_{k-1}[i][k] + dist_{k-1}[k][j])
#    Time O(V^3), Space O(V^2).  Run once, then every query is a lookup.
# ------------------------------------------------------------------------
def floyd_warshall(graph, disaster):
    nodes = list(graph.places)
    idx = {n: i for i, n in enumerate(nodes)}
    n = len(nodes)
    dist = [[INF] * n for _ in range(n)]
    nxt = [[None] * n for _ in range(n)]

    for i in range(n):
        dist[i][i] = 0.0
        nxt[i][i] = nodes[i]
    for road in graph.roads.values():
        if road.blocked:
            continue
        i, j, w = idx[road.a], idx[road.b], road.cost(disaster)
        if w < dist[i][j]:
            dist[i][j] = dist[j][i] = w
            nxt[i][j] = road.b
            nxt[j][i] = road.a

    for k in range(n):
        dk = dist[k]
        for i in range(n):
            dik = dist[i][k]
            if dik == INF:
                continue
            di = dist[i]
            for j in range(n):
                if dik + dk[j] < di[j]:
                    di[j] = dik + dk[j]
                    nxt[i][j] = nxt[i][k]

    return {"nodes": nodes, "index": idx, "dist": dist, "next": nxt}


def floyd_lookup(table, source, targets):
    """O(#targets) lookup + O(path length) to rebuild the path."""
    idx, dist, nxt = table["index"], table["dist"], table["next"]
    s = idx[source]
    best, best_t = INF, None
    for t in targets:
        if dist[s][idx[t]] < best:
            best, best_t = dist[s][idx[t]], t
    if best_t is None:
        return {"path": [], "cost": INF, "explored": len(targets)}
    path = [source]
    while path[-1] != best_t:
        path.append(nxt[idx[path[-1]]][idx[best_t]])
    return {"path": path, "cost": best, "explored": len(targets)}


# ------------------------------------------------------------------------
# 4) Brute force  -  try EVERY simple path (baseline / validation only)
#    Time O(V!) in the worst case. Fine for ~15 places, hopeless for 100.
# ------------------------------------------------------------------------
def brute_force(graph, source, targets, disaster, max_paths=300_000):
    targets = set(targets)
    best = {"path": [], "cost": INF}
    explored = 0
    path = [source]
    on_path = {source}

    def dfs(u, cost):
        nonlocal explored
        if explored >= max_paths:
            return
        if u in targets:
            explored += 1
            if cost < best["cost"]:
                best["cost"], best["path"] = cost, list(path)
            return                      # a path ends at the first safe zone it reaches
        for v, road in graph.neighbours(u):
            if v not in on_path:
                on_path.add(v)
                path.append(v)
                dfs(v, cost + road.cost(disaster))
                path.pop()
                on_path.remove(v)

    dfs(source, 0.0)
    return {"path": best["path"], "cost": best["cost"], "explored": explored,
            "capped": explored >= max_paths}
