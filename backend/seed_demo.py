import math
import os
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone

from main import haversine_m, init_db

DB_PATH = os.getenv("DB_PATH", "/app/data/routes.db")


def seed_demo_routes(reset_first: bool = False):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")

    if reset_first:
        with conn:
            conn.executescript("DELETE FROM route_points; DELETE FROM routes; DELETE FROM sqlite_sequence;")

    now = datetime.now(timezone.utc)

    # Ruta demo 1: Circuito Parque / Bosque Metropolitano (Ensanche de Vallecas)
    base_lat_1, base_lon_1 = 40.3652, -3.6015
    waypoints_1 = [
        (0.0000, 0.0000, "Inicio caminata"),
        (0.0022, 0.0031, None),
        (0.0048, 0.0065, "Mirador"),
        (0.0075, 0.0042, None),
        (0.0089, 0.0008, "Fuente"),
        (0.0064, -0.0028, None),
        (0.0031, -0.0021, None),
        (0.0002, -0.0002, "Llegada"),
    ]

    # Ruta demo 2: Paseo lineal
    base_lat_2, base_lon_2 = 40.3710, -3.6120
    waypoints_2 = [
        (0.0000, 0.0000, "Salida"),
        (0.0018, 0.0025, None),
        (0.0035, 0.0052, None),
        (0.0052, 0.0078, "Punto de giro"),
        (0.0034, 0.0050, None),
        (0.0016, 0.0023, None),
        (0.0000, 0.0001, "Fin"),
    ]

    demos = [
        ("Circuito Parque Vallecas (Demo)", 5, 2520, base_lat_1, base_lon_1, waypoints_1),
        ("Paseo Rápido Tarde (Demo)", 2, 1680, base_lat_2, base_lon_2, waypoints_2),
    ]

    with conn:
        for name, days_ago, duration_sec, b_lat, b_lon, wps in demos:
            started = (now - timedelta(days=days_ago)).isoformat()
            ended = (now - timedelta(days=days_ago, seconds=-duration_sec)).isoformat()

            # Interpolar puntos cada ~35m
            dense_pts = []
            for idx in range(len(wps) - 1):
                lat1, lon1, lbl1 = b_lat + wps[idx][0], b_lon + wps[idx][1], wps[idx][2]
                lat2, lon2, _ = b_lat + wps[idx + 1][0], b_lon + wps[idx + 1][1], wps[idx + 1][2]
                seg_dist = haversine_m(lat1, lon1, lat2, lon2)
                steps = max(2, int(seg_dist // 35))
                for s in range(steps):
                    t = s / steps
                    dense_pts.append((lat1 + (lat2 - lat1) * t, lon1 + (lon2 - lon1) * t, lbl1 if s == 0 else None))
            dense_pts.append((b_lat + wps[-1][0], b_lon + wps[-1][1], wps[-1][2]))

            total_dist = 0.0
            for i in range(1, len(dense_pts)):
                total_dist += haversine_m(dense_pts[i - 1][0], dense_pts[i - 1][1], dense_pts[i][0], dense_pts[i][1])

            avg_kmh = round((total_dist / 1000.0) / (duration_sec / 3600.0), 2)
            cur = conn.execute(
                """INSERT INTO routes (name, notes, started_at, ended_at, duration_sec, distance_m, avg_speed_kmh, status, parent_route_id, created_at)
                   VALUES (?, 'Ruta de ejemplo precargada', ?, ?, ?, ?, ?, 'completed', NULL, ?)""",
                (name, started, ended, duration_sec, round(total_dist, 1), avg_kmh, started),
            )
            rid = cur.lastrowid

            for seq, (lat, lon, lbl) in enumerate(dense_pts, start=1):
                rec_ts = (now - timedelta(days=days_ago, seconds=-(seq * 12))).isoformat()
                conn.execute(
                    """INSERT INTO route_points (client_uuid, route_id, seq, lat, lon, altitude_m, accuracy_m, speed_ms, label, recorded_at)
                       VALUES (?, ?, ?, ?, ?, 645.0, 6.0, 1.45, ?, ?)""",
                    (str(uuid.uuid4()), rid, seq, lat, lon, lbl, rec_ts),
                )

    conn.close()
    print("✅ Rutas de demostración generadas (2 recorridos).")


if __name__ == "__main__":
    import sys
    seed_demo_routes(reset_first="--clean" in sys.argv)
