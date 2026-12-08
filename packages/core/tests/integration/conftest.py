"""Integration tests run against a real, disposable Postgres.

Set TEST_DATABASE_URL to a database whose name contains "test": the public schema is
dropped and every migration in supabase/migrations is applied, exactly as in production.
"""

import os
from pathlib import Path

import psycopg
import pytest
from farol.db import create_pool

MIGRATIONS = Path(__file__).parents[4] / "supabase" / "migrations"
DSN = os.environ.get("TEST_DATABASE_URL")

pytestmark = pytest.mark.integration


def pytest_collection_modifyitems(items):
    if DSN:
        return
    skip = pytest.mark.skip(reason="TEST_DATABASE_URL not set")
    for item in items:
        if "integration" in str(item.fspath):
            item.add_marker(skip)


@pytest.fixture(scope="session")
def migrated_db():
    assert "test" in psycopg.conninfo.conninfo_to_dict(DSN)["dbname"], (
        "refusing a non-test database"
    )
    with psycopg.connect(DSN, autocommit=True) as conn:
        conn.execute("drop schema public cascade; create schema public;")
        for migration in sorted(MIGRATIONS.glob("*.sql")):
            conn.execute(migration.read_text())
    return DSN


@pytest.fixture
async def pool(migrated_db):
    pool = create_pool(migrated_db)
    await pool.open()
    async with pool.connection() as conn:
        await conn.execute("truncate jobs, ingestion_runs restart identity")
    yield pool
    await pool.close()
