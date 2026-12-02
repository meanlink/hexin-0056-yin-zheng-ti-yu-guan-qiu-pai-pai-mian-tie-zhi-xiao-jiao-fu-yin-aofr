CREATE TABLE face_templates (
    code text PRIMARY KEY,
    label text NOT NULL,
    span_mm integer NOT NULL CHECK(span_mm BETWEEN 140 AND 330),
    curvature double precision NOT NULL CHECK(curvature BETWEEN 0.1 AND 5),
    margin_mm double precision NOT NULL CHECK(margin_mm BETWEEN 0.5 AND 5)
);
CREATE TABLE transfer_rolls (
    code text PRIMARY KEY,
    lot text NOT NULL,
    compatible_span integer NOT NULL CHECK(compatible_span BETWEEN 140 AND 330),
    usable_count integer NOT NULL CHECK(usable_count BETWEEN 0 AND 1000),
    issued_count integer NOT NULL DEFAULT 0 CHECK(issued_count>=0),
    spoiled_count integer NOT NULL DEFAULT 0 CHECK(spoiled_count BETWEEN 0 AND issued_count)
);
CREATE TABLE alignment_history (
    sample text PRIMARY KEY,
    span_mm integer NOT NULL,
    curvature double precision NOT NULL,
    pressure double precision NOT NULL,
    tilt double precision NOT NULL,
    drift_x double precision NOT NULL,
    drift_y double precision NOT NULL
);
