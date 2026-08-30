-- Mentorise.ai initial PostgreSQL schema.
--
-- This migration creates the database foundation only. The current Streamlit
-- application continues to use its existing JSON files and local PDF storage.

BEGIN;

CREATE TABLE users (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    display_name VARCHAR(100) NOT NULL,
    email VARCHAR(320) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE materials (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    stored_file_path TEXT,
    extracted_text TEXT NOT NULL,
    page_count INTEGER NOT NULL CHECK (page_count >= 0),
    character_count INTEGER NOT NULL CHECK (character_count >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (id, user_id)
);

CREATE TABLE material_chunks (

    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    material_id BIGINT NOT NULL,

    chunk_index INTEGER NOT NULL,

    content TEXT NOT NULL,

    embedding VECTOR(768),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT material_chunks_material_fk
        FOREIGN KEY (material_id)
        REFERENCES materials(id)
        ON DELETE CASCADE,

    CONSTRAINT material_chunks_unique_index
        UNIQUE (material_id, chunk_index)

);

CREATE TABLE tutor_conversations (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id BIGINT NOT NULL,
    material_id BIGINT NOT NULL,
    messages JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT tutor_conversations_material_owner_fk
        FOREIGN KEY (material_id, user_id)
        REFERENCES materials(id, user_id)
        ON DELETE CASCADE,
    CONSTRAINT tutor_conversations_one_per_material
        UNIQUE (user_id, material_id)
);

-- PostgreSQL does not automatically create indexes for foreign-key columns.
-- These indexes support the expected "show this user's data" queries.
CREATE INDEX materials_user_id_created_at_idx
    ON materials (user_id, created_at DESC);

CREATE INDEX tutor_conversations_user_id_updated_at_idx
    ON tutor_conversations (user_id, updated_at DESC);

COMMIT;
