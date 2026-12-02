from core.errors import DomainError
from domain import history, models, registration, reprints


def predict(conn,key):
    row=reprints.find(conn,key,lock=True)
    if row["state"]!="queued":
        raise DomainError(409,"Print no longer awaits a registration model")
    face=models.pattern(conn,row["template_code"])
    training=history.train_rows(conn)
    if len(training)<24:
        raise DomainError(409,"At least 24 stable transfer alignment samples are needed")
    x,y,mae=registration.solve(training,{**face,**row})
    state="outside_margin" if max(abs(x),abs(y))>face["margin_mm"] else "aligned"
    conn.execute(
        "UPDATE reprints SET state=%s,suggested_x=%s,suggested_y=%s WHERE id=%s",
        (state,x,y,key),
    )
    return {"reprint_id":key,"state":state,"x_compensation":x,"y_compensation":y,
            "holdout_mae":mae,"training_rows":len(training),"margin_mm":face["margin_mm"]}
