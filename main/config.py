from pydantic_settings import BaseSettings, SettingsConfigDict

from main.db import close_engine, get_session, init_engine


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

    JWT_SECRET: str
    JWT_EXPIRE_HOURS: int = 8
    MFA_TOKEN_EXPIRE_MINUTES: int = 5
    RESET_TOKEN_EXPIRE_MINUTES: int = 30
    ACTIVATION_TOKEN_EXPIRE_HOURS: int = 72
    FERNET_KEY: str

    SMTP_HOST: str = "mailpit"
    SMTP_PORT: int = 1025
    SMTP_FROM: str = "vet-lab <no-reply@vet-lab.local>"
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_STARTTLS: bool = False
    APP_PUBLIC_URL: str = "http://localhost:3000"

    BOOTSTRAP_TENANT_SLUG: str = "megavet"
    BOOTSTRAP_ADMIN_EMAIL: str = ""
    BOOTSTRAP_ADMIN_NAME: str = "Admin"
    BOOTSTRAP_ADMIN_PASSWORD: str = ""


settings = Settings()


async def initialize() -> None:
    """Create the database engine, then the bootstrap admin when it is missing."""
    # Imported here: main.auth reads `settings` from this module at import time.
    from main.auth.bootstrap import bootstrap_admin

    init_engine(
        settings.DATABASE_URL,
        pool_size=settings.DB_POOL_SIZE,
        max_overflow=settings.DB_MAX_OVERFLOW,
    )
    async for session in get_session():
        await bootstrap_admin(
            session,
            tenant_slug=settings.BOOTSTRAP_TENANT_SLUG,
            email=settings.BOOTSTRAP_ADMIN_EMAIL,
            name=settings.BOOTSTRAP_ADMIN_NAME,
            password=settings.BOOTSTRAP_ADMIN_PASSWORD,
        )


async def shutdown() -> None:
    """Close every pooled database connection."""
    await close_engine()
