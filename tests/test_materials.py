import uuid

from database.connection import get_connection
from database.materials import (
    create_material,
    get_user_materials,
    get_material,
    delete_material,
)


def create_test_user():
    email = f"test_{uuid.uuid4().hex}@example.com"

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
                    "Test User",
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


def test_create_and_get_material():
    user_id = create_test_user()

    try:
        material_id = create_material(
            user_id=user_id,
            title="Test Material",
            original_filename="test.pdf",
            stored_file_path="data/materials/test.pdf",
            extracted_text="This is test study material.",
            page_count=5,
            character_count=30,
            file_hash="test-hash",
        )

        materials = get_user_materials(user_id)

        assert len(materials) == 1
        assert materials[0]["id"] == material_id
        assert materials[0]["name"] == "Test Material"
        assert materials[0]["original_name"] == "test.pdf"

    finally:
        delete_test_user(user_id)


def test_user_cannot_access_another_users_material():
    owner_id = create_test_user()
    other_user_id = create_test_user()

    try:
        material_id = create_material(
            user_id=owner_id,
            title="Private Material",
            original_filename="private.pdf",
            stored_file_path="data/materials/private.pdf",
            extracted_text="Private study material.",
            page_count=2,
            character_count=25,
            file_hash="test-hash",
        )

        material = get_material(
            material_id=material_id,
            user_id=other_user_id,
        )

        assert material is None

    finally:
        delete_test_user(owner_id)
        delete_test_user(other_user_id)


def test_delete_material():
    user_id = create_test_user()

    try:
        material_id = create_material(
            user_id=user_id,
            title="Delete Me",
            original_filename="delete.pdf",
            stored_file_path="data/materials/delete.pdf",
            extracted_text="Material to delete.",
            page_count=1,
            character_count=20,
            file_hash="test-hash",
        )

        deleted = delete_material(
            material_id=material_id,
            user_id=user_id,
        )

        assert deleted is True

        material = get_material(
            material_id=material_id,
            user_id=user_id,
        )

        assert material is None

    finally:
        delete_test_user(user_id)