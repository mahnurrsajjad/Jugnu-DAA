"""
SQLite storage for places, roads, vehicles and people.
The database file (jugnu.db) is created and filled the first time the app runs.
Coordinates are real positions in Wah Cantt / Taxila (OpenStreetMap / Wikipedia).
"""
import os
import sqlite3

from core.graph import CityGraph, Place, Road, haversine_km

DB_PATH = os.path.join(os.path.dirname(__file__), "jugnu_v2.db")
ROAD_FACTOR = 1.3   # real roads are ~30% longer than a straight line

PLACES = [
    # id, name, kind, lat, lon, [disasters where this safe zone is NOT safe]
    # Coordinates come from OpenStreetMap / Wikipedia.
    (1, "COMSATS Wah Campus", "campus", 33.74444, 72.78659),
    (2, "POF Hospital", "hospital", 33.75074, 72.78444, "fire"),
    (3, "Wah Cantt Railway Station", "landmark", 33.75817, 72.79295),
    (4, "University of Wah", "campus", 33.74170, 72.79084),
    (5, "POF Factories", "industrial", 33.77175, 72.77036),
    (6, "Wah Cantt Centre", "area", 33.77080, 72.75190),
    (7, "Lalarukh", "area", 33.78490, 72.72870),
    (8, "Wah General Hospital", "hospital", 33.77702, 72.71284),
    (9, "Wah Gardens", "shelter", 33.80130, 72.70104, "flood"),
    (10, "Christian Hospital Taxila", "hospital", 33.74601, 72.80336, "earthquake"),
    (11, "Taxila City", "area", 33.73730, 72.80064),
    (12, "Taxila Railway Station", "landmark", 33.74200, 72.81450),
    (13, "Taxila Museum Lawns", "shelter", 33.74590, 72.81860),
    (14, "HITEC University", "shelter", 33.72509, 72.81983),
    (15, "UET Taxila", "shelter", 33.76600, 72.82500, "flood"),
]

ROADS = [
    # a, b, traffic, flood, fire, earthquake
    (1, 2, 0.4, 0.2, 0.5, 0.2),
    (1, 4, 0.3, 0.2, 0.2, 0.2),
    (2, 3, 0.3, 0.3, 0.4, 0.3),
    (2, 5, 0.4, 0.1, 0.9, 0.3),
    (3, 5, 0.3, 0.2, 0.8, 0.3),
    (5, 6, 0.4, 0.2, 0.7, 0.2),
    (2, 6, 0.5, 0.2, 0.4, 0.2),
    (6, 7, 0.5, 0.3, 0.2, 0.3),
    (7, 8, 0.4, 0.3, 0.1, 0.3),
    (8, 9, 0.2, 0.7, 0.1, 0.2),
    (7, 9, 0.3, 0.6, 0.1, 0.3),
    (4, 11, 0.6, 0.4, 0.2, 0.4),
    (1, 11, 0.5, 0.8, 0.2, 0.4),
    (11, 10, 0.6, 0.3, 0.2, 0.5),
    (10, 12, 0.5, 0.3, 0.2, 0.5),
    (11, 12, 0.7, 0.4, 0.2, 0.6),
    (4, 10, 0.5, 0.4, 0.2, 0.4),
    (12, 13, 0.3, 0.2, 0.1, 0.3),
    (12, 14, 0.3, 0.3, 0.1, 0.3),
    (13, 14, 0.2, 0.2, 0.1, 0.2),
    (13, 15, 0.2, 0.3, 0.2, 0.3),
    (3, 15, 0.3, 0.5, 0.2, 0.4),
]

VEHICLES = [
    (1, "Rescue 1122 Ambulance A", "ambulance", 6),
    (2, "Rescue 1122 Ambulance B", "ambulance", 6),
    (3, "Rescue van", "van", 12),
    (4, "School bus", "bus", 30),
]

