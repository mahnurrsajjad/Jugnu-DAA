# Jugnu · Smart Evacuation Route Planner

CSC301 Design and Analysis of Algorithms project, COMSATS University Islamabad (Wah Campus).
Mahnoor Sajjad (FA24-BCS-053) · Eman Nasir Malik (FA24-BCS-027)

Jugnu (the firefly) finds the safest way out during a flood, fire or earthquake in Wah Cantt and Taxila,
re-routes when roads close, decides who is evacuated first, and assigns rescue vehicles.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

The map tiles and fonts load from the internet, so keep Wi-Fi on during the demo.
The database `data/jugnu.db` is created automatically on the first run. Delete it to reset all data.

## What is where

| Folder | What it holds |
|---|---|
| `core/heap.py` | Binary min-heap (used by Dijkstra, A* and the priority queue) |
| `core/routing.py` | Dijkstra, A*, Floyd–Warshall, brute force |
| `core/traversal.py` | BFS, DFS, connected components, cut-off places |
| `core/priority.py` | Greedy evacuation order |
| `core/sorting.py` | Merge sort |
| `core/allocation.py` | 0/1 knapsack (DP) and greedy vehicle allocation |
| `core/benchmark.py` | Timing experiments on growing random cities |
| `data/db.py` | SQLite tables and the Wah/Taxila seed data |
| `ui/` | Mascot, theme and map drawing |
| `tests/` | `python tests/test_algorithms.py` checks every algorithm |

All algorithms are written by hand. No graph or algorithm library is used.
Place coordinates are approximate.
