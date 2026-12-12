"""
Empirical timing: how each algorithm grows as the city gets bigger.
Random "cities" are built by scattering places and joining each one to its
nearest few neighbours (so the graph looks like a road network).
"""
import random
import time

from .graph import CityGraph, Place, Road, haversine_km
from .routing import dijkstra, a_star, floyd_warshall, floyd_lookup, brute_force
from .allocation import allocate_dp, allocate_greedy


def random_city(n, seed=7, links=3, single_target=False):
    rnd = random.Random(seed)
    g = CityGraph()
    for i in range(n):
        if single_target:
            kind = "shelter" if i == n - 1 else "area"
        else:
            kind = "shelter" if i % 9 == 0 and i else "area"
        g.add_place(Place(i, f"P{i}", kind, 33.70 + rnd.random() * 0.12,
                          72.70 + rnd.random() * 0.15))
    rid = 0
    seen = set()
    for i in range(n):
        pi = g.places[i]
        near = sorted((haversine_km(pi.lat, pi.lon, g.places[j].lat, g.places[j].lon), j)
                      for j in range(n) if j != i)[:links]
        for d, j in near:
            key = (min(i, j), max(i, j))
            if key in seen:
                continue
            seen.add(key)
            g.add_road(Road(rid, i, j, d * 1.3, rnd.random() * 0.8,
                            {"flood": rnd.random(), "fire": rnd.random(),
                             "earthquake": rnd.random()}))
            rid += 1
    if not g.safe_zones():
        g.places[n - 1].kind = "shelter"
    return g


def _time(fn, repeat=3):
    best = float("inf")
    out = None
    for _ in range(repeat):
        t = time.perf_counter()
        out = fn()
        best = min(best, time.perf_counter() - t)
    return best * 1000, out


def routing_benchmark(sizes=(6, 8, 10, 12, 14, 25, 50, 100, 200), brute_limit=14):
    rows = []
    for n in sizes:
        g = random_city(n, links=5, single_target=True)
        src, targets = 0, g.safe_zones()
        d_ms, d = _time(lambda: dijkstra(g, src, targets, "flood"))
        a_ms, a = _time(lambda: a_star(g, src, targets, "flood"))
        f_ms, table = _time(lambda: floyd_warshall(g, "flood"), repeat=1)
        q_ms, _ = _time(lambda: floyd_lookup(table, src, targets))
        b_ms = None
        if n <= brute_limit:
            b_ms, _ = _time(lambda: brute_force(g, src, targets, "flood"), repeat=1)
        rows.append({"places": n, "Dijkstra": d_ms, "A*": a_ms,
                     "Floyd (build)": f_ms, "Floyd (lookup)": q_ms,
                     "Brute force": b_ms,
                     "dijkstra_nodes": d["explored"], "astar_nodes": a["explored"]})
    return rows


def allocation_benchmark(sizes=(10, 50, 100, 200, 400)):
    rnd = random.Random(3)
    rows = []
    for n in sizes:
        reqs = [{"id": i, "weight": rnd.randint(1, 8), "value": rnd.randint(5, 80)}
                for i in range(n)]
        fleet = [{"id": k, "name": f"V{k}", "capacity": rnd.choice([6, 12, 30])}
                 for k in range(max(2, n // 6))]
        dp = allocate_dp(reqs, fleet)
        gr = allocate_greedy(reqs, fleet)
        rows.append({"requests": n, "DP ms": dp["ms"], "Greedy ms": gr["ms"],
                     "DP value": dp["total_value"], "Greedy value": gr["total_value"]})
    return rows
