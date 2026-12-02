from random import Random


def seed(conn):
    conn.execute(
        "INSERT INTO face_templates(code,label,span_mm,curvature,margin_mm) "
        "VALUES ('HEAD-230','风岬馆宽矿蓝拍面',230,2,3) ON CONFLICT DO NOTHING"
    )
    for code,span,count in (("TAPE-240",240,3),("TAPE-190",190,4)):
        conn.execute(
            "INSERT INTO transfer_rolls(code,lot,compatible_span,usable_count) VALUES (%s,'DEC-04',%s,%s) ON CONFLICT DO NOTHING",
            (code,span,count),
        )
    random=Random(56)
    for total in range(54):
        span=random.randint(180,280)
        curve=random.uniform(1,4)
        force=random.uniform(2,8)
        tilt=random.uniform(-6,6)
        dx=(span-220)/95+0.18*curve+0.08*force+0.25*tilt
        dy=(span-230)/290+0.30*curve+0.125*force-0.25*tilt
        conn.execute(
            "INSERT INTO alignment_history(sample,span_mm,curvature,pressure,tilt,drift_x,drift_y) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
            (f"ART-{total:03}",span,curve,force,tilt,dx,dy),
        )
