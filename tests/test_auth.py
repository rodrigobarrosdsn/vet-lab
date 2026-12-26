import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select

from main.auth.deps import CurrentStaff, Scopes, require_any_scope, require_scopes
from main.auth.security import (
    create_access_token,
    create_mfa_token,
    hash_opaque_token,
    verify_password,
)
from main.auth.totp import decrypt_secret
from main.config import settings
from main.models import Group, StaffMfaDevice, StaffToken, StaffUser, Tenant
from tests.conftest import STAFF_PASSWORD, bearer, enroll_mfa, login, totp_now

PLAIN_ACTIVATION_PASSWORD = "plain-text-pw"  # noqa: S105 - test credential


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
    user, password = make_staff("Veterinário")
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
    user, password = make_staff("Recepcionista")
    token = login(client, user.email, password).json()["access_token"]

    me = client.get("/v1/me", headers=bearer(token))
    scopes = client.get("/v1/me/scopes", headers=bearer(token))

    assert me.status_code == 200
    body = me.json()
    assert body["id"] == user.id
    assert body["email"] == user.email
    assert body["tenant_id"] == user.tenant_id
    assert body["group"]["name"] == "Recepcionista"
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


def _forgot(client, email, tenant_slug="megavet"):
    return client.post(
        "/v1/auth/forgot-password", json={"tenant_slug": tenant_slug, "email": email}
    )


def test_forgot_password_same_response_when_email_unknown(
    client, make_staff, outbox
) -> None:
    user, _ = make_staff()

    known = _forgot(client, user.email)
    unknown = _forgot(client, f"ghost-{user.email}")
    other_tenant = _forgot(client, user.email, tenant_slug="no-such-clinic")

    assert known.status_code == unknown.status_code == other_tenant.status_code == 200
    assert known.json() == unknown.json() == other_tenant.json()
    assert [(m["kind"], m["to"]) for m in outbox] == [("reset", user.email)]


def test_forgot_password_stores_hashed_single_use_token_when_account_active(
    client, db, make_staff, outbox
) -> None:
    user, _ = make_staff()

    _forgot(client, user.email)

    token = db.scalar(
        select(StaffToken).where(
            StaffToken.staff_id == user.id, StaffToken.purpose == "password_reset"
        )
    )
    raw = outbox[0]["token"]
    assert token.token_hash == hash_opaque_token(raw)
    assert raw not in token.token_hash
    assert token.used_at is None
    lifetime = token.expires_at - token.created_at
    assert abs(lifetime - timedelta(minutes=30)) < timedelta(minutes=1)


def test_forgot_password_returns_429_when_spammed(client, make_staff, outbox) -> None:
    user, _ = make_staff()

    statuses = [_forgot(client, user.email).status_code for _ in range(4)]
    unknown = [_forgot(client, "spam@example.com").status_code for _ in range(4)]

    assert statuses == [200, 200, 200, 429]
    assert unknown == [200, 200, 200, 429]
    assert len(outbox) == 3


def test_reset_password_updates_hash_when_token_valid(
    client, db, make_staff, outbox
) -> None:
    user, old_password = make_staff()
    _forgot(client, user.email)
    raw = outbox[0]["token"]

    response = client.post(
        "/v1/auth/reset-password",
        json={"token": raw, "new_password": "brand-new-pass"},
    )
    reuse = client.post(
        "/v1/auth/reset-password",
        json={"token": raw, "new_password": "another-pass-1"},
    )

    assert response.status_code == 204
    assert response.content == b""
    assert reuse.status_code == 400
    assert login(client, user.email, old_password).status_code == 401
    assert login(client, user.email, "brand-new-pass").status_code == 200
    db.refresh(user)
    assert user.password_hash.startswith("$argon2id$")
    open_tokens = db.scalars(
        select(StaffToken).where(
            StaffToken.staff_id == user.id, StaffToken.used_at.is_(None)
        )
    ).all()
    assert open_tokens == []


def test_reset_password_invalidates_older_reset_tokens_when_used(
    client, make_staff, outbox
) -> None:
    user, _ = make_staff()
    _forgot(client, user.email)
    _forgot(client, user.email)
    older, newer = outbox[0]["token"], outbox[1]["token"]

    older_use = client.post(
        "/v1/auth/reset-password", json={"token": older, "new_password": "pass-older"}
    )
    newer_use = client.post(
        "/v1/auth/reset-password", json={"token": newer, "new_password": "pass-newer"}
    )

    assert older_use.status_code == 400
    assert newer_use.status_code == 204