PEOPLE = [
    # name, group, place_id, minutes_left, risk, count
    ("Ahmed family", "general", 11, 60, 0.4, 5),
    ("Grandma Nani", "elderly", 7, 35, 0.6, 2),
    ("Bilal (leg injury)", "injured", 3, 20, 0.9, 1),
    ("Govt school kids", "children", 12, 45, 0.5, 14),
    ("Sana and baby", "children", 6, 40, 0.3, 2),
    ("Factory workers", "general", 5, 30, 0.8, 9),
    ("Mr. Khan (heart patient)", "injured", 4, 25, 0.5, 1),
    ("Old age home", "elderly", 7, 50, 0.4, 7),
    ("COMSATS hostel", "general", 1, 70, 0.3, 12),
    ("Shopkeepers", "general", 11, 80, 0.3, 6),
    ("Burn victims", "injured", 5, 15, 0.9, 3),
    ("Retired couple", "elderly", 6, 55, 0.2, 2),
    ("Madrasa students", "children", 11, 50, 0.4, 10),
]


def connect():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db(reset=False):
    if reset and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = connect()
    cur = con.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS places(
            id INTEGER PRIMARY KEY, name TEXT, kind TEXT, lat REAL, lon REAL,
            unsafe_in TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS roads(
            id INTEGER PRIMARY KEY AUTOINCREMENT, a INTEGER, b INTEGER,
            distance_km REAL, traffic REAL, flood REAL, fire REAL, earthquake REAL);
        CREATE TABLE IF NOT EXISTS vehicles(
            id INTEGER PRIMARY KEY, name TEXT, kind TEXT, capacity INTEGER);
        CREATE TABLE IF NOT EXISTS people(
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, grp TEXT,
            place_id INTEGER, minutes_left INTEGER, risk REAL, count INTEGER);
    """)
    if cur.execute("SELECT COUNT(*) FROM places").fetchone()[0] == 0:
        cur.executemany("INSERT INTO places VALUES (?,?,?,?,?,?)",
                        [p if len(p) == 6 else p + ("",) for p in PLACES])
        coords = {p[0]: (p[3], p[4]) for p in PLACES}
        for a, b, tr, fl, fi, eq in ROADS:
            d = haversine_km(*coords[a], *coords[b]) * ROAD_FACTOR
            cur.execute("INSERT INTO roads(a,b,distance_km,traffic,flood,fire,earthquake)"
                        " VALUES (?,?,?,?,?,?,?)", (a, b, round(d, 2), tr, fl, fi, eq))
        cur.executemany("INSERT INTO vehicles VALUES (?,?,?,?)", VEHICLES)
        cur.executemany("INSERT INTO people(name,grp,place_id,minutes_left,risk,count)"
                        " VALUES (?,?,?,?,?,?)", PEOPLE)
    con.commit()
    con.close()


def load_graph():
    con = connect()
    g = CityGraph()
    for pid, name, kind, lat, lon, unsafe in con.execute("SELECT * FROM places"):
        g.add_place(Place(pid, name, kind, lat, lon, unsafe or ""))
    for rid, a, b, d, tr, fl, fi, eq in con.execute("SELECT * FROM roads"):
        g.add_road(Road(rid, a, b, d, tr, {"flood": fl, "fire": fi, "earthquake": eq}))
    con.close()
    return g


def load_vehicles():
    con = connect()
    rows = con.execute("SELECT id, name, kind, capacity FROM vehicles").fetchall()
    con.close()
    return [{"id": r[0], "name": r[1], "kind": r[2], "capacity": r[3]} for r in rows]


def load_people():
    con = connect()
    rows = con.execute("SELECT id,name,grp,place_id,minutes_left,risk,count FROM people").fetchall()
    con.close()
    return [{"id": r[0], "name": r[1], "group": r[2], "place_id": r[3],
             "minutes_left": r[4], "risk": r[5], "count": r[6]} for r in rows]


def add_person(name, group, place_id, minutes_left, risk, count):
    con = connect()
    con.execute("INSERT INTO people(name,grp,place_id,minutes_left,risk,count)"
                " VALUES (?,?,?,?,?,?)", (name, group, place_id, minutes_left, risk, count))
    con.commit()
    con.close()


def delete_person(pid):
    con = connect()
    con.execute("DELETE FROM people WHERE id=?", (pid,))
    con.commit()
    con.close()
