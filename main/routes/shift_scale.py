from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import ShiftMonthConfirmation
from main.schemas.agenda import ShiftScaleSchema

router = APIRouter()


def checked_month(month: int) -> None:
    if month < 1 or month > 12:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="month must be from 1 to 12",
        )


def scale_schema(
    year: int, month: int, row: ShiftMonthConfirmation | None
) -> ShiftScaleSchema:
    return ShiftScaleSchema(
        year=year,
        month=month,
        confirmed=row is not None,
        confirmed_at=row.confirmed_at if row is not None else None,
    )


@router.get("/{year}/{month}", response_model=ShiftScaleSchema)
async def get_shift_scale(
    year: int,
    month: int,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_READ),
    session: AsyncSession = Depends(get_session),
) -> ShiftScaleSchema:
    checked_month(month)
    row = await session.get(ShiftMonthConfirmation, (caller.tenant_id, year, month))
    return scale_schema(year, month, row)


@router.post("/{year}/{month}/confirmation", response_model=ShiftScaleSchema)
async def confirm_shift_scale(
    year: int,
    month: int,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> ShiftScaleSchema:
    checked_month(month)
    key = (caller.tenant_id, year, month)
    row = await session.get(ShiftMonthConfirmation, key)
    now = datetime.now(UTC)
    if row is None:
        row = ShiftMonthConfirmation(
            tenant_id=caller.tenant_id,
            year=year,
            month=month,
            confirmed_at=now,
            staff_user_id=caller.id,
        )
        session.add(row)
    else:
        row.confirmed_at = now
        row.staff_user_id = caller.id
    await session.commit()
    await session.refresh(row)
    return scale_schema(year, month, row)
