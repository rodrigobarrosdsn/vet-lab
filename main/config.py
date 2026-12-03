from pydantic_settings import BaseSettings, SettingsConfigDict

from main.db import close_engine, init_engine


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    DATABASE_URL: str
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20

    ENABLE_TRACE_SQL: bool = False


settings = Settings()


async def initialize() -> None:
    """Create the database engine. Connections open lazily, on first use."""
    init_engine(
        settings.DATABASE_URL,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
    )


async def shutdown() -> None:
    """Close every pooled database connection."""
    await close_engine()
