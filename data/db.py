"""
SQLite storage for places, roads, vehicles and people.
The database file (jugnu.db) is created and filled the first time the app runs.
Coordinates are approximate positions in Wah Cantt / Taxila.
"""
import os
import sqlite3

from core.graph import CityGraph, Place, Road, haversine_km

DB_PATH = os.path.join(os.path.dirname(__file__), "jugnu.db")
ROAD_FACTOR = 1.3   # real roads are ~30% longer than a straight line

PLACES = [
    # id, name, kind, lat, lon, [disasters where this safe zone is NOT safe]
    (1, "COMSATS Wah Campus", "campus", 33.7487, 72.7780),
    (2, "POF Hospital", "hospital", 33.7790, 72.7440),
    (3, "Wah Cantt Chowk", "area", 33.7714, 72.7518),
    (4, "Lalarukh Colony", "area", 33.7860, 72.7560),
    (5, "POF Factories", "industrial", 33.7930, 72.7650),
    (6, "University of Wah", "campus", 33.7600, 72.7350),
    (7, "Wah Sports Ground", "shelter", 33.7650, 72.7450, "flood"),
    (8, "Wah Gardens", "shelter", 33.8013, 72.7010, "flood"),
    (9, "GT Road Junction", "area", 33.7550, 72.7650),
    (10, "Nullah Bridge", "landmark", 33.7520, 72.7900),
    (11, "HIT Taxila", "industrial", 33.7640, 72.8050),
    (12, "UET Taxila", "shelter", 33.7660, 72.8250),
    (13, "Taxila Bazaar", "area", 33.7420, 72.8050),
    (14, "Taxila Railway Station", "landmark", 33.7390, 72.7930),
    (15, "THQ Hospital Taxila", "hospital", 33.7385, 72.8140, "earthquake"),
    (16, "Taxila Museum", "landmark", 33.7457, 72.8290),
    (17, "Old Wah Village", "area", 33.7950, 72.7150),
]

ROADS = [
    # a, b, traffic, flood, fire, earthquake
    (1, 9, 0.5, 0.2, 0.1, 0.2),
    (1, 10, 0.3, 0.9, 0.1, 0.6),
    (9, 3, 0.6, 0.2, 0.1, 0.2),
    (9, 7, 0.3, 0.1, 0.1, 0.1),
    (3, 2, 0.5, 0.1, 0.2, 0.3),
    (3, 4, 0.3, 0.1, 0.3, 0.2),
    (3, 7, 0.2, 0.1, 0.1, 0.1),
    (4, 5, 0.2, 0.1, 0.9, 0.3),
    (4, 2, 0.3, 0.1, 0.4, 0.2),
    (2, 17, 0.2, 0.3, 0.1, 0.4),
    (17, 8, 0.1, 0.5, 0.1, 0.2),
    (6, 7, 0.2, 0.1, 0.1, 0.1),
    (6, 2, 0.3, 0.1, 0.1, 0.2),
    (6, 17, 0.2, 0.4, 0.1, 0.3),
    (5, 11, 0.3, 0.2, 0.9, 0.3),
    (10, 11, 0.3, 0.8, 0.3, 0.6),
    (10, 14, 0.4, 0.9, 0.1, 0.5),
    (9, 14, 0.5, 0.3, 0.1, 0.4),
    (14, 13, 0.7, 0.4, 0.2, 0.7),
    (11, 12, 0.2, 0.2, 0.5, 0.2),
    (13, 15, 0.8, 0.3, 0.2, 0.6),
    (13, 11, 0.4, 0.3, 0.4, 0.4),
    (15, 16, 0.3, 0.2, 0.1, 0.4),
    (16, 12, 0.2, 0.2, 0.1, 0.3),
]

VEHICLES = [
    (1, "Rescue 1122 Ambulance A", "ambulance", 6),
    (2, "Rescue 1122 Ambulance B", "ambulance", 6),
    (3, "Rescue van", "van", 12),
    (4, "School bus", "bus", 30),
]

PEOPLE = [
    # name, group, place_id, minutes_left, risk, count
    ("Ahmed family", "general", 13, 60, 0.4, 5),
    ("Grandma Nani", "elderly", 4, 35, 0.6, 2),
    ("Bilal (leg injury)", "injured", 10, 20, 0.9, 1),
    ("Govt school kids", "children", 14, 45, 0.5, 14),
    ("Sana and baby", "children", 3, 40, 0.3, 2),
    ("Factory workers", "general", 5, 30, 0.8, 9),
    ("Mr. Khan (heart patient)", "injured", 9, 25, 0.5, 1),
    ("Old age home", "elderly", 17, 50, 0.4, 7),
    ("COMSATS hostel", "general", 1, 70, 0.3, 12),
    ("Shopkeepers", "general", 13, 80, 0.3, 6),
    ("Burn victims", "injured", 11, 15, 0.9, 3),
    ("Retired couple", "elderly", 16, 55, 0.2, 2),
    ("Madrasa students", "children", 13, 50, 0.4, 10),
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
