
from database.search import search_similar_chunks
from database.connection import get_connection


print("==============================")
print("RAG AUTHORIZATION TEST")
print("==============================")


MATERIAL_ID = 64

REAL_USER_ID = 6
FAKE_USER_ID = 1


# =========================================================
# CREATE TEST EMBEDDING
# =========================================================

with get_connection() as connection:

    with connection.cursor() as cursor:

        cursor.execute(
            """
            SELECT embedding
            FROM material_chunks
            WHERE material_id = %s
            LIMIT 1;
            """,
            (MATERIAL_ID,),
        )

        row = cursor.fetchone()


if row is None:

    raise ValueError(
        f"No chunks found for material {MATERIAL_ID}."
    )


query_embedding = row[0]


# =========================================================
# TEST REAL OWNER
# =========================================================

print("\n1. Testing real owner...")

real_user_results = search_similar_chunks(
    user_id=REAL_USER_ID,
    material_id=MATERIAL_ID,
    query_embedding=query_embedding,
    limit=5,
)

print(
    f"Real user chunks returned: "
    f"{len(real_user_results)}"
)


# =========================================================
# TEST DIFFERENT USER
# =========================================================

print("\n2. Testing another user...")

fake_user_results = search_similar_chunks(
    user_id=FAKE_USER_ID,
    material_id=MATERIAL_ID,
    query_embedding=query_embedding,
    limit=5,
)

print(
    f"Other user chunks returned: "
    f"{len(fake_user_results)}"
)


# =========================================================
# SECURITY RESULT
# =========================================================

print("\n==============================")
print("TEST RESULT")
print("==============================")


if (
    len(real_user_results) > 0
    and len(fake_user_results) == 0
):

    print(
        "RAG authorization test: PASS ✅"
    )

else:

    print(
        "RAG authorization test: FAIL ❌"
    )
 