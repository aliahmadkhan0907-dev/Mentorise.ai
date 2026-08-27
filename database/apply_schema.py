"""Apply Mentorise's initial PostgreSQL schema once.

Run from the project root:
    .\\.venv\\Scripts\\python.exe -m database.apply_schema
"""

from pathlib import Path

from database.connection import get_connection


SCHEMA_FILE = (
    Path(__file__).resolve().parent
    / "migrations"
    / "001_initial_schema.sql"
)


def main() -> None:
    """Run the initial schema file in one PostgreSQL transaction."""

    schema_sql = SCHEMA_FILE.read_text(encoding="utf-8")

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(schema_sql)

    print("Initial Mentorise schema applied successfully.")


if __name__ == "__main__":
    main()
