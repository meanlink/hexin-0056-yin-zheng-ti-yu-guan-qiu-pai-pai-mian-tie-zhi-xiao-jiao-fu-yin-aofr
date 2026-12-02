from core.errors import DomainError
from domain import issue,models,reprints


def check(conn,key,body,actor):
    entry=issue.strip(conn,key)
    plan=reprints.find(conn,entry["reprint_id"],lock=True)
    entry=issue.strip(conn,key)
    if entry["status"]!="issued" or plan["operator_id"]==actor:
        raise DomainError(409,"An issued strip must be measured by a different verifier")
    face=models.pattern(conn,plan["template_code"])
    limit=min(0.8,face["margin_mm"])
    rejected=max(abs(body.residual_x),abs(body.residual_y))>limit
    if rejected:
        conn.execute("UPDATE transfer_rolls SET spoiled_count=spoiled_count+1 WHERE code=%s",(entry["roll_code"],))
    conn.execute("UPDATE reprints SET state=%s WHERE id=%s",("aligned" if rejected else "done",plan["id"]))
    return conn.execute(
        "UPDATE transfer_strips SET status=%s,residual_x=%s,residual_y=%s,judged_by=%s WHERE id=%s RETURNING *",
        ("waste" if rejected else "applied",body.residual_x,body.residual_y,actor,key),
    ).fetchone()
