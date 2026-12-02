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


def recut(conn, key, body, actor):
    plan = find(conn, key, lock=True)
    if plan["state"] in ("holding", "done"):
        raise DomainError(409, "Reprint no longer accepts new press conditions")
    if plan["operator_id"] != actor:
        raise DomainError(409, "Only the setup owner can recut a reprint")
    pressure = plan["pressure"] if body.pressure is None else body.pressure
    tilt = plan["tilt"] if body.tilt is None else body.tilt
    job = conn.execute(
        "SELECT id,kind,status FROM jobs WHERE kind='face-transfer' AND status='queued' "
        "AND payload->>'reprint_id'=%s ORDER BY id LIMIT 1",
        (str(key),),
    ).fetchone()
    if job is None:
        job = enqueue(conn, "face-transfer", {"reprint_id": key})
    conn.execute(
        "UPDATE reprints SET pressure=%s,tilt=%s,suggested_x=NULL,suggested_y=NULL,"
        "state='queued',job_id=%s WHERE id=%s",
        (pressure, tilt, job["id"], key),
    )
    return {"reprint_id": key, "job": job}
