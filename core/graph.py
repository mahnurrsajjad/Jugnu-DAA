"""
The city as a weighted graph.

Nodes  = places (homes, campus, hospitals, shelters ...)
Edges  = roads (undirected)
Weight = distance x traffic factor x danger factor  (see Road.cost)

Stored as an adjacency list: {node_id: [(neighbour_id, road), ...]}
Memory O(V + E).
"""
import math

DISASTERS = ("flood", "fire", "earthquake")
DANGER_MULTIPLIER = 3.0          # how strongly risk pushes a road's cost up
CITY_SPEED_KMH = 30.0            # average speed on a free road


def haversine_km(lat1, lon1, lat2, lon2):
    """Straight-line distance on the earth's surface (km)."""
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


class Place:
    def __init__(self, pid, name, kind, lat, lon, unsafe_in=""):
        self.id = pid
        self.unsafe_in = {x for x in unsafe_in.split(",") if x}   # disasters where this shelter is not safe
        self.name = name
        self.kind = kind          # area | campus | hospital | shelter | industrial | landmark
        self.lat = lat
        self.lon = lon

    @property
    def is_safe_zone(self):
        return self.kind in ("hospital", "shelter")

    def safe_during(self, disaster):
        return self.is_safe_zone and disaster not in self.unsafe_in


class Road:
    def __init__(self, rid, a, b, distance_km, traffic, risk):
        self.id = rid
        self.a = a
        self.b = b
        self.distance_km = distance_km
        self.traffic = traffic            # 0 = empty road, 1 = full jam
        self.risk = dict(risk)            # {"flood": 0..1, "fire": 0..1, "earthquake": 0..1}
        self.blocked = False

    def other(self, node):
        return self.b if node == self.a else self.a

    def cost(self, disaster):
        """Weight used by every routing algorithm. Always >= distance."""
        return (self.distance_km
                * (1 + self.traffic)
                * (1 + DANGER_MULTIPLIER * self.risk.get(disaster, 0.0)))

    def minutes(self):
        speed = CITY_SPEED_KMH / (1 + self.traffic)
        return self.distance_km / speed * 60


class CityGraph:
    def __init__(self):
        self.places = {}          # id -> Place
        self.roads = {}           # id -> Road
        self.adj = {}             # id -> [(neighbour, road)]

    # ---- building ------------------------------------------------------
    def add_place(self, place):
        self.places[place.id] = place
        self.adj.setdefault(place.id, [])

    def add_road(self, road):
        self.roads[road.id] = road
        self.adj[road.a].append((road.b, road))
        self.adj[road.b].append((road.a, road))

    # ---- queries -------------------------------------------------------
    def neighbours(self, node):
        """Open roads only: blocked roads are invisible to every algorithm."""
        for nb, road in self.adj[node]:
            if not road.blocked:
                yield nb, road

    def safe_zones(self, disaster=None):
        """Shelters/hospitals. With a disaster, drops the ones unsafe in it
        (e.g. a low-lying ground is no shelter during a flood)."""
        if disaster is None:
            return [p.id for p in self.places.values() if p.is_safe_zone]
        return [p.id for p in self.places.values() if p.safe_during(disaster)]

    def straight_km(self, u, v):
        a, b = self.places[u], self.places[v]
        return haversine_km(a.lat, a.lon, b.lat, b.lon)

    def path_stats(self, path, disaster):
        """Distance, minutes and a 0-100 safety score for a node path."""
        dist = mins = cost = 0.0
        worst = 0.0
        for u, v in zip(path, path[1:]):
            road = self.road_between(u, v)
            dist += road.distance_km
            mins += road.minutes()
            cost += road.cost(disaster)
            worst = max(worst, road.risk.get(disaster, 0.0))
        return {
            "distance_km": round(dist, 2),
            "minutes": round(mins, 1),
            "cost": round(cost, 3),
            "safety": round(100 * (1 - worst)),
        }

    def road_between(self, u, v):
        for nb, road in self.adj[u]:
            if nb == v:
                return road
        return None
