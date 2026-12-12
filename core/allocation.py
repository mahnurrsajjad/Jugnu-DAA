"""
Resource allocation: which vehicle picks up which group of people.

Item   = a pickup request (people waiting at one place)
weight = number of people     value = urgency points (see priority.GROUP_VALUE)
Bag    = a vehicle with a seat capacity

Step 1  Merge sort the requests by value (most urgent first).
Step 2a DP:     fill each vehicle with a 0/1 knapsack (optimal per vehicle).
Step 2b Greedy: fill vehicles by best value-per-seat (fast, may miss optimum).
Then we compare both.
"""
import time
from .sorting import merge_sort


# ------------------------------------------------------------------------
# 0/1 knapsack, bottom-up DP
#   dp[i][c] = best value using the first i items with capacity c
#   dp[i][c] = max(dp[i-1][c],  dp[i-1][c-w_i] + v_i)   if w_i <= c
#   Time O(n * C), Space O(n * C)   (pseudo-polynomial)
# ------------------------------------------------------------------------
def knapsack(items, capacity):
    n = len(items)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = items[i - 1]["weight"], items[i - 1]["value"]
        for c in range(capacity + 1):
            dp[i][c] = dp[i - 1][c]
            if w <= c and dp[i - 1][c - w] + v > dp[i][c]:
                dp[i][c] = dp[i - 1][c - w] + v
    # backtrack to find which items were taken
    chosen, c = [], capacity
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            chosen.append(items[i - 1])
            c -= items[i - 1]["weight"]
    return dp[n][capacity], chosen[::-1], dp


def allocate_dp(requests, vehicles):
    start = time.perf_counter()
    pending = merge_sort(requests, key=lambda r: r["value"], reverse=True)
    plan, first_table = [], None
    for vh in merge_sort(vehicles, key=lambda v: v["capacity"], reverse=True):
        if not pending:
            plan.append({"vehicle": vh, "picked": [], "value": 0, "seats": 0})
            continue
        value, picked, table = knapsack(pending, vh["capacity"])
        if first_table is None:
            first_table = {"items": list(pending), "table": table, "vehicle": vh}
        ids = {r["id"] for r in picked}
        pending = [r for r in pending if r["id"] not in ids]
        plan.append({"vehicle": vh, "picked": picked, "value": value,
                     "seats": sum(r["weight"] for r in picked)})
    ms = (time.perf_counter() - start) * 1000
    return _summary(plan, pending, ms, first_table)


def allocate_greedy(requests, vehicles):
    start = time.perf_counter()
    pending = merge_sort(requests, key=lambda r: r["value"] / r["weight"], reverse=True)
    fleet = merge_sort(vehicles, key=lambda v: v["capacity"], reverse=True)
    plan = [{"vehicle": vh, "picked": [], "value": 0, "seats": 0} for vh in fleet]
    left = []
    for req in pending:                      # first-fit by best value per seat
        for slot in plan:
            if slot["seats"] + req["weight"] <= slot["vehicle"]["capacity"]:
                slot["picked"].append(req)
                slot["seats"] += req["weight"]
                slot["value"] += req["value"]
                break
        else:
            left.append(req)
    ms = (time.perf_counter() - start) * 1000
    return _summary(plan, left, ms, None)


def _summary(plan, left, ms, table):
    return {
        "plan": plan,
        "left": left,
        "total_value": sum(p["value"] for p in plan),
        "people_moved": sum(p["seats"] for p in plan),
        "ms": ms,
        "table": table,
    }