def test_reset_password_returns_400_when_token_invalid_or_expired(
    client, db, make_staff, outbox
) -> None:
    user, _ = make_staff()
    _forgot(client, user.email)
    raw = outbox[0]["token"]
    stored = db.scalar(select(StaffToken).where(StaffToken.staff_id == user.id))
    stored.expires_at = datetime.now(UTC) - timedelta(minutes=1)
    db.commit()

    expired = client.post(
        "/v1/auth/reset-password", json={"token": raw, "new_password": "valid-pass-1"}
    )
    forged = client.post(
        "/v1/auth/reset-password",
        json={"token": "forged-token", "new_password": "valid-pass-1"},
    )

    assert expired.status_code == 400
    assert forged.status_code == 400
    assert expired.json() == forged.json()


def test_reset_password_returns_400_when_password_short(
    client, make_staff, outbox
) -> None:
    user, password = make_staff()
    _forgot(client, user.email)

    response = client.post(
        "/v1/auth/reset-password",
        json={"token": outbox[0]["token"], "new_password": "short7!"},
    )

    assert response.status_code == 400
    assert login(client, user.email, password).status_code == 200


def _invite(client, db, admin_headers, group_name="Recepcionista"):
    group_id = db.scalar(
        select(Group.id).where(
            Group.name == group_name,
            Group.tenant_id
            == db.scalar(select(Tenant.id).where(Tenant.slug == "megavet")),
        )
    )
    email = f"invite-{uuid.uuid4().hex[:10]}@example.com"
    response = client.post(
        "/v1/staff/",
        headers=admin_headers,
        json={"email": email, "name": "Invitee", "group_id": group_id},
    )
    return response, email


def test_activate_sets_password_and_active_when_token_valid(
    client, db, admin_headers, outbox
) -> None:
    created, email = _invite(client, db, admin_headers)
    [message] = [m for m in outbox if m["to"] == email]

    activated = client.post(
        "/v1/auth/activate",
        json={"token": message["token"], "new_password": "my-own-pass"},
    )
    reuse = client.post(
        "/v1/auth/activate",
        json={"token": message["token"], "new_password": "other-pass-1"},
    )

    assert created.status_code == 201
    assert message["kind"] == "activation"
    assert activated.status_code == 204
    assert activated.content == b""
    assert reuse.status_code == 400
    user = db.get(StaffUser, created.json()["id"])
    db.refresh(user)
    assert user.is_active is True
    assert login(client, email, "my-own-pass").status_code == 200


def test_staff_password_is_hashed_when_activated(
    client, db, admin_headers, outbox
) -> None:
    created, email = _invite(client, db, admin_headers)
    token = next(m["token"] for m in outbox if m["to"] == email)

    client.post(
        "/v1/auth/activate",
        json={"token": token, "new_password": PLAIN_ACTIVATION_PASSWORD},
    )

    user = db.get(StaffUser, created.json()["id"])
    db.refresh(user)
    assert user.password_hash != PLAIN_ACTIVATION_PASSWORD
    assert PLAIN_ACTIVATION_PASSWORD not in user.password_hash
    assert user.password_hash.startswith("$argon2id$")
    assert verify_password(PLAIN_ACTIVATION_PASSWORD, user.password_hash)


def test_activate_returns_400_when_token_invalid_or_expired(
    client, db, admin_headers, outbox
) -> None:
    created, email = _invite(client, db, admin_headers)
    token = next(m["token"] for m in outbox if m["to"] == email)
    stored = db.scalar(
        select(StaffToken).where(StaffToken.staff_id == created.json()["id"])
    )
    stored.expires_at = datetime.now(UTC) - timedelta(minutes=1)
    db.commit()

    expired = client.post(
        "/v1/auth/activate", json={"token": token, "new_password": "valid-pass-1"}
    )
    forged = client.post(
        "/v1/auth/activate", json={"token": "nope", "new_password": "valid-pass-1"}
    )

    assert expired.status_code == 400
    assert forged.status_code == 400
    user = db.get(StaffUser, created.json()["id"])
    db.refresh(user)
    assert user.is_active is False
    assert user.password_hash is None


def test_activate_returns_400_when_token_from_password_reset(
    client, make_staff, outbox
) -> None:
    user, _ = make_staff()
    _forgot(client, user.email)

    response = client.post(
        "/v1/auth/activate",
        json={"token": outbox[0]["token"], "new_password": "valid-pass-1"},
    )

    assert response.status_code == 400


