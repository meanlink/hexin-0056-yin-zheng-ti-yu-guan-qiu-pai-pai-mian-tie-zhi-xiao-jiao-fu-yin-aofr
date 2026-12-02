CREATE TABLE reprints (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    template_code text NOT NULL REFERENCES face_templates(code),
    pressure double precision NOT NULL CHECK(pressure BETWEEN 1 AND 9),
    tilt double precision NOT NULL CHECK(tilt BETWEEN -8 AND 8),
    operator_id bigint NOT NULL REFERENCES users(id),
    job_id bigint REFERENCES jobs(id),
    suggested_x double precision,
    suggested_y double precision,
    state text NOT NULL DEFAULT 'queued' CHECK(state IN ('queued','outside_margin','aligned','holding','done'))
);
