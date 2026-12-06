from datetime import timedelta

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth import mail
from main.auth.ratelimit import RateLimiter
from main.auth.security import hash_password
from main.auth.tokens import (
    ACTIVATION,
    PASSWORD_RESET,
    find_valid_token,
    invalidate_tokens,
    issue_token,
)
from main.config import settings
from main.db import get_session
from main.models import StaffUser
from main.routes.auth import find_staff_by_email
from main.schemas.auth_password import (
    ForgotPasswordRequestSchema,
    MessageResponseSchema,
    SetPasswordRequestSchema,
)

router = APIRouter()

MIN_PASSWORD_LENGTH = 8
FORGOT_RESPONSE = "If the account exists, a reset link was sent."
INVALID_TOKEN = "Invalid or expired token"  # noqa: S105 - error message

forgot_limiter = RateLimiter(limit=3, window=15 * 60)


def ensure_password_policy(password: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            detail=f"Password must have at least {MIN_PASSWORD_LENGTH} characters",
        )


async def set_password_with_token(
    session: AsyncSession, body: SetPasswordRequestSchema, purpose: str
) -> StaffUser:
    """Consume a valid token, set the password and void every outstanding token."""
    ensure_password_policy(body.new_password)
    token = await find_valid_token(session, body.token, purpose)
    staff = await session.get(StaffUser, token.staff_id) if token else None
    if staff is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=INVALID_TOKEN)
    staff.password_hash = hash_password(body.new_password)
    await invalidate_tokens(session, staff.id, (PASSWORD_RESET, ACTIVATION))
    return staff


@router.post("/forgot-password", response_model=MessageResponseSchema)
async def forgot_password(
    body: ForgotPasswordRequestSchema,
    background: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
) -> MessageResponseSchema:
    key = f"{body.tenant_slug}:{body.email.strip().lower()}"
    if forgot_limiter.blocked(key):
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS, detail="Too many requests"
        )
    forgot_limiter.hit(key)
    staff = await find_staff_by_email(session, body.tenant_slug, body.email)
    if staff is not None and staff.is_active:
        raw = await issue_token(
            session,
            staff.id,
            PASSWORD_RESET,
            timedelta(minutes=settings.RESET_TOKEN_EXPIRE_MINUTES),
        )
        await session.commit()
        # Sent after the response, so its duration does not reveal the account exists.
        background.add_task(mail.send_password_reset_email, staff.email, raw)
    return MessageResponseSchema(detail=FORGOT_RESPONSE)


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
async def reset_password(
    body: SetPasswordRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> Response:
    staff = await set_password_with_token(session, body, PASSWORD_RESET)
    if not staff.is_active:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=INVALID_TOKEN)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
