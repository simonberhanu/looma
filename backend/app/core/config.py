from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Neon pooled URL for the app; the direct URL is only used by migrations.
    database_url: str
    database_url_direct: str | None = None
    db_null_pool: bool = False

    session_secret: str
    session_cookie_name: str = "looma_session"
    session_days: int = 30
    cookie_secure: bool = True

    cors_origins: list[str] = []
    frontend_dist: str | None = None

    @field_validator("session_secret")
    @classmethod
    def _long_secret(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("SESSION_SECRET must be at least 32 characters")
        return value

    @property
    def migration_url(self) -> str:
        return self.database_url_direct or self.database_url


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
