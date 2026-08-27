"""Safely test the configured PostgreSQL connection.

Run from the project root:
    .\\.venv\\Scripts\\python.exe -m database.test_connection
"""

from database.connection import get_connection


def main() -> None:
    """Connect, run a read-only query, and close the connection."""

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(), version(), 1"
            )
            database_name, version, check_value = cursor.fetchone()

    if check_value != 1:
        raise RuntimeError("PostgreSQL connection check did not return 1.")

    print(f"Connected to database: {database_name}")
    print(f"PostgreSQL version: {version}")
    print("Connection test passed.")


if __name__ == "__main__":
    main()
