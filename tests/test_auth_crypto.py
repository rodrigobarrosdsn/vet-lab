import asyncio
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from main.auth import mail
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


class _FakeSmtp:
    sent: list = []

    def __init__(self, host, port, timeout):
        self.address = (host, port)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def send_message(self, message):
        self.sent.append((self.address, message))


class _DownSmtp:
    def __init__(self, host, port, timeout):
        raise ConnectionRefusedError("smtp down")


def test_send_mail_delivers_via_smtp_settings_when_server_up(monkeypatch) -> None:
    _FakeSmtp.sent = []
    monkeypatch.setattr(mail.smtplib, "SMTP", _FakeSmtp)

    delivered = asyncio.run(
        mail.send_password_reset_email("ana@example.com", "tok-123")
    )

    assert delivered is True
    (address, message) = _FakeSmtp.sent[0]
    assert address == (settings.SMTP_HOST, settings.SMTP_PORT)
    assert message["To"] == "ana@example.com"
    assert message["From"] == settings.SMTP_FROM
    assert f"{settings.APP_PUBLIC_URL}/reset-password?token=tok-123" in (
        message.get_content()
    )


def test_send_activation_email_links_activate_page_when_sent(monkeypatch) -> None:
    _FakeSmtp.sent = []
    monkeypatch.setattr(mail.smtplib, "SMTP", _FakeSmtp)

    asyncio.run(mail.send_activation_email("bia@example.com", "Bia", "tok-9"))

    (_, message) = _FakeSmtp.sent[0]
    assert message["To"] == "bia@example.com"
    assert f"{settings.APP_PUBLIC_URL}/activate?token=tok-9" in message.get_content()


def test_send_mail_returns_false_when_smtp_down(monkeypatch, caplog) -> None:
    monkeypatch.setattr(mail.smtplib, "SMTP", _DownSmtp)

    delivered = asyncio.run(mail.send_mail("x@example.com", "Subject", "Body"))

    assert delivered is False
    assert "Mail delivery failed" in caplog.text
