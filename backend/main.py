import math
import os
import sqlite3
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from xml.sax.saxutils import escape

DB_PATH = os.getenv("DB_PATH", "/app/data/routes.db")

app = FastAPI(title="Walk Tracker PWA API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return r * 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    with conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS routes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                notes TEXT DEFAULT '',
                started_at TEXT NOT NULL,
                ended_at TEXT,
                duration_sec INTEGER NOT NULL DEFAULT 0,
                distance_m REAL NOT NULL DEFAULT 0.0,
                avg_speed_kmh REAL NOT NULL DEFAULT 0.0,
                status TEXT NOT NULL DEFAULT 'recording',
                parent_route_id INTEGER,
                created_at TEXT NOT NULL,
                FOREIGN KEY (parent_route_id) REFERENCES routes(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS route_points (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_uuid TEXT UNIQUE,
                route_id INTEGER NOT NULL,
                seq INTEGER NOT NULL,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                altitude_m REAL,
                accuracy_m REAL,
                speed_ms REAL,
                label TEXT,
                recorded_at TEXT NOT NULL,
                segment_id INTEGER,
                FOREIGN KEY (route_id) REFERENCES routes(id) ON DELETE CASCADE
            );

            CREATE INDEX IF NOT EXISTS idx_route_points_route_seq ON route_points(route_id, seq);
            """
        )
        # Run the check and ALTER under the same write lock.
        conn.execute("BEGIN IMMEDIATE")
        columns = conn.execute("PRAGMA table_info(route_points)").fetchall()
        if not any(column["name"] == "segment_id" for column in columns):
            conn.execute("ALTER TABLE route_points ADD COLUMN segment_id INTEGER")
    conn.close()


@app.on_event("startup")
def startup_event():
    init_db()


class RouteCreate(BaseModel):
    name: Optional[str] = None
    notes: Optional[str] = ""
    parent_route_id: Optional[int] = None


class RouteUpdate(BaseModel):
    name: Optional[str] = None
    notes: Optional[str] = None
    duration_sec: Optional[int] = None
    distance_m: Optional[float] = None
    status: Optional[str] = None


class PointItem(BaseModel):
    client_uuid: str
    seq: int
    lat: float
    lon: float
    altitude_m: Optional[float] = None
    accuracy_m: Optional[float] = None
    speed_ms: Optional[float] = None
    label: Optional[str] = None
    recorded_at: Optional[str] = None
    segment_id: Optional[int] = None


class PointsBatch(BaseModel):
    points: List[PointItem]
    duration_sec: Optional[int] = None
    distance_m: Optional[float] = None


def route_points(conn, route_id):
    return conn.execute(
        """SELECT * FROM route_points WHERE route_id = ?
           ORDER BY seq ASC, COALESCE(julianday(recorded_at), 0) ASC, id ASC""",
        (route_id,),
    ).fetchall()


def point_distance(previous, current):
    return haversine_m(previous["lat"], previous["lon"], current["lat"], current["lon"])


def has_track_break(previous, current):
    return (
        previous["segment_id"] != current["segment_id"]
        or current["seq"] > previous["seq"] + 1
    )


def has_legacy_gap(previous, current):
    if previous["segment_id"] is not None or current["segment_id"] is not None:
        return False
    try:
        start = datetime.fromisoformat(previous["recorded_at"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(current["recorded_at"].replace("Z", "+00:00"))
        return (end - start).total_seconds() >= 60 and point_distance(previous, current) >= 30
    except (ValueError, TypeError):
        return False


def points_for_display(points):
    previous = None
    for point in points:
        data = dict(point)
        data["break_before"] = previous is not None and (
            has_track_break(previous, point) or has_legacy_gap(previous, point)
        )
        yield data
        previous = point


def recalculate_route_metrics(conn: sqlite3.Connection, route_id: int, duration_override: Optional[int] = None):
    pts = route_points(conn, route_id)
    total_dist = 0.0
    for previous, point in zip(pts, pts[1:]):
        if has_track_break(previous, point):
            continue
        distance = point_distance(previous, point)
        if distance >= 2.0:
            total_dist += distance

    rnd = conn.execute("SELECT duration_sec FROM routes WHERE id = ?", (route_id,)).fetchone()
    dur = max(0, duration_override if duration_override is not None else rnd["duration_sec"])
    total_dist = round(total_dist, 1)
    avg_kmh = round((total_dist / 1000.0) / (dur / 3600.0), 2) if dur > 0 else 0.0

    conn.execute(
        "UPDATE routes SET distance_m = ?, duration_sec = ?, avg_speed_kmh = ? WHERE id = ?",
        (total_dist, dur, avg_kmh, route_id),
    )


PWA_VERSION = "v11"
IOS_RELEASE = "v11"


@app.get("/api/health")
def health():
    return {"status": "ok", "version": PWA_VERSION, "ios_release": IOS_RELEASE}


@app.get("/api/routes")
def list_routes():
    conn = get_db()
    rows = conn.execute(
        """
        SELECT r.*,
               (SELECT COUNT(*) FROM route_points p WHERE p.route_id = r.id) AS points_count,
               (SELECT name FROM routes pr WHERE pr.id = r.parent_route_id) AS parent_route_name
        FROM routes r
        ORDER BY r.id DESC
        """
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@app.post("/api/routes")
def create_route(payload: RouteCreate):
    conn = get_db()
    now = utc_now_iso()
    default_name = payload.name.strip() if payload.name and payload.name.strip() else f"Caminata {datetime.now().strftime('%d/%m/%Y %H:%M')}"

    if payload.parent_route_id is not None and (not payload.name or not payload.name.strip()):
        parent = conn.execute("SELECT name FROM routes WHERE id = ?", (payload.parent_route_id,)).fetchone()
        if parent:
            default_name = f"Repetición: {parent['name']}"

    with conn:
        cur = conn.execute(
            """INSERT INTO routes (name, notes, started_at, duration_sec, distance_m, avg_speed_kmh, status, parent_route_id, created_at)
               VALUES (?, ?, ?, 0, 0.0, 0.0, 'recording', ?, ?)""",
            (default_name, payload.notes or "", now, payload.parent_route_id, now),
        )
        rid = cur.lastrowid
    row = conn.execute("SELECT * FROM routes WHERE id = ?", (rid,)).fetchone()
    conn.close()
    return dict(row)


@app.get("/api/routes/{route_id}")
def get_route_detail(route_id: int):
    conn = get_db()
    rnd = conn.execute(
        """
        SELECT r.*,
               (SELECT name FROM routes pr WHERE pr.id = r.parent_route_id) AS parent_route_name
        FROM routes r
        WHERE r.id = ?
        """,
        (route_id,),
    ).fetchone()
    if not rnd:
        conn.close()
        raise HTTPException(status_code=404, detail="Ruta no encontrada")

    pts = list(points_for_display(route_points(conn, route_id)))
    parent_points = []
    if rnd["parent_route_id"]:
        parent_points = list(points_for_display(route_points(conn, rnd["parent_route_id"])))

    conn.close()
    return {"route": dict(rnd), "points": pts, "parent_points": parent_points}


@app.patch("/api/routes/{route_id}")
def update_route(route_id: int, payload: RouteUpdate):
    conn = get_db()
    rnd = conn.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    if not rnd:
        conn.close()
        raise HTTPException(status_code=404, detail="Ruta no encontrada")

    new_name = payload.name.strip() if payload.name is not None and payload.name.strip() else rnd["name"]
    new_notes = payload.notes if payload.notes is not None else rnd["notes"]
    new_dur = payload.duration_sec if payload.duration_sec is not None else rnd["duration_sec"]
    new_dist = payload.distance_m if payload.distance_m is not None else rnd["distance_m"]
    new_status = payload.status if payload.status is not None else rnd["status"]
    ended_at = utc_now_iso() if new_status == "completed" and not rnd["ended_at"] else rnd["ended_at"]
    avg_kmh = round((new_dist / 1000.0) / (new_dur / 3600.0), 2) if new_dur > 0 else 0.0

    with conn:
        conn.execute(
            """UPDATE routes
               SET name = ?, notes = ?, duration_sec = ?, distance_m = ?, avg_speed_kmh = ?, status = ?, ended_at = ?
               WHERE id = ?""",
            (new_name, new_notes, new_dur, round(new_dist, 1), avg_kmh, new_status, ended_at, route_id),
        )
    row = conn.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    conn.close()
    return dict(row)


@app.post("/api/routes/{route_id}/points")
def add_points_batch(route_id: int, payload: PointsBatch):
    conn = get_db()
    conn.execute("BEGIN IMMEDIATE")
    rnd = conn.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    if not rnd:
        conn.close()
        raise HTTPException(status_code=404, detail="Ruta no encontrada")

    now = utc_now_iso()
    with conn:
        for pt in payload.points:
            conn.execute(
                """
                INSERT OR IGNORE INTO route_points
                (client_uuid, route_id, seq, lat, lon, altitude_m, accuracy_m, speed_ms, label, recorded_at, segment_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pt.client_uuid,
                    route_id,
                    pt.seq,
                    pt.lat,
                    pt.lon,
                    pt.altitude_m,
                    pt.accuracy_m,
                    pt.speed_ms,
                    pt.label,
                    pt.recorded_at or now,
                    pt.segment_id,
                ),
            )
        current = conn.execute(
            "SELECT status, duration_sec FROM routes WHERE id = ?", (route_id,)
        ).fetchone()
        duration = current["duration_sec"]
        if current["status"] != "completed" and payload.duration_sec is not None:
            duration = max(duration, payload.duration_sec)
        recalculate_route_metrics(conn, route_id, duration)

    row = conn.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    conn.close()
    return dict(row)


@app.post("/api/routes/{route_id}/finish")
def finish_route(route_id: int, payload: Optional[RouteUpdate] = None):
    conn = get_db()
    conn.execute("BEGIN IMMEDIATE")
    rnd = conn.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    if not rnd:
        conn.close()
        raise HTTPException(status_code=404, detail="Ruta no encontrada")

    dur = payload.duration_sec if (payload and payload.duration_sec is not None) else rnd["duration_sec"]
    new_name = payload.name.strip() if (payload and payload.name and payload.name.strip()) else rnd["name"]
    now = rnd["ended_at"] or utc_now_iso()

    with conn:
        recalculate_route_metrics(conn, route_id, dur)
        conn.execute(
            "UPDATE routes SET name = ?, status = 'completed', ended_at = COALESCE(ended_at, ?) WHERE id = ?",
            (new_name, now, route_id),
        )

    row = conn.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    conn.close()
    return dict(row)


@app.delete("/api/routes/{route_id}")
def delete_route(route_id: int):
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM routes WHERE id = ?", (route_id,))
    conn.close()
    return {"deleted": True, "route_id": route_id}


@app.get("/api/routes/{route_id}/gpx")
def export_route_gpx(route_id: int):
    conn = get_db()
    rnd = conn.execute("SELECT * FROM routes WHERE id = ?", (route_id,)).fetchone()
    if not rnd:
        conn.close()
        raise HTTPException(status_code=404, detail="Ruta no encontrada")
    pts = list(points_for_display(route_points(conn, route_id)))
    conn.close()

    safe_name = escape(rnd["name"] or f"ruta-{route_id}")
    wpts_xml = []
    trkpts_xml = []
    segments_xml = []

    for p in pts:
        if p["break_before"] and trkpts_xml:
            segments_xml.append("    <trkseg>\n" + "\n".join(trkpts_xml) + "\n    </trkseg>")
            trkpts_xml = []
        ele = f"<ele>{p['altitude_m']:.1f}</ele>" if p["altitude_m"] is not None else ""
        trkpts_xml.append(
            f'      <trkpt lat="{p["lat"]:.7f}" lon="{p["lon"]:.7f}">{ele}<time>{escape(p["recorded_at"])}</time></trkpt>'
        )
        if p["label"]:
            lbl = escape(p["label"])
            wpts_xml.append(
                f'  <wpt lat="{p["lat"]:.7f}" lon="{p["lon"]:.7f}"><name>{lbl}</name></wpt>'
            )

    if trkpts_xml:
        segments_xml.append("    <trkseg>\n" + "\n".join(trkpts_xml) + "\n    </trkseg>")

    gpx_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="WalkTrackerPWA" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata>
    <name>{safe_name}</name>
    <time>{rnd['started_at']}</time>
  </metadata>
{chr(10).join(wpts_xml)}
  <trk>
    <name>{safe_name}</name>
{chr(10).join(segments_xml)}
  </trk>
</gpx>
"""
    filename = f"ruta_{route_id}.gpx"
    return Response(
        content=gpx_content,
        media_type="application/gpx+xml",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/api/stats/summary")
def stats_summary():
    conn = get_db()
    routes = [dict(r) for r in conn.execute("SELECT * FROM routes ORDER BY id DESC").fetchall()]
    conn.close()

    total_routes = len(routes)
    completed_routes = [r for r in routes if r["status"] == "completed"]
    total_distance_m = sum(r["distance_m"] for r in routes)
    total_duration_sec = sum(r["duration_sec"] for r in routes)
    avg_speed_kmh = round((total_distance_m / 1000.0) / (total_duration_sec / 3600.0), 2) if total_duration_sec > 0 else 0.0

    longest_route = max(routes, key=lambda x: x["distance_m"]) if routes else None
    longest_time_route = max(routes, key=lambda x: x["duration_sec"]) if routes else None

    return {
        "total_routes": total_routes,
        "completed_routes": len(completed_routes),
        "total_distance_m": round(total_distance_m, 1),
        "total_duration_sec": int(total_duration_sec),
        "avg_speed_kmh": avg_speed_kmh,
        "longest_distance_m": round(longest_route["distance_m"], 1) if longest_route else 0,
        "longest_route_name": longest_route["name"] if longest_route else None,
        "longest_duration_sec": int(longest_time_route["duration_sec"]) if longest_time_route else 0,
        "recent_routes": routes[:10],
    }


app.mount("/", StaticFiles(directory="/app/frontend", html=True), name="frontend")
