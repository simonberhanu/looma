from collections.abc import AsyncIterator
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import get_settings


def async_url_and_args(url: str) -> tuple[str, dict[str, Any]]:
    """Turn a libpq-style Neon URL into an asyncpg SQLAlchemy URL plus connect args.

    asyncpg does not understand `sslmode`/`channel_binding`, and Neon's pooled
    endpoint (PgBouncer, transaction mode) needs prepared-statement caching off.
    """
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query))
    connect_args: dict[str, Any] = {}

    sslmode = query.pop("sslmode", None)
    query.pop("channel_binding", None)
    if sslmode and sslmode != "disable":
        connect_args["ssl"] = "require"

    if "-pooler" in (parts.hostname or ""):
        query["prepared_statement_cache_size"] = "0"
        connect_args["statement_cache_size"] = 0
        connect_args["prepared_statement_name_func"] = lambda: f"__asyncpg_{uuid4()}__"

    async_url = urlunsplit(("postgresql+asyncpg", parts.netloc, parts.path, urlencode(query), parts.fragment))
    return async_url, connect_args


_settings = get_settings()
_url, _connect_args = async_url_and_args(_settings.database_url)
_pool_kwargs: dict[str, Any] = (
    {"poolclass": NullPool} if _settings.db_null_pool else {"pool_size": 5, "max_overflow": 5, "pool_recycle": 300}
)

engine = create_async_engine(_url, pool_pre_ping=True, connect_args=_connect_args, **_pool_kwargs)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
