import pytest
from fastapi.testclient import TestClient

from main.app import app


@pytest.fixture
def client():
    """TestClient with the lifespan running, against the real database."""
    with TestClient(app) as test_client:
        yield test_client
