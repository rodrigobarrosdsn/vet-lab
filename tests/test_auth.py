import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from main.auth.deps import CurrentStaff, Scopes, require_any_scope, require_scopes
from main.auth.security import create_access_token, create_mfa_token


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def probe():
    """A route guarded the way every protected staff-rbac route is guarded."""
    app = FastAPI()

    @app.get("/probe")
    async def probe_route(
        staff: CurrentStaff = require_scopes(Scopes.ROLE_MANAGE),
    ) -> dict[str, int]:
        return {"id": staff.id, "tenant_id": staff.tenant_id}

    @app.get("/probe-any")
    async def probe_any(
        staff: CurrentStaff = require_any_scope(Scopes.STAFF_READ, Scopes.ROLE_MANAGE),
    ) -> dict[str, int]:
        return {"id": staff.id}

    return TestClient(app)


def test_protected_route_returns_401_when_token_missing(probe) -> None:
    response = probe.get("/probe")

    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_protected_route_returns_401_when_token_invalid(probe) -> None:
    response = probe.get("/probe", headers=_bearer("not-a-jwt"))

    assert response.status_code == 401


def test_protected_route_returns_403_when_scope_missing(probe) -> None:
    token, _ = create_access_token(5, 1, [Scopes.STAFF_READ])

    response = probe.get("/probe", headers=_bearer(token))

    assert response.status_code == 403


def test_protected_route_returns_caller_when_scope_present(probe) -> None:
    token, _ = create_access_token(5, 1, [Scopes.ROLE_MANAGE])

    response = probe.get("/probe", headers=_bearer(token))

    assert response.status_code == 200
    assert response.json() == {"id": 5, "tenant_id": 1}


def test_protected_route_returns_401_when_mfa_token_used(probe) -> None:
    response = probe.get("/probe", headers=_bearer(create_mfa_token(5, 1)))

    assert response.status_code == 401


def test_any_scope_route_returns_403_when_no_listed_scope(probe) -> None:
    allowed, _ = create_access_token(5, 1, [Scopes.STAFF_READ])
    denied, _ = create_access_token(5, 1, [Scopes.PET_READ])

    assert probe.get("/probe-any", headers=_bearer(allowed)).status_code == 200
    assert probe.get("/probe-any", headers=_bearer(denied)).status_code == 403
