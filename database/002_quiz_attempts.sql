 -- Create quiz attempt history table.

CREATE TABLE quiz_attempts (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    user_id BIGINT NOT NULL,
    material_id BIGINT NOT NULL,

    score INTEGER NOT NULL CHECK (score >= 0),
    total_questions INTEGER NOT NULL CHECK (total_questions > 0),

    percentage NUMERIC(5,2) NOT NULL
        CHECK (percentage >= 0 AND percentage <= 100),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT quiz_attempts_material_owner_fk
        FOREIGN KEY (material_id, user_id)
        REFERENCES materials(id, user_id)
        ON DELETE CASCADE
);

CREATE INDEX quiz_attempts_user_id_created_at_idx
    ON quiz_attempts (user_id, created_at DESC);
 