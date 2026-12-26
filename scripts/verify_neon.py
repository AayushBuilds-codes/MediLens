"""Verify Neon PostgreSQL connectivity and pgvector availability without printing secrets."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from urllib.parse import urlparse, urlunparse

from dotenv import load_dotenv
import psycopg


ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_LOCAL = ROOT_DIR / ".env.local"
TARGET_DB = os.getenv("NEON_DATABASE_NAME", "medilens_db")


def swap_database_name(url: str, db_name: str) -> str:
    parsed = urlparse(url)
    return urlunparse(parsed._replace(path=f"/{db_name}"))


def main() -> int:
    if ENV_LOCAL.exists():
        load_dotenv(ENV_LOCAL, override=False)
    else:
        print("ERROR: .env.local not found.")
        return 1

    raw_url = os.getenv("DATABASE_URL_UNPOOLED") or os.getenv("DATABASE_URL")
    if not raw_url:
        print("ERROR: DATABASE_URL_UNPOOLED / DATABASE_URL not set in .env.local.")
        return 1

    target_url = swap_database_name(raw_url, TARGET_DB)
    branch = os.getenv("NEON_BRANCH", "unknown")
    branch_id = os.getenv("NEON_BRANCH_ID", "unknown")

    # Strip channel_binding if present only when psycopg/libpq doesn't need it; psycopg 3 supports it.
    try:
        with psycopg.connect(target_url, connect_timeout=15, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT current_database(), version();")
                db_name, pg_version = cur.fetchone()

                cur.execute(
                    """
                    SELECT default_version, installed_version
                    FROM pg_available_extensions
                    WHERE name = 'vector';
                    """
                )
                row = cur.fetchone()
                if row is None:
                    pgvector_status = "NOT AVAILABLE"
                else:
                    default_ver, installed_ver = row
                    if installed_ver is None:
                        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
                        cur.execute(
                            "SELECT installed_version FROM pg_available_extensions WHERE name = 'vector';"
                        )
                        installed_ver = cur.fetchone()[0]
                    pgvector_status = f"ENABLED (version {installed_ver}, default {default_ver})"

        print("Neon PostgreSQL verification succeeded.")
        print(f"Branch:   {branch} ({branch_id})")
        print(f"Database: {db_name}")
        print(f"Postgres: {pg_version.split(',')[0]}")
        print(f"pgvector: {pgvector_status}")
        return 0
    except Exception as exc:
        # Never print connection strings or env vars; print only exception class & safe message.
        print(f"ERROR: Database verification failed ({type(exc).__name__}): {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
