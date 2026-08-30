from database.connection import get_connection


def create_chunk(
    material_id,
    chunk_index,
    content,
    embedding,
):
    connection = get_connection()

    try:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO material_chunks (
                    material_id,
                    chunk_index,
                    content,
                    embedding
                )
                VALUES (%s, %s, %s, %s::vector)
                RETURNING id;
                """,
                (
                    material_id,
                    chunk_index,
                    content,
                    str(embedding),
                )
            )

            chunk_id = cursor.fetchone()[0]

        connection.commit()

        return chunk_id

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()