def test_resend_activation_emails_new_link_when_admin_asks(
    client, db, admin_headers, outbox
) -> None:
    created, email = _invite(client, db, admin_headers)
    first = next(m["token"] for m in outbox if m["to"] == email)

    client.post(
        f"/v1/staff/{created.json()['id']}/resend-activation", headers=admin_headers
    )
    second = [m["token"] for m in outbox if m["to"] == email][-1]

    stale = client.post(
        "/v1/auth/activate", json={"token": first, "new_password": "valid-pass-1"}
    )
    fresh = client.post(
        "/v1/auth/activate", json={"token": second, "new_password": "valid-pass-1"}
    )

    assert second != first
    assert stale.status_code == 400
    assert fresh.status_code == 204


def test_deactivate_voids_pending_activation_when_admin_deactivates(
    client, db, admin_headers, outbox
) -> None:
    created, email = _invite(client, db, admin_headers)
    token = next(m["token"] for m in outbox if m["to"] == email)

    client.delete(f"/v1/staff/{created.json()['id']}", headers=admin_headers)
    response = client.post(
        "/v1/auth/activate", json={"token": token, "new_password": "valid-pass-1"}
    )

    assert response.status_code == 400


def _staff_headers(client, make_staff, group_name="Recepcionista"):
    user, password = make_staff(group_name)
    token = login(client, user.email, password).json()["access_token"]
    return user, password, bearer(token)


