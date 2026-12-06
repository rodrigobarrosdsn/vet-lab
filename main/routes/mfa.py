from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth import totp
from main.auth.deps import CurrentStaff, require_scopes
from main.db import get_session
from main.models import StaffMfaDevice
from main.routes.auth import load_current_user
from main.schemas.mfa import (
    MfaCodeRequestSchema,
    MfaConfirmResponseSchema,
    MfaSetupResponseSchema,
)

router = APIRouter()

INVALID_CODE = "Invalid code"


@router.post("/setup", response_model=MfaSetupResponseSchema)
async def setup_mfa(
    caller: CurrentStaff = require_scopes(),
    session: AsyncSession = Depends(get_session),
) -> MfaSetupResponseSchema:
    staff = await load_current_user(session, caller)
    if staff.mfa_enabled:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="MFA already enabled")
    secret = totp.new_secret()
    device = await session.get(StaffMfaDevice, staff.id)
    if device is None:
        device = StaffMfaDevice(staff_id=staff.id, secret_encrypted=b"")
        session.add(device)
    device.secret_encrypted = totp.encrypt_secret(secret)
    device.confirmed_at = None
    device.recovery_codes_hashes = []
    await session.commit()
    return MfaSetupResponseSchema(
        secret=secret, otpauth_uri=totp.provisioning_uri(secret, staff.email)
    )


@router.post("/confirm", response_model=MfaConfirmResponseSchema)
async def confirm_mfa(
    body: MfaCodeRequestSchema,
    caller: CurrentStaff = require_scopes(),
    session: AsyncSession = Depends(get_session),
) -> MfaConfirmResponseSchema:
    staff = await load_current_user(session, caller)
    device = await session.get(StaffMfaDevice, staff.id)
    if device is None or device.confirmed_at is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="No pending MFA setup")
    if not totp.verify_code(device, body.code):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=INVALID_CODE)
    codes, hashes = totp.new_recovery_codes()
    device.recovery_codes_hashes = hashes
    device.confirmed_at = datetime.now(UTC)
    staff.mfa_enabled = True
    await session.commit()
    return MfaConfirmResponseSchema(recovery_codes=codes)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def disable_mfa(
    body: MfaCodeRequestSchema,
    caller: CurrentStaff = require_scopes(),
    session: AsyncSession = Depends(get_session),
) -> Response:
    staff = await load_current_user(session, caller)
    device = await session.get(StaffMfaDevice, staff.id)
    if not staff.mfa_enabled or device is None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="MFA not enabled")
    if not totp.verify_code(device, body.code):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail=INVALID_CODE)
    await session.delete(device)
    staff.mfa_enabled = False
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
