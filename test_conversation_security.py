from database.connection import get_connection
from database.conversations import (
    get_conversation,
    save_conversation,
    delete_conversation,
)


print("==============================")
print("CONVERSATION SECURITY TEST")
print("==============================")


MATERIAL_ID = 64

REAL_USER_ID = 6
FAKE_USER_ID = 1


# =========================================================
# CREATE TEST CONVERSATION
# =========================================================

test_messages = [
    {
        "role": "user",
        "content": "Security test message",
    },
    {
        "role": "assistant",
        "content": "Security test response",
    },
]


print("\n1. Saving test conversation for real owner...")

save_conversation(
    user_id=REAL_USER_ID,
    material_id=MATERIAL_ID,
    messages=test_messages,
)

print("Conversation saved ✅")


# =========================================================
# TEST REAL OWNER
# =========================================================

print("\n2. Testing real owner access...")

real_user_conversation = get_conversation(
    user_id=REAL_USER_ID,
    material_id=MATERIAL_ID,
)

print(
    "Real user conversation:",
    "ACCESS GRANTED ✅"
    if real_user_conversation
    else "ACCESS DENIED ❌",
)


# =========================================================
# TEST OTHER USER
# =========================================================

print("\n3. Testing another user...")

fake_user_conversation = get_conversation(
    user_id=FAKE_USER_ID,
    material_id=MATERIAL_ID,
)

print(
    "Other user conversation:",
    "ACCESS GRANTED ❌"
    if fake_user_conversation
    else "ACCESS DENIED ✅",
)


# =========================================================
# CLEAN UP TEST DATA
# =========================================================

print("\n4. Cleaning up test conversation...")

deleted = delete_conversation(
    user_id=REAL_USER_ID,
    material_id=MATERIAL_ID,
)

print(
    "Test conversation deleted:",
    "YES ✅" if deleted else "NO ⚠️",
)


# =========================================================
# FINAL RESULT
# =========================================================

print("\n==============================")
print("TEST RESULT")
print("==============================")


if (
    real_user_conversation
    and not fake_user_conversation
    and deleted
):

    print(
        "Conversation authorization test: PASS ✅"
    )

else:

    print(
        "Conversation authorization test: FAIL ❌"
    )
 