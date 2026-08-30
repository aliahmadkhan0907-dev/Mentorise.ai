import uuid

from database.connection import get_connection
from database.materials import create_material
from database.quiz_attempts import (
    create_quiz_attempt,
    get_material_quiz_attempts,
    get_user_quiz_attempts,
)


def create_test_user():
    email = f"quiz_test_{uuid.uuid4().hex}@example.com"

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
                    "Quiz Test User",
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


def test_create_and_get_quiz_attempt():
    user_id = create_test_user()

    try:
        material_id = create_material(
            user_id=user_id,
            title="Quiz Test Material",
            original_filename="quiz-test.pdf",
            stored_file_path="data/materials/quiz-test.pdf",
            extracted_text="Quiz test study material.",
            page_count=3,
            character_count=28,
            file_hash="test-file-hash",
        )

        attempt_id = create_quiz_attempt(
            user_id=user_id,
            material_id=material_id,
            score=8,
            total_questions=10,
        )

        assert isinstance(attempt_id, int)

        attempts = get_user_quiz_attempts(
            user_id=user_id,
        )

        assert len(attempts) == 1
        assert attempts[0]["id"] == attempt_id
        assert attempts[0]["material_id"] == material_id
        assert attempts[0]["score"] == 8
        assert attempts[0]["total_questions"] == 10
        assert attempts[0]["percentage"] == 80.0

    finally:
        delete_test_user(user_id)


def test_get_material_quiz_attempts():
    user_id = create_test_user()

    try:
        material_id = create_material(
            user_id=user_id,
            title="Material Attempts Test",
            original_filename="attempts.pdf",
            stored_file_path="data/materials/attempts.pdf",
            extracted_text="Testing quiz attempts.",
            page_count=2,
            character_count=22,
            file_hash="test-file-hash",
        )

        create_quiz_attempt(
            user_id=user_id,
            material_id=material_id,
            score=5,
            total_questions=5,
        )

        create_quiz_attempt(
            user_id=user_id,
            material_id=material_id,
            score=3,
            total_questions=5,
        )

        attempts = get_material_quiz_attempts(
            user_id=user_id,
            material_id=material_id,
        )

        assert len(attempts) == 2
        assert attempts[0]["material_id"] == material_id
        assert attempts[1]["material_id"] == material_id

    finally:
        delete_test_user(user_id)


def test_user_cannot_see_another_users_attempts():
    owner_id = create_test_user()
    other_user_id = create_test_user()

    try:
        material_id = create_material(
            user_id=owner_id,
            title="Private Quiz Material",
            original_filename="private.pdf",
            stored_file_path="data/materials/private.pdf",
            extracted_text="Private quiz material.",
            page_count=1,
            character_count=21,
            file_hash="test-file-hash",
        )

        create_quiz_attempt(
            user_id=owner_id,
            material_id=material_id,
            score=9,
            total_questions=10,
        )

        other_user_attempts = get_user_quiz_attempts(
            user_id=other_user_id,
        )

        assert other_user_attempts == []

        other_material_attempts = get_material_quiz_attempts(
            user_id=other_user_id,
            material_id=material_id,
        )

        assert other_material_attempts == []

    finally:
        delete_test_user(owner_id)
        delete_test_user(other_user_id)


def test_invalid_score_is_rejected():
    user_id = create_test_user()

    try:
        material_id = create_material(
            user_id=user_id,
            title="Invalid Score Test",
            original_filename="invalid.pdf",
            stored_file_path="data/materials/invalid.pdf",
            extracted_text="Invalid score test.",
            page_count=1,
            character_count=19,
            file_hash="test-file-hash",
        )

        try:
            create_quiz_attempt(
                user_id=user_id,
                material_id=material_id,
                score=11,
                total_questions=10,
            )

            assert False, "Expected ValueError"

        except ValueError:
            pass

    finally:
        delete_test_user(user_id)
 