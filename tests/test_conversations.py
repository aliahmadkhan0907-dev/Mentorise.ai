import uuid

from database.connection import get_connection
from database.materials import create_material
from database.conversations import (
    get_conversation,
    save_conversation,
    delete_conversation,
)


def create_test_user():
    email = f"conversation_test_{uuid.uuid4().hex}@example.com"

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO users (
                    display_name,
                    email,
                    password_hash
                )
                VALUES (%s, %s, %s)
                RETURNING id;
                """,
                (
                    "Conversation Test User",
                    email,
                    "test-password-hash",
                ),
            )

            user_id = cursor.fetchone()[0]

        connection.commit()

    return user_id


def delete_test_user(user_id):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                DELETE FROM users
                WHERE id = %s;
                """,
                (user_id,),
            )

        connection.commit()


def create_test_material(user_id):
    return create_material(
        user_id=user_id,
        title="Conversation Test Material",
        original_filename="conversation.pdf",
        stored_file_path="data/materials/conversation.pdf",
        extracted_text="Test material for conversation testing.",
        page_count=1,
        character_count=40,
        file_hash="conversation-test-file-hash",
    )


def test_save_and_get_conversation():
    user_id = create_test_user()

    try:
        material_id = create_test_material(user_id)

        messages = [
            {
                "role": "user",
                "content": "What is machine learning?",
            },
            {
                "role": "assistant",
                "content": "Machine learning allows computers to learn from data.",
            },
        ]

        save_conversation(
            user_id=user_id,
            material_id=material_id,
            messages=messages,
        )

        conversation = get_conversation(
            user_id=user_id,
            material_id=material_id,
        )

        assert conversation == messages

    finally:
        delete_test_user(user_id)


def test_update_existing_conversation():
    user_id = create_test_user()

    try:
        material_id = create_test_material(user_id)

        first_messages = [
            {
                "role": "user",
                "content": "What is Python?",
            }
        ]

        save_conversation(
            user_id=user_id,
            material_id=material_id,
            messages=first_messages,
        )

        updated_messages = [
            {
                "role": "user",
                "content": "What is Python?",
            },
            {
                "role": "assistant",
                "content": "Python is a programming language.",
            },
        ]

        save_conversation(
            user_id=user_id,
            material_id=material_id,
            messages=updated_messages,
        )

        conversation = get_conversation(
            user_id=user_id,
            material_id=material_id,
        )

        assert conversation == updated_messages

    finally:
        delete_test_user(user_id)


def test_delete_conversation():
    user_id = create_test_user()

    try:
        material_id = create_test_material(user_id)

        messages = [
            {
                "role": "user",
                "content": "Test question",
            }
        ]

        save_conversation(
            user_id=user_id,
            material_id=material_id,
            messages=messages,
        )

        deleted = delete_conversation(
            user_id=user_id,
            material_id=material_id,
        )

        assert deleted is True

        conversation = get_conversation(
            user_id=user_id,
            material_id=material_id,
        )

        assert conversation == []

    finally:
        delete_test_user(user_id)