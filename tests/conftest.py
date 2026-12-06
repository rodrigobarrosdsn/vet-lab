import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from main.app import app
from main.config import settings


@pytest.fixture
def client():
    """TestClient with the lifespan running, against the real database."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def engine():
    sync_engine = create_engine(settings.DATABASE_URL)
    yield sync_engine
    sync_engine.dispose()


@pytest.fixture
def db(engine):
    """Synchronous ORM session on the same database, to arrange and inspect rows."""
    with Session(engine, expire_on_commit=False) as session:
        yield session
