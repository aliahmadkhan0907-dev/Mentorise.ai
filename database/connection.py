"""Small, reusable PostgreSQL connection helpers.

This module does not change how the Streamlit pages store or load data yet.
"""

from __future__ import annotations

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def get_database_url() -> str:
    """Return DATABASE_URL from the project's .env file or environment."""

    load_dotenv(PROJECT_ROOT / ".env")

    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is missing. Add it to your .env file using the "
            "format shown in .env.example."
        )

    return database_url


def get_connection() -> psycopg.Connection:
    """Open and return a PostgreSQL connection using DATABASE_URL."""

    return psycopg.connect(get_database_url())