def test_mfa_setup_returns_secret_once_when_authenticated(
    client, db, make_staff
) -> None:
    user, _, headers = _staff_headers(client, make_staff)

    response = client.post("/v1/me/mfa/setup", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["otpauth_uri"].startswith("otpauth://totp/")
    assert "issuer=vet-lab" in body["otpauth_uri"]
    assert f"secret={body['secret']}" in body["otpauth_uri"]
    device = db.get(StaffMfaDevice, user.id)
    assert body["secret"].encode() not in device.secret_encrypted
    assert decrypt_secret(device.secret_encrypted) == body["secret"]
    assert device.confirmed_at is None
    db.refresh(user)
    assert user.mfa_enabled is False


def test_mfa_confirm_enables_and_returns_recovery_codes_when_code_valid(
    client, db, make_staff
) -> None:
    user, _, headers = _staff_headers(client, make_staff)
    secret = client.post("/v1/me/mfa/setup", headers=headers).json()["secret"]

    response = client.post(
        "/v1/me/mfa/confirm", headers=headers, json={"code": totp_now(secret)}
    )
    again = client.post("/v1/me/mfa/setup", headers=headers)

    assert response.status_code == 200
    codes = response.json()["recovery_codes"]
    assert len(codes) == 10
    assert len(set(codes)) == 10
    db.refresh(user)
    assert user.mfa_enabled is True
    device = db.get(StaffMfaDevice, user.id)
    db.refresh(device)
    assert device.confirmed_at is not None
    assert len(device.recovery_codes_hashes) == 10
    assert not set(codes) & set(device.recovery_codes_hashes)
    assert again.status_code == 409


def test_mfa_confirm_returns_400_when_code_wrong(client, db, make_staff) -> None:
    user, _, headers = _staff_headers(client, make_staff)
    secret = client.post("/v1/me/mfa/setup", headers=headers).json()["secret"]
    wrong = f"{(int(totp_now(secret)) + 1) % 1_000_000:06d}"

    response = client.post("/v1/me/mfa/confirm", headers=headers, json={"code": wrong})

    assert response.status_code == 400
    db.refresh(user)
    assert user.mfa_enabled is False


def test_mfa_disable_requires_totp_when_enrolled(client, db, make_staff) -> None:
    user, _, headers = _staff_headers(client, make_staff)
    secret, _ = enroll_mfa(client, headers)
    wrong = f"{(int(totp_now(secret)) + 1) % 1_000_000:06d}"

    rejected = client.request(
        "DELETE", "/v1/me/mfa", headers=headers, json={"code": wrong}
    )
    db.refresh(user)
    still_enabled = user.mfa_enabled
    accepted = client.request(
        "DELETE", "/v1/me/mfa", headers=headers, json={"code": totp_now(secret)}
    )

    assert rejected.status_code == 400
    assert still_enabled is True
    assert accepted.status_code == 204
    db.refresh(user)
    assert user.mfa_enabled is False
    db.expire_all()
    assert db.get(StaffMfaDevice, user.id) is None


def _mfa_user(client, make_staff, group_name="Recepcionista"):
    user, password, headers = _staff_headers(client, make_staff, group_name)
    secret, codes = enroll_mfa(client, headers)
    return user, password, secret, codes


def _challenge(client, mfa_token, code):
    return client.post("/v1/auth/mfa", json={"mfa_token": mfa_token, "code": code})


def test_login_returns_mfa_token_when_mfa_enabled(client, make_staff) -> None:
    user, password, _, _ = _mfa_user(client, make_staff)

    response = login(client, user.email, password)

    assert response.status_code == 200
    body = response.json()
    assert body["mfa_required"] is True
    assert body["mfa_token"]
    assert "access_token" not in body
    assert client.get("/v1/me", headers=bearer(body["mfa_token"])).status_code == 401
    assert (
        client.get("/v1/groups/", headers=bearer(body["mfa_token"])).status_code == 401
    )


def test_mfa_challenge_returns_access_token_when_code_valid(
    client, db, make_staff
) -> None:
    user, password, secret, _ = _mfa_user(client, make_staff, "Veterinário")
    mfa_token = login(client, user.email, password).json()["mfa_token"]

    response = _challenge(client, mfa_token, totp_now(secret))

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"  # noqa: S105 - token type
    claims = jwt.decode(body["access_token"], settings.JWT_SECRET, algorithms=["HS256"])
    assert claims["sub"] == str(user.id)
    assert claims["tenant_id"] == user.tenant_id
    assert set(claims["scopes"]) == {
        p.name for p in db.get(Group, user.group_id).permissions
    }
    me = client.get("/v1/me", headers=bearer(body["access_token"]))
    assert me.status_code == 200
    assert me.json()["mfa_enabled"] is True


def test_mfa_challenge_accepts_recovery_code_once_when_enrolled(
    client, make_staff
) -> None:
    user, password, _, codes = _mfa_user(client, make_staff)
    first = login(client, user.email, password).json()["mfa_token"]
    second = login(client, user.email, password).json()["mfa_token"]

    used = _challenge(client, first, codes[0])
    reused = _challenge(client, second, codes[0])

    assert used.status_code == 200
    assert "access_token" in used.json()
    assert reused.status_code == 401


def test_mfa_challenge_returns_401_when_code_wrong(client, make_staff) -> None:
    user, password, secret, _ = _mfa_user(client, make_staff)
    mfa_token = login(client, user.email, password).json()["mfa_token"]
    wrong = f"{(int(totp_now(secret)) + 1) % 1_000_000:06d}"

    response = _challenge(client, mfa_token, wrong)
    with_access = _challenge(
        client, create_access_token(user.id, user.tenant_id, [])[0], totp_now(secret)
    )

    assert response.status_code == 401
    assert "access_token" not in response.json()
    assert with_access.status_code == 401


def test_mfa_challenge_returns_429_when_failures_exceed_limit(
    client, make_staff
) -> None:
    user, password, secret, _ = _mfa_user(client, make_staff)
    mfa_token = login(client, user.email, password).json()["mfa_token"]
    wrong = f"{(int(totp_now(secret)) + 1) % 1_000_000:06d}"

    failures = [_challenge(client, mfa_token, wrong).status_code for _ in range(5)]
    blocked = _challenge(client, mfa_token, totp_now(secret))

    assert failures == [401] * 5
    assert blocked.status_code == 429
    assert "access_token" not in blocked.json()


def test_login_requires_mfa_after_reset_when_enrolled(
    client, make_staff, outbox
) -> None:
    user, _, _, _ = _mfa_user(client, make_staff)
    _forgot(client, user.email)

    reset = client.post(
        "/v1/auth/reset-password",
        json={"token": outbox[0]["token"], "new_password": "after-reset-pw"},
    )
    response = login(client, user.email, "after-reset-pw")

    assert reset.status_code == 204
    assert response.status_code == 200
    assert response.json()["mfa_required"] is True
    assert "access_token" not in response.json()


def test_admin_clear_mfa_allows_password_login(
    client, db, admin_headers, make_staff
) -> None:
    user, password, _, _ = _mfa_user(client, make_staff)

    cleared = client.delete(f"/v1/staff/{user.id}/mfa", headers=admin_headers)
    response = login(client, user.email, password)
    token = response.json()["access_token"]
    re_enroll = client.post("/v1/me/mfa/setup", headers=bearer(token))

    assert cleared.status_code == 204
    assert response.status_code == 200
    assert "mfa_token" not in response.json()
    db.expire_all()
    assert db.get(StaffMfaDevice, user.id) is not None  # pending re-enrollment
    assert db.get(StaffUser, user.id).mfa_enabled is False
    assert re_enroll.status_code == 200


def test_admin_clear_mfa_returns_403_when_missing_scope(client, make_staff) -> None:
    target, _, _, _ = _mfa_user(client, make_staff)
    _, _, headers = _staff_headers(client, make_staff, "Recepcionista")

    response = client.delete(f"/v1/staff/{target.id}/mfa", headers=headers)

    assert response.status_code == 403
    assert login(client, target.email, STAFF_PASSWORD).json()["mfa_required"] is True
