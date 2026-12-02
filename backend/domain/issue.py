from core.errors import DomainError
from domain import models,reprints


def strip(conn,key):
    row=conn.execute("SELECT * FROM transfer_strips WHERE id=%s",(key,)).fetchone()
    if row is None:
        raise DomainError(404,"Issued backing strip was not found")
    return row


def cut(conn,key,roll_code,actor):
    plan=reprints.find(conn,key,lock=True)
    if plan["state"]!="aligned" or plan["operator_id"]!=actor:
        raise DomainError(409,"Only the setup owner can cut an aligned reprint")
    stock=models.roll(conn,roll_code,lock=True)
    face=models.pattern(conn,plan["template_code"])
    if stock["compatible_span"]<face["span_mm"] or stock["usable_count"]==0:
        raise DomainError(409,"Roll has insufficient width or usable label stock")
    conn.execute("UPDATE transfer_rolls SET usable_count=usable_count-1,issued_count=issued_count+1 WHERE code=%s",
                 (roll_code,))
    conn.execute("UPDATE reprints SET state='holding' WHERE id=%s",(key,))
    return conn.execute(
        "INSERT INTO transfer_strips(reprint_id,roll_code) VALUES (%s,%s) RETURNING *",(key,roll_code),
    ).fetchone()
