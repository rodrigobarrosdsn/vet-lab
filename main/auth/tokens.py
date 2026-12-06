from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.security import hash_opaque_token, new_opaque_token
from main.models import StaffToken

PASSWORD_RESET = "password_reset"  # noqa: S105 - token purpose, not a secret
ACTIVATION = "activation"


async def invalidate_tokens(
    session: AsyncSession, staff_id: int, purposes: tuple[str, ...]
) -> None:
    await session.execute(
        update(StaffToken)
        .where(
            StaffToken.staff_id == staff_id,
            StaffToken.purpose.in_(purposes),
            StaffToken.used_at.is_(None),
        )
        .values(used_at=datetime.now(UTC))
    )


async def issue_token(
    session: AsyncSession, staff_id: int, purpose: str, lifetime: timedelta
) -> str:
    """Issue a single-use token, voiding unused ones of that purpose; returns it raw."""
    await invalidate_tokens(session, staff_id, (purpose,))
    raw, token_hash = new_opaque_token()
    session.add(
        StaffToken(
            staff_id=staff_id,
            purpose=purpose,
            token_hash=token_hash,
            expires_at=datetime.now(UTC) + lifetime,
        )
    )
    return raw


async def find_valid_token(
    session: AsyncSession, raw: str, purpose: str
) -> StaffToken | None:
    """The unused, unexpired token matching `raw`, or None for any invalid token."""
    return await session.scalar(
        select(StaffToken).where(
            StaffToken.token_hash == hash_opaque_token(raw),
            StaffToken.purpose == purpose,
            StaffToken.used_at.is_(None),
            StaffToken.expires_at > datetime.now(UTC),
        )
    )
