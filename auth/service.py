"""Database-backed signup and login logic, independent of Streamlit UI."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass

import psycopg
from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)
from psycopg.errors import UniqueViolation

from database.connection import get_connection


logger = logging.getLogger(__name__)
password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
)

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
MINIMUM_PASSWORD_LENGTH = 12
MAXIMUM_PASSWORD_BYTES = 1024


class SignupValidationError(ValueError):
    """Raised when signup input does not meet the application's requirements."""


class DuplicateEmailError(ValueError):
    """Raised when an account already uses the submitted email address."""


class InvalidCredentialsError(ValueError):
    """Raised when a login attempt cannot be authenticated."""


class AuthenticationServiceError(RuntimeError):
    """Raised when the authentication service cannot access the database."""


@dataclass(frozen=True)
class AuthenticatedUser:
    """The small set of account details needed after authentication."""

    id: int
    display_name: str


def normalize_email(email: str) -> str:
    """Normalize an email address before storing or looking it up."""

    return email.strip().casefold()


def validate_signup_input(
    display_name: str,
    email: str,
    password: str,
    password_confirmation: str,
) -> tuple[str, str]:
    """Validate signup data and return normalized name and email."""

    normalized_name = display_name.strip()
    normalized_email = normalize_email(email)

    if len(normalized_name) < 2 or len(normalized_name) > 100:
        raise SignupValidationError("Name must contain 2 to 100 characters.")

    if not EMAIL_PATTERN.fullmatch(normalized_email):
        raise SignupValidationError("Enter a valid email address.")

    if len(password) < MINIMUM_PASSWORD_LENGTH:
        raise SignupValidationError(
            f"Password must be at least {MINIMUM_PASSWORD_LENGTH} characters."
        )

    if len(password.encode("utf-8")) > MAXIMUM_PASSWORD_BYTES:
        raise SignupValidationError("Password is too long.")

    if password != password_confirmation:
        raise SignupValidationError("Passwords do not match.")

    return normalized_name, normalized_email


def hash_password(password: str) -> str:
    """Hash a password with Argon2id. Plain-text passwords are never stored."""

    return password_hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Return whether a password matches its stored Argon2id hash."""

    try:
        return password_hasher.verify(password_hash, password)
    except (InvalidHashError, VerificationError, VerifyMismatchError):
        return False


def create_user(
    display_name: str,
    email: str,
    password: str,
    password_confirmation: str,
) -> AuthenticatedUser:
    """Validate, hash, and insert a new user account."""

    normalized_name, normalized_email = validate_signup_input(
        display_name,
        email,
        password,
        password_confirmation,
    )
    password_hash = hash_password(password)

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO users (display_name, email, password_hash)
                    VALUES (%s, %s, %s)
                    RETURNING id, display_name
                    """,
                    (normalized_name, normalized_email, password_hash),
                )
                user_id, saved_name = cursor.fetchone()
    except UniqueViolation as error:
        raise DuplicateEmailError(
            "An account with this email already exists."
        ) from error
    except psycopg.Error as error:
        logger.exception("Unable to create Mentorise user account.")
        raise AuthenticationServiceError(
            "The account could not be created right now. Please try again."
        ) from error

    return AuthenticatedUser(id=user_id, display_name=saved_name)


def authenticate_user(email: str, password: str) -> AuthenticatedUser:
    """Return the user for valid credentials, without exposing failure details."""

    normalized_email = normalize_email(email)

    if not normalized_email or not password:
        raise InvalidCredentialsError("Email or password is incorrect.")

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT id, display_name, password_hash
                    FROM users
                    WHERE email = %s
                    """,
                    (normalized_email,),
                )
                row = cursor.fetchone()
    except psycopg.Error as error:
        logger.exception("Unable to authenticate Mentorise user.")
        raise AuthenticationServiceError(
            "Login is temporarily unavailable. Please try again."
        ) from error

    if not row or not verify_password(row[2], password):
        raise InvalidCredentialsError("Email or password is incorrect.")

    return AuthenticatedUser(id=row[0], display_name=row[1])
