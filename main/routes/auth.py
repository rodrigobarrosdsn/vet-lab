from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, require_scopes
from main.auth.security import (
    create_access_token,
    create_mfa_token,
    hash_password,
    verify_password,
)
from main.db import get_session
from main.models import StaffUser, Tenant
from main.schemas.auth import (
    GroupRefSchema,
    LoginRequestSchema,
    LoginResponseSchema,
    MeResponseSchema,
    ScopesResponseSchema,
)

router = APIRouter()

INVALID_CREDENTIALS = "Invalid credentials"
# Verified when the email is unknown, so both failures cost one Argon2 verification.
_DUMMY_HASH = hash_password("not-a-real-password")


def staff_scopes(staff: StaffUser) -> list[str]:
    return sorted(p.name for p in staff.group.permissions)


def issue_access_token(staff: StaffUser) -> LoginResponseSchema:
    token, expires_in = create_access_token(
        staff.id, staff.tenant_id, staff_scopes(staff)
    )
    return LoginResponseSchema(
        access_token=token,
        token_type="bearer",  # noqa: S106 - OAuth2 token type, not a secret
        expires_in=expires_in,
    )


async def find_staff_by_email(
    session: AsyncSession, tenant_slug: str, email: str
) -> StaffUser | None:
    return await session.scalar(
        select(StaffUser)
        .join(Tenant, Tenant.id == StaffUser.tenant_id)
        .where(Tenant.slug == tenant_slug, StaffUser.email == email.strip().lower())
    )


@router.post(
    "/auth/login",
    response_model=LoginResponseSchema,
    response_model_exclude_none=True,
)
async def login(
    body: LoginRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> LoginResponseSchema:
    staff = await find_staff_by_email(session, body.tenant_slug, body.email)
    password_ok = verify_password(
        body.password, staff.password_hash if staff else _DUMMY_HASH
    )
    if staff is None or not password_ok or not staff.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail=INVALID_CREDENTIALS)
    if staff.mfa_enabled:
        return LoginResponseSchema(
            mfa_required=True, mfa_token=create_mfa_token(staff.id, staff.tenant_id)
        )
    return issue_access_token(staff)


async def load_current_user(session: AsyncSession, caller: CurrentStaff) -> StaffUser:
    staff = await session.get(StaffUser, caller.id)
    if staff is None or staff.tenant_id != caller.tenant_id or not staff.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    return staff


@router.get("/me", response_model=MeResponseSchema)
async def me(
    caller: CurrentStaff = require_scopes(),
    session: AsyncSession = Depends(get_session),
) -> MeResponseSchema:
    staff = await load_current_user(session, caller)
    return MeResponseSchema(
        id=staff.id,
        tenant_id=staff.tenant_id,
        email=staff.email,
        name=staff.name,
        group=GroupRefSchema(id=staff.group.id, name=staff.group.name),
        mfa_enabled=staff.mfa_enabled,
        scopes=sorted(caller.scopes),
    )


@router.get("/me/scopes", response_model=ScopesResponseSchema)
async def me_scopes(caller: CurrentStaff = require_scopes()) -> ScopesResponseSchema:
    return ScopesResponseSchema(scopes=sorted(caller.scopes))
