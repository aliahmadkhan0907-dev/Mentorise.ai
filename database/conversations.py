from typing import Any
from psycopg.types.json import Jsonb

from database.connection import get_connection


def get_conversation(
    user_id: int,
    material_id: int,
) -> list[dict[str, Any]]:

    query = """
        SELECT messages
        FROM tutor_conversations
        WHERE user_id = %s
          AND material_id = %s;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (
                    user_id,
                    material_id,
                ),
            )

            row = cursor.fetchone()

    if row is None:
        return []

    return row[0]


def save_conversation(
    user_id: int,
    material_id: int,
    messages: list[dict[str, Any]],
) -> None:

    query = """
        INSERT INTO tutor_conversations (
            user_id,
            material_id,
            messages
        )
        VALUES (
            %s,
            %s,
            %s
        )
        ON CONFLICT (user_id, material_id)
        DO UPDATE SET
            messages = EXCLUDED.messages,
            updated_at = CURRENT_TIMESTAMP;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (
                    user_id,
                    material_id,
                    Jsonb(messages),                ),
            )

        connection.commit()


def delete_conversation(
    user_id: int,
    material_id: int,
) -> bool:

    query = """
        DELETE FROM tutor_conversations
        WHERE user_id = %s
          AND material_id = %s;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (
                    user_id,
                    material_id,
                ),
            )

            deleted = cursor.rowcount > 0

        connection.commit()

    return deleted