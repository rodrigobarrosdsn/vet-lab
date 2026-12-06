import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from main.config import settings

ALGORITHM = "HS256"
ACCESS = "access"
MFA_CHALLENGE = "mfa"

_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    if not password_hash:
        return False
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def _encode(claims: dict[str, Any], lifetime: timedelta) -> str:
    now = datetime.now(UTC)
    payload = {**claims, "iat": now, "exp": now + lifetime, "jti": str(uuid.uuid4())}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITHM)


def create_access_token(
    staff_id: int, tenant_id: int, scopes: list[str]
) -> tuple[str, int]:
    """Access JWT and its lifetime in seconds."""
    lifetime = timedelta(hours=settings.JWT_EXPIRE_HOURS)
    token = _encode(
        {"sub": str(staff_id), "tenant_id": tenant_id, "scopes": scopes, "typ": ACCESS},
        lifetime,
    )
    return token, int(lifetime.total_seconds())


def create_mfa_token(staff_id: int, tenant_id: int) -> str:
    """Short-lived token proving the password step; never accepted as access."""
    return _encode(
        {"sub": str(staff_id), "tenant_id": tenant_id, "typ": MFA_CHALLENGE},
        timedelta(minutes=settings.MFA_TOKEN_EXPIRE_MINUTES),
    )


def decode_token(token: str, expected_type: str) -> dict[str, Any]:
    """Claims of a valid token of `expected_type`; raises jwt.InvalidTokenError."""
    claims = jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[ALGORITHM],
        options={"require": ["exp", "iat", "sub", "typ"]},
    )
    if claims["typ"] != expected_type:
        raise jwt.InvalidTokenError("unexpected token type")
    return claims


def new_opaque_token() -> tuple[str, str]:
    """Random single-use token for email links, and the hash stored in the database."""
    raw = secrets.token_urlsafe(32)
    return raw, hash_opaque_token(raw)


def hash_opaque_token(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()
