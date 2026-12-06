from datetime import UTC, datetime, timedelta

import jwt
import pytest

from main.auth.security import (
    ACCESS,
    MFA_CHALLENGE,
    create_access_token,
    create_mfa_token,
    decode_token,
    hash_opaque_token,
    hash_password,
    new_opaque_token,
    verify_password,
)
from main.config import settings

PLAINTEXT = "s3cret-pass"


def test_hash_password_never_equals_plaintext_when_hashed() -> None:
    password_hash = hash_password(PLAINTEXT)

    assert password_hash != PLAINTEXT
    assert PLAINTEXT not in password_hash
    assert password_hash.startswith("$argon2id$")
    assert verify_password(PLAINTEXT, password_hash) is True


def test_verify_password_returns_false_when_password_wrong() -> None:
    password_hash = hash_password(PLAINTEXT)

    assert verify_password("wrong-pass", password_hash) is False
    assert verify_password(PLAINTEXT, None) is False


def test_access_token_carries_claims_when_issued() -> None:
    token, expires_in = create_access_token(7, 3, ["staff:read", "role:manage"])
    claims = decode_token(token, ACCESS)

    assert claims["sub"] == "7"
    assert claims["tenant_id"] == 3
    assert claims["scopes"] == ["staff:read", "role:manage"]
    assert claims["exp"] - claims["iat"] == 8 * 3600
    assert expires_in == 8 * 3600
    assert claims["jti"]


def test_decode_token_rejects_mfa_token_when_access_expected() -> None:
    mfa_token = create_mfa_token(7, 3)

    with pytest.raises(jwt.InvalidTokenError):
        decode_token(mfa_token, ACCESS)
    assert "scopes" not in decode_token(mfa_token, MFA_CHALLENGE)


def test_decode_token_rejects_access_token_when_mfa_expected() -> None:
    token, _ = create_access_token(7, 3, [])

    with pytest.raises(jwt.InvalidTokenError):
        decode_token(token, MFA_CHALLENGE)


def test_decode_token_raises_when_expired() -> None:
    past = datetime.now(UTC) - timedelta(hours=9)
    expired = jwt.encode(
        {"sub": "7", "typ": ACCESS, "iat": past, "exp": past + timedelta(hours=8)},
        settings.JWT_SECRET,
        algorithm="HS256",
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        decode_token(expired, ACCESS)


def test_decode_token_raises_when_signed_with_other_secret() -> None:
    forged = jwt.encode(
        {"sub": "7", "typ": ACCESS, "iat": 0, "exp": 9999999999},
        "not-the-secret",
        algorithm="HS256",
    )

    with pytest.raises(jwt.InvalidSignatureError):
        decode_token(forged, ACCESS)


def test_opaque_token_stores_only_hash_when_created() -> None:
    raw, stored = new_opaque_token()

    assert raw != stored
    assert stored == hash_opaque_token(raw)
    assert len(raw) >= 43
