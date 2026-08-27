"""Focused database-backed tests for authentication logic."""

from __future__ import annotations

import unittest
from uuid import uuid4

from auth.service import (
    DuplicateEmailError,
    InvalidCredentialsError,
    authenticate_user,
    create_user,
    verify_password,
)
from database.connection import get_connection


class AuthenticationServiceTests(unittest.TestCase):
    """Verify signup and login behavior against a temporary database user."""

    def setUp(self) -> None:
        self.email = f"auth-test-{uuid4().hex}@example.com"
        self.password = "A secure temporary password!"

    def tearDown(self) -> None:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("DELETE FROM users WHERE email = %s", (self.email,))

    def test_signup_duplicate_rejection_and_login(self) -> None:
        user = create_user(
            "Test User",
            self.email,
            self.password,
            self.password,
        )

        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT password_hash FROM users WHERE id = %s",
                    (user.id,),
                )
                password_hash = cursor.fetchone()[0]

        self.assertNotEqual(password_hash, self.password)
        self.assertTrue(password_hash.startswith("$argon2"))
        self.assertTrue(verify_password(password_hash, self.password))

        with self.assertRaises(DuplicateEmailError):
            create_user(
                "Test User",
                self.email,
                self.password,
                self.password,
            )

        with self.assertRaises(InvalidCredentialsError):
            authenticate_user(self.email, "wrong password")

        logged_in_user = authenticate_user(self.email, self.password)
        self.assertEqual(logged_in_user.id, user.id)
        self.assertEqual(logged_in_user.display_name, "Test User")
