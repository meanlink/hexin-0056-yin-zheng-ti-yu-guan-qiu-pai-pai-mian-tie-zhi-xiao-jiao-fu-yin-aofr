def train_rows(conn):
    return conn.execute("SELECT * FROM alignment_history ORDER BY sample LIMIT 320").fetchall()


def record(conn, body):
    return conn.execute(
        "INSERT INTO alignment_history(sample,span_mm,curvature,pressure,tilt,drift_x,drift_y) "
        "VALUES (%(sample)s,%(span_mm)s,%(curvature)s,%(pressure)s,%(tilt)s,%(drift_x)s,%(drift_y)s) RETURNING *",
        body.model_dump(),
    ).fetchone()
