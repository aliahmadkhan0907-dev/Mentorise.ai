from database.connection import get_connection


def get_tutor_questions_today(
    user_id: int,
) -> int:

    query = """
        SELECT
            tutor_questions
        FROM usage_tracking
        WHERE user_id = %s
          AND usage_date = CURRENT_DATE;
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (user_id,),
            )

            row = cursor.fetchone()

    if row is None:
        return 0

    return row[0]


def increment_tutor_questions(
    user_id: int,
) -> None:

    query = """
        INSERT INTO usage_tracking (
            user_id,
            usage_date,
            tutor_questions
        )
        VALUES (
            %s,
            CURRENT_DATE,
            1
        )
        ON CONFLICT (
            user_id,
            usage_date
        )
        DO UPDATE SET
            tutor_questions =
                usage_tracking.tutor_questions + 1,
            updated_at = NOW();
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute(
                query,
                (user_id,),
            )

        connection.commit()
 