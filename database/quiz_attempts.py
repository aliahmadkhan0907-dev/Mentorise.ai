"""Database operations for quiz attempts."""

from typing import Any

from database.connection import get_connection


def create_quiz_attempt(
    user_id: int,
    material_id: int,
    score: int,
    total_questions: int,
) -> int:
    """Save a completed quiz attempt and return its database ID."""

    if total_questions <= 0:
        raise ValueError(
            "total_questions must be greater than zero."
        )

    if score < 0 or score > total_questions:
        raise ValueError(
            "score must be between zero and total_questions."
        )

    percentage = (
        score / total_questions
    ) * 100

    query = """
        INSERT INTO quiz_attempts (
            user_id,
            material_id,
            score,
            total_questions,
            percentage
        )
        VALUES (
            %s,
            %s,
            %s,
            %s,
            %s
        )
        RETURNING id;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (
                    user_id,
                    material_id,
                    score,
                    total_questions,
                    percentage,
                ),
            )

            attempt_id = cursor.fetchone()[0]

        connection.commit()

    return attempt_id


def get_user_quiz_attempts(
    user_id: int,
) -> list[dict[str, Any]]:
    """Return quiz attempts belonging only to the specified user."""

    query = """
        SELECT
            id,
            material_id,
            score,
            total_questions,
            percentage,
            created_at
        FROM quiz_attempts
        WHERE user_id = %s
        ORDER BY created_at DESC;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (user_id,),
            )

            rows = cursor.fetchall()

    return [
        {
            "id": row[0],
            "material_id": row[1],
            "score": row[2],
            "total_questions": row[3],
            "percentage": float(row[4]),
            "created_at": row[5],
        }
        for row in rows
    ]


def get_material_quiz_attempts(
    user_id: int,
    material_id: int,
) -> list[dict[str, Any]]:
    """Return attempts for a material owned by the specified user."""

    query = """
        SELECT
            id,
            material_id,
            score,
            total_questions,
            percentage,
            created_at
        FROM quiz_attempts
        WHERE user_id = %s
          AND material_id = %s
        ORDER BY created_at DESC;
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

            rows = cursor.fetchall()

    return [
        {
            "id": row[0],
            "material_id": row[1],
            "score": row[2],
            "total_questions": row[3],
            "percentage": float(row[4]),
            "created_at": row[5],
        }
        for row in rows
    ]


def get_user_quiz_stats(
    user_id: int,
) -> dict[str, Any]:
    """Return quiz performance statistics for the specified user."""

    query = """
        SELECT
            COUNT(*) AS quizzes_taken,
            COALESCE(AVG(percentage), 0) AS average_score,
            COALESCE(MAX(percentage), 0) AS best_score
        FROM quiz_attempts
        WHERE user_id = %s;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (user_id,),
            )

            row = cursor.fetchone()

    return {
        "quizzes_taken": int(row[0]),
        "average_score": float(row[1]),
        "best_score": float(row[2]),
    }
 