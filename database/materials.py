
from datetime import datetime
from typing import Any

from database.connection import get_connection


def create_material(
    user_id: int,
    title: str,
    original_filename: str,
    stored_file_path: str,
    extracted_text: str,
    page_count: int,
    character_count: int,
    file_hash: str,
) -> int:

    query = """
        INSERT INTO materials (
            user_id,
            title,
            original_filename,
            stored_file_path,
            extracted_text,
            page_count,
            character_count,
            file_hash
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s
        )
        RETURNING id;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (
                    user_id,
                    title,
                    original_filename,
                    stored_file_path,
                    extracted_text,
                    page_count,
                    character_count,
                    file_hash,
                ),
            )

            material_id = cursor.fetchone()[0]

        connection.commit()

    return material_id


def get_user_materials(user_id: int) -> list[dict[str, Any]]:

    query = """
        SELECT
            id,
            user_id,
            title,
            original_filename,
            stored_file_path,
            extracted_text,
            page_count,
            character_count,
            file_hash,
            created_at
        FROM materials
        WHERE user_id = %s
        ORDER BY created_at DESC;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(query, (user_id,))

            rows = cursor.fetchall()

    materials = []

    for row in rows:

        materials.append(
            {
                "id": row[0],
                "user_id": row[1],
                "name": row[2],
                "original_name": row[3],
                "file_path": row[4],
                "text": row[5],
                "pages": row[6],
                "characters": row[7],
                "file_hash": row[8],
                "uploaded_at": row[9],
            }
        )

    return materials


def get_material(
    material_id: int,
    user_id: int,
) -> dict[str, Any] | None:

    query = """
        SELECT
            id,
            user_id,
            title,
            original_filename,
            stored_file_path,
            extracted_text,
            page_count,
            character_count,
            file_hash,
            created_at
        FROM materials
        WHERE id = %s
          AND user_id = %s;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (
                    material_id,
                    user_id,
                ),
            )

            row = cursor.fetchone()

    if row is None:
        return None

    return {
        "id": row[0],
        "user_id": row[1],
        "name": row[2],
        "original_name": row[3],
        "file_path": row[4],
        "text": row[5],
        "pages": row[6],
        "characters": row[7],
        "file_hash": row[8],
        "uploaded_at": row[9],
    }


def delete_material(
    material_id: int,
    user_id: int,
) -> bool:

    query = """
        DELETE FROM materials
        WHERE id = %s
          AND user_id = %s;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (
                    material_id,
                    user_id,
                ),
            )

            deleted = cursor.rowcount > 0

        connection.commit()

    return deleted
 