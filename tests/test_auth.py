from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from main.auth.deps import CurrentStaff, Scopes, require_any_scope, require_scopes
from main.auth.security import create_access_token, create_mfa_token
from main.config import settings
from main.models import Group
from tests.conftest import bearer, login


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
    response = probe.get("/probe", headers=bearer("not-a-jwt"))

    assert response.status_code == 401


def test_protected_route_returns_403_when_scope_missing(probe) -> None:
    token, _ = create_access_token(5, 1, [Scopes.STAFF_READ])

    response = probe.get("/probe", headers=bearer(token))

    assert response.status_code == 403


def test_protected_route_returns_caller_when_scope_present(probe) -> None:
    token, _ = create_access_token(5, 1, [Scopes.ROLE_MANAGE])

    response = probe.get("/probe", headers=bearer(token))

    assert response.status_code == 200
    assert response.json() == {"id": 5, "tenant_id": 1}


def test_protected_route_returns_401_when_mfa_token_used(probe) -> None:
    response = probe.get("/probe", headers=bearer(create_mfa_token(5, 1)))

    assert response.status_code == 401


def test_any_scope_route_returns_403_when_no_listed_scope(probe) -> None:
    allowed, _ = create_access_token(5, 1, [Scopes.STAFF_READ])
    denied, _ = create_access_token(5, 1, [Scopes.PET_READ])

    assert probe.get("/probe-any", headers=bearer(allowed)).status_code == 200
    assert probe.get("/probe-any", headers=bearer(denied)).status_code == 403


def _claims(token: str) -> dict:
    return jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])


def test_login_returns_jwt_when_credentials_valid(client, db, make_staff) -> None:
    user, password = make_staff("Clinician")
    group = db.get(Group, user.group_id)

    response = login(client, user.email, password)

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"  # noqa: S105 - token type
    assert body["expires_in"] == 8 * 3600
    assert "mfa_token" not in body
    claims = _claims(body["access_token"])
    assert claims["sub"] == str(user.id)
    assert claims["tenant_id"] == user.tenant_id
    assert set(claims["scopes"]) == {p.name for p in group.permissions}
    assert set(claims["scopes"]) == {
        "tutor:read",
        "pet:read",
        "appointment:read",
        "appointment:manage",
        "crm:read",
    }


def test_login_returns_401_when_password_wrong(client, make_staff) -> None:
    user, _ = make_staff()

    wrong_password = login(client, user.email, "wrong-password")
    unknown_email = login(client, "nobody@example.com", "wrong-password")

    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()
    assert "access_token" not in wrong_password.json()


def test_login_returns_401_when_user_inactive(client, make_staff) -> None:
    user, password = make_staff(active=False)

    response = login(client, user.email, password)

    assert response.status_code == 401
    assert "access_token" not in response.json()


def test_login_returns_401_when_tenant_slug_differs(client, make_staff) -> None:
    user, password = make_staff()

    response = login(client, user.email, password, tenant_slug="other-clinic")

    assert response.status_code == 401


def test_me_returns_profile_when_bearer_valid(client, make_staff) -> None:
    user, password = make_staff("Reception")
    token = login(client, user.email, password).json()["access_token"]

    me = client.get("/v1/me", headers=bearer(token))
    scopes = client.get("/v1/me/scopes", headers=bearer(token))

    assert me.status_code == 200
    body = me.json()
    assert body["id"] == user.id
    assert body["email"] == user.email
    assert body["tenant_id"] == user.tenant_id
    assert body["group"]["name"] == "Reception"
    assert body["mfa_enabled"] is False
    assert set(body["scopes"]) == set(_claims(token)["scopes"])
    assert scopes.status_code == 200
    assert scopes.json()["scopes"] == body["scopes"]


def test_me_returns_401_when_no_token(client) -> None:
    assert client.get("/v1/me").status_code == 401


def test_me_returns_401_when_token_expired(client, make_staff) -> None:
    user, _ = make_staff()
    past = datetime.now(UTC) - timedelta(hours=9)
    expired = jwt.encode(
        {
            "sub": str(user.id),
            "tenant_id": user.tenant_id,
            "scopes": [],
            "typ": "access",
            "iat": past,
            "exp": past + timedelta(hours=8),
        },
        settings.JWT_SECRET,
        algorithm="HS256",
    )

    assert client.get("/v1/me", headers=bearer(expired)).status_code == 401
