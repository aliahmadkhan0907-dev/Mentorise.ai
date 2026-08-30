from database.connection import get_connection
from database.usage import get_tutor_questions_today


USER_ID = 6
DAILY_LIMIT = 50


print("==============================")
print("MENTORISE USAGE LIMIT TEST")
print("==============================")


# =========================================================
# SET TODAY'S USAGE TO THE LIMIT
# =========================================================

with get_connection() as connection:

    with connection.cursor() as cursor:

        cursor.execute(
            """
            INSERT INTO usage_tracking (
                user_id,
                usage_date,
                tutor_questions
            )
            VALUES (
                %s,
                CURRENT_DATE,
                %s
            )
            ON CONFLICT (
                user_id,
                usage_date
            )
            DO UPDATE SET
                tutor_questions = EXCLUDED.tutor_questions,
                updated_at = NOW();
            """,
            (
                USER_ID,
                DAILY_LIMIT,
            ),
        )

    connection.commit()


# =========================================================
# CHECK USAGE
# =========================================================

current_usage = get_tutor_questions_today(
    user_id=USER_ID
)


print(
    f"\nToday's usage: {current_usage}"
)


# =========================================================
# VERIFY LIMIT
# =========================================================

if current_usage >= DAILY_LIMIT:

    print(
        "\nDaily limit condition: PASS ✅"
    )

else:

    print(
        "\nDaily limit condition: FAIL ❌"
    )


print("\n==============================")
print("TEST RESULT")
print("==============================")

if current_usage == DAILY_LIMIT:

    print(
        "Tutor limit is correctly reached at 50 questions. ✅"
    )

else:

    print(
        "Tutor limit test failed. ❌"
    )
 