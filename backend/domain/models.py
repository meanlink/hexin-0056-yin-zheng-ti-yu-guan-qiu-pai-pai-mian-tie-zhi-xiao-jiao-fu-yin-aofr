from core.errors import DomainError


def pattern(conn, code):
    row = conn.execute("SELECT * FROM face_templates WHERE code=%s", (code,)).fetchone()
    if row is None:
        raise DomainError(404, "Racket face template not found")
    return row


def roll(conn, code, *, lock=False):
    query = "SELECT * FROM transfer_rolls WHERE code=%s" + (" FOR UPDATE" if lock else "")
    row = conn.execute(query, (code,)).fetchone()
    if row is None:
        raise DomainError(404, "Paper roll not found")
    return row
