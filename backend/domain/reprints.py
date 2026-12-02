from core.errors import DomainError
from core.jobs import enqueue
from domain.models import pattern


def find(conn, key, *, lock=False):
    query = "SELECT * FROM reprints WHERE id=%s" + (" FOR UPDATE" if lock else "")
    row = conn.execute(query, (key,)).fetchone()
    if row is None:
        raise DomainError(404, "Racket face reprint was not found")
    return row


def new(conn, body, actor):
    pattern(conn, body.template_code)
    record = conn.execute(
        "INSERT INTO reprints(template_code,pressure,tilt,operator_id) VALUES (%s,%s,%s,%s) RETURNING id",
        (body.template_code,body.pressure,body.tilt,actor),
    ).fetchone()
    job=enqueue(conn,"face-transfer",{"reprint_id":record["id"]})
    conn.execute("UPDATE reprints SET job_id=%s WHERE id=%s",(job["id"],record["id"]))
    return {"reprint_id":record["id"],"job":job}
