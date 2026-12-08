from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import AgendaSetting, AgendaSettingDay, AgendaSettingUser, StaffUser
from main.pagination import PageParams, page_params, paginate
from main.schemas.agenda import (
    AgendaSettingCreate,
    AgendaSettingDaySchema,
    AgendaSettingPageSchema,
    AgendaSettingSchema,
)

router = APIRouter()


async def setting_schema(
    session: AsyncSession, row: AgendaSetting
) -> AgendaSettingSchema:
    days = (
        await session.scalars(
            select(AgendaSettingDay)
            .where(AgendaSettingDay.agenda_setting_id == row.id)
            .order_by(AgendaSettingDay.id)
        )
    ).all()
    user_ids = (
        await session.scalars(
            select(AgendaSettingUser.staff_user_id)
            .where(AgendaSettingUser.agenda_setting_id == row.id)
            .order_by(AgendaSettingUser.staff_user_id)
        )
    ).all()
    return AgendaSettingSchema(
        id=row.id,
        description=row.description,
        recurring_block=row.recurring_block,
        interval=row.interval,
        days=[
            AgendaSettingDaySchema(
                day_label=day.day_label,
                start_time=day.start_time,
                end_time=day.end_time,
            )
            for day in days
        ],
        user_ids=list(user_ids),
    )


@router.get("/", response_model=AgendaSettingPageSchema)
async def list_agenda_settings(
    request: Request,
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_READ),
    session: AsyncSession = Depends(get_session),
) -> AgendaSettingPageSchema:
    stmt = (
        select(AgendaSetting)
        .where(AgendaSetting.tenant_id == caller.tenant_id)
        .order_by(AgendaSetting.id)
    )
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return AgendaSettingPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[await setting_schema(session, row) for row in rows],
    )


@router.post(
    "/", status_code=status.HTTP_201_CREATED, response_model=AgendaSettingSchema
)
async def create_agenda_setting(
    body: AgendaSettingCreate,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> AgendaSettingSchema:
    for user_id in body.user_ids:
        staff = await session.get(StaffUser, user_id)
        if staff is None or staff.tenant_id != caller.tenant_id:
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="user is not staff in the tenant",
            )
    row = AgendaSetting(
        tenant_id=caller.tenant_id,
        description=body.description,
        recurring_block=body.recurring_block,
        interval=body.interval,
    )
    session.add(row)
    await session.flush()
    session.add_all(
        AgendaSettingDay(
            agenda_setting_id=row.id,
            day_label=day.day_label,
            start_time=day.start_time,
            end_time=day.end_time,
        )
        for day in body.days
    )
    session.add_all(
        AgendaSettingUser(agenda_setting_id=row.id, staff_user_id=user_id)
        for user_id in body.user_ids
    )
    await session.commit()
    await session.refresh(row)
    return await setting_schema(session, row)
