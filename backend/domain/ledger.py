from domain.reprints import find


def print_record(conn,key):
    trial=find(conn,key)
    strips=conn.execute("SELECT * FROM transfer_strips WHERE reprint_id=%s ORDER BY id",(key,)).fetchall()
    return {"reprint":trial,"strips":strips}
