from core.errors import DomainError
from domain import models,reprints


def strip(conn,key,*,lock=False):
    query="SELECT * FROM transfer_strips WHERE id=%s"+(" FOR UPDATE" if lock else "")
    row=conn.execute(query,(key,)).fetchone()
    if row is None:
        raise DomainError(404,"Issued backing strip was not found")
    return row


def latest_waste(conn,roll_code):
    return conn.execute(
        "SELECT * FROM transfer_strips WHERE roll_code=%s AND status='waste' "
        "AND comp_x IS NOT NULL AND est_x IS NOT NULL ORDER BY id DESC LIMIT 1",
        (roll_code,),
    ).fetchone()


def cut(conn,key,roll_code,actor):
    plan=reprints.find(conn,key,lock=True)
    if plan["state"]!="aligned" or plan["operator_id"]!=actor:
        raise DomainError(409,"Only the setup owner can cut an aligned reprint")
    if plan["suggested_x"] is None or plan["suggested_y"] is None:
        raise DomainError(409,"Registration compensation is not ready for this reprint")
    stock=models.roll(conn,roll_code,lock=True)
    face=models.pattern(conn,plan["template_code"])
    if stock["compatible_span"]<face["span_mm"] or stock["usable_count"]==0:
        raise DomainError(409,"Roll has insufficient width or usable label stock")
    est_x,est_y=-plan["suggested_x"],-plan["suggested_y"]
    extra_x=extra_y=0.0
    waste=latest_waste(conn,roll_code)
    if waste is not None:
        extra_x=waste["residual_x"]-waste["comp_x"]-waste["est_x"]
        extra_y=waste["residual_y"]-waste["comp_y"]-waste["est_y"]
    comp_x=round(-(est_x+extra_x),4)
    comp_y=round(-(est_y+extra_y),4)
    if max(abs(comp_x),abs(comp_y))>face["margin_mm"]:
        raise DomainError(409,"Compensation exceeds the edge margin for this roll")
    conn.execute("UPDATE transfer_rolls SET usable_count=usable_count-1,issued_count=issued_count+1 WHERE code=%s",
                 (roll_code,))
    conn.execute("UPDATE reprints SET state='holding' WHERE id=%s",(key,))
    return conn.execute(
        "INSERT INTO transfer_strips(reprint_id,roll_code,comp_x,comp_y,est_x,est_y) "
        "VALUES (%s,%s,%s,%s,%s,%s) RETURNING *",(key,roll_code,comp_x,comp_y,est_x,est_y),
    ).fetchone()
