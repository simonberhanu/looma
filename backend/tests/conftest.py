import asyncio
import os
import sys
from pathlib import Path

import pytest

# Point the app at a disposable local database before it is imported.
TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "postgresql://postgres@localhost:5433/looma_test")
os.environ["DATABASE_URL"] = TEST_DATABASE_URL
os.environ["DATABASE_URL_DIRECT"] = TEST_DATABASE_URL
os.environ["SESSION_SECRET"] = "test-secret-that-is-long-enough-for-hs256"
os.environ["COOKIE_SECURE"] = "false"
os.environ["DB_NULL_POOL"] = "true"

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "alembic" / "versions"))


async def _reset_schema() -> None:
    import importlib

    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy.pool import NullPool

    from app.core.db import async_url_and_args

    migrations = [importlib.import_module(p.stem) for p in sorted((ROOT / "alembic" / "versions").glob("0*.py"))]
    url, args = async_url_and_args(TEST_DATABASE_URL)
    engine = create_async_engine(url, poolclass=NullPool, connect_args=args)
    async with engine.begin() as conn:
        await conn.execute(text("DROP SCHEMA public CASCADE"))
        await conn.execute(text("CREATE SCHEMA public"))
        for migration in migrations:
            for statement in migration.STATEMENTS:
                await conn.execute(text(statement))
    await engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def database() -> None:
    asyncio.run(_reset_schema())


@pytest.fixture
async def client():
    from httpx import ASGITransport, AsyncClient

    from app.main import app

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c


_counter = 0


@pytest.fixture
async def user(client):
    """A signed-in client for a fresh user in UTC."""
    global _counter
    _counter += 1
    body = {"email": f"alex{_counter}@example.com", "password": "correct horse", "display_name": "Alex"}
    response = await client.post("/api/v1/auth/register", json=body)
    assert response.status_code == 201, response.text
    return response.json()
