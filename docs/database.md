# PostgreSQL foundation

## Why Mentorise is moving beyond JSON files

The current prototype stores material metadata in `data/materials.json`, PDFs
in a local folder, and tutor messages in one JSON file per material. This is
useful for a single-user prototype, but it cannot safely separate one user's
data from another's or support reliable queries as the application grows.

PostgreSQL stores structured data in related tables. It will let Mentorise
enforce user ownership in the database and query materials or conversations
with SQL later. The existing files are intentionally left in place during this
foundation phase.

## Initial tables

### `users`

Represents one future Mentorise account.

- `id` is the primary key: PostgreSQL generates a unique numeric identifier.
- `display_name` and `email` are required. `email` is unique, so two accounts
  cannot use the same email address.
- `password_hash` is reserved for the authentication phase. It must contain a
  password hash, never a plain-text password.
- `created_at` and `updated_at` record when the row was created and last
  changed. Future update code will set `updated_at` when it changes a row.

### `materials`

Represents one uploaded study document and its extracted text. Its fields are
based on the current JSON record: title, original filename, local stored path,
page count, character count, extracted text, and upload time.

- `id` is the material primary key.
- `user_id` is a foreign key to `users.id`; it identifies the owner.
- Deleting a user will delete that user's materials with `ON DELETE CASCADE`.
- Page and character counts cannot be negative.

`original_filename` is not unique because different users may legitimately
upload files with the same name. A filename is not a reliable identity.

### `tutor_conversations`

Represents the persistent tutor chat for a material. The current prototype
saves a list of `{ "role", "content" }` messages in one JSON file per
material. The planned `messages` column uses PostgreSQL's `JSONB` type to keep
that same message-list shape initially.

- `id` is the conversation primary key.
- `material_id` identifies the material discussed.
- `user_id` records who owns the conversation.
- The composite foreign key `(material_id, user_id)` points to the matching
  material and owner. This prevents a conversation from being attached to
  somebody else's material.
- `UNIQUE (user_id, material_id)` preserves the current one-conversation-per-
  material behavior. Separate chat sessions can be introduced later only if
  the product needs them.

## Relationships

```text
users (1) ──< materials (many)
                    │
                    └──< tutor_conversations (one per user/material)
```

A user can own many materials. A material can have one saved tutor
conversation in this initial design. Database foreign keys and cascade rules
maintain these relationships when data is deleted.

## What is intentionally not connected yet

`database/migrations/001_initial_schema.sql` defines the future database; it
does not run automatically and no Streamlit code reads from it yet. The app
still uses `materials.json`, local PDFs, and JSON conversation files exactly
as before. Authentication, data migration, database drivers, and Streamlit
database queries are later phases.

## Local connection setup

PostgreSQL connectivity is prepared separately from the Streamlit interface.
The connection code reads `DATABASE_URL` from the project's `.env` file, so
credentials are never written in Python source code.

Add your own local connection string to `.env` using the format in
`.env.example`:

```text
DATABASE_URL=postgresql://username:password@localhost:5432/mentorise
```

The database name should be `mentorise`. Replace `username` and `password`
with the PostgreSQL role you created; do not commit the real `.env` file.

After configuring it, run these commands from the project root:

```powershell
.\.venv\Scripts\python.exe -m database.test_connection
.\.venv\Scripts\python.exe -m database.apply_schema
```

`database.test_connection` only runs a read-only `SELECT` query and closes its
connection. `database.apply_schema` runs the initial migration once. Running
the migration again will fail because PostgreSQL correctly prevents recreating
existing tables.
