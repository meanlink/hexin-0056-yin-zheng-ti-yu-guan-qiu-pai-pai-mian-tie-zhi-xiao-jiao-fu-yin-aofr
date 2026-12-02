CREATE TABLE transfer_strips (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    reprint_id bigint NOT NULL REFERENCES reprints(id),
    roll_code text NOT NULL REFERENCES transfer_rolls(code),
    residual_x double precision,
    residual_y double precision,
    status text NOT NULL DEFAULT 'issued' CHECK(status IN ('issued','applied','waste')),
    judged_by bigint REFERENCES users(id)
);
CREATE UNIQUE INDEX one_strip_pending ON transfer_strips(reprint_id) WHERE status='issued';
