from app.core.db import async_url_and_args


def test_neon_pooled_url_is_adapted_for_asyncpg():
    url, args = async_url_and_args(
        "postgresql://u:p@ep-cool-name-123-pooler.us-west-2.aws.neon.tech/looma?sslmode=require&channel_binding=require"
    )
    assert url.startswith("postgresql+asyncpg://u:p@ep-cool-name-123-pooler.us-west-2.aws.neon.tech/looma")
    assert "sslmode" not in url and "channel_binding" not in url
    assert "prepared_statement_cache_size=0" in url
    assert args["ssl"] == "require" and args["statement_cache_size"] == 0
    assert args["prepared_statement_name_func"]() != args["prepared_statement_name_func"]()


def test_direct_and_local_urls():
    url, args = async_url_and_args("postgres://u:p@ep-cool-name-123.us-west-2.aws.neon.tech/looma?sslmode=require")
    assert url.startswith("postgresql+asyncpg://") and args == {"ssl": "require"}
    url, args = async_url_and_args("postgresql://postgres@localhost:5433/looma_test")
    assert url == "postgresql+asyncpg://postgres@localhost:5433/looma_test" and args == {}
