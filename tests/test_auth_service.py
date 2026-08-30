"""Focused database-backed tests for authentication logic."""

from __future__ import annotations

import unittest
from uuid import uuid4

from auth.service import (
    DuplicateEmailError,
    InvalidCredentialsError,
    SignupValidationError,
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
                cursor.execute(
                    "DELETE FROM users WHERE email = %s",
                    (self.email,),
                )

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
        self.assertTrue(
            verify_password(
                password_hash,
                self.password,
            )
        )

        with self.assertRaises(DuplicateEmailError):
            create_user(
                "Test User",
                self.email,
                self.password,
                self.password,
            )

        with self.assertRaises(InvalidCredentialsError):
            authenticate_user(
                self.email,
                "wrong password",
            )

        logged_in_user = authenticate_user(
            self.email,
            self.password,
        )

        self.assertEqual(
            logged_in_user.id,
            user.id,
        )

        self.assertEqual(
            logged_in_user.display_name,
            "Test User",
        )

    def test_signup_rejects_invalid_email(self) -> None:
        with self.assertRaises(SignupValidationError):
            create_user(
                "Test User",
                "not-an-email",
                self.password,
                self.password,
            )

    def test_signup_rejects_short_password(self) -> None:
        with self.assertRaises(SignupValidationError):
            create_user(
                "Test User",
                self.email,
                "short",
                "short",
            )

    def test_signup_rejects_password_mismatch(self) -> None:
        with self.assertRaises(SignupValidationError):
            create_user(
                "Test User",
                self.email,
                self.password,
                "A different password!",
            )

    def test_signup_rejects_invalid_name(self) -> None:
        with self.assertRaises(SignupValidationError):
            create_user(
                "A",
                self.email,
                self.password,
                self.password,
            )

    def test_login_rejects_empty_credentials(self) -> None:
        with self.assertRaises(InvalidCredentialsError):
            authenticate_user(
                "",
                "",
            )

    def test_email_is_normalized(self) -> None:
        user = create_user(
            "Test User",
            f"  {self.email.upper()}  ",
            self.password,
            self.password,
        )

        logged_in_user = authenticate_user(
            f"  {self.email.upper()}  ",
            self.password,
        )

        self.assertEqual(
            logged_in_user.id,
            user.id,
        )
        
    def test_signup_rejects_password_over_byte_limit(self) -> None:
        oversized_password = "A" * 1025

        with self.assertRaises(SignupValidationError):
            create_user(
                "Test User",
                self.email,
                oversized_password,
                oversized_password,
            )
 
        
         
 