"""Run with:  python -m pytest tests  (or python tests/test_algorithms.py)"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.heap import MinHeap
from core.sorting import merge_sort
from core.routing import dijkstra, a_star, floyd_warshall, floyd_lookup, brute_force
from core.traversal import bfs_reachable, dfs_reachable, cut_off_places
from core.allocation import knapsack, allocate_dp, allocate_greedy
from core.priority import evacuation_order
from core.benchmark import random_city


def test_heap_sorts():
    data = [random.random() for _ in range(500)]
    h = MinHeap()
    for x in data:
        h.push(x, x)
    assert [h.pop()[1] for _ in data] == sorted(data)


def test_merge_sort():
    data = [random.randint(0, 99) for _ in range(300)]
    assert merge_sort(data) == sorted(data)
    assert merge_sort(data, reverse=True) == sorted(data, reverse=True)


def test_all_routers_agree():
    for seed in range(15):
        g = random_city(12, seed=seed)
        t = g.safe_zones()
        for dis in ("flood", "fire", "earthquake"):
            d = dijkstra(g, 0, t, dis)
            a = a_star(g, 0, t, dis)
            f = floyd_lookup(floyd_warshall(g, dis), 0, t)
            b = brute_force(g, 0, t, dis)
            assert abs(d["cost"] - a["cost"]) < 1e-9
            assert abs(d["cost"] - f["cost"]) < 1e-9
            assert abs(d["cost"] - b["cost"]) < 1e-9


def test_bfs_dfs_same():
    g = random_city(40, seed=2)
    assert bfs_reachable(g, 0) == dfs_reachable(g, 0)


def test_blocking_cuts_off():
    g = random_city(20, seed=4)
    for nb, road in g.adj[0]:
        road.blocked = True
    assert 0 in cut_off_places(g) or g.places[0].is_safe_zone
    assert dijkstra(g, 0, g.safe_zones(), "flood")["path"] in ([], [0])


def test_knapsack_small():
    items = [{"id": 1, "weight": 1, "value": 1}, {"id": 2, "weight": 3, "value": 4},
             {"id": 3, "weight": 4, "value": 5}, {"id": 4, "weight": 5, "value": 7}]
    best, chosen, _ = knapsack(items, 7)
    assert best == 9 and {c["id"] for c in chosen} == {2, 3}


def test_dp_never_worse_on_single_vehicle():
    rnd = random.Random(1)
    for _ in range(50):
        reqs = [{"id": i, "weight": rnd.randint(1, 6), "value": rnd.randint(1, 30)}
                for i in range(10)]
        fleet = [{"id": 0, "name": "v", "capacity": 12}]
        assert allocate_dp(reqs, fleet)["total_value"] >= allocate_greedy(reqs, fleet)["total_value"]


def test_priority_order():
    people = [{"group": "general", "minutes_left": 5, "risk": 1},
              {"group": "injured", "minutes_left": 90, "risk": 0},
              {"group": "elderly", "minutes_left": 10, "risk": 0.5}]
    order = evacuation_order(people)
    assert [p["group"] for p in order] == ["injured", "elderly", "general"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok ", name)
