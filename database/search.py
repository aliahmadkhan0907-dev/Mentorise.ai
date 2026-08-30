from database.connection import get_connection


def search_similar_chunks(
    user_id: int,
    material_id: int,
    query_embedding,
    limit: int = 5,
):
    connection = get_connection()

    try:

        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    mc.id,
                    mc.chunk_index,
                    mc.content,
                    mc.embedding <=> %s::vector AS distance
                FROM material_chunks AS mc
                INNER JOIN materials AS m
                    ON mc.material_id = m.id
                WHERE mc.material_id = %s
                  AND m.user_id = %s
                ORDER BY mc.embedding <=> %s::vector
                LIMIT %s;
                """,
                (
                    str(query_embedding),
                    material_id,
                    user_id,
                    str(query_embedding),
                    limit,
                ),
            )

            rows = cursor.fetchall()

        return rows

    finally:

        connection.close()
 