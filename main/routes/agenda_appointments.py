from datetime import UTC, date, datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from main.agenda.packages import active_packages_for
from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import (
    AgendaAppointment,
    Pet,
    StaffUser,
    Tutor,
    VisitType,
    VisitTypeStatus,
)
from main.pagination import PageParams, page_params, paginate
from main.schemas.agenda import (
    AppointmentPageSchema,
    AppointmentSchema,
    AppointmentWrite,
)

router = APIRouter()


def _reject(detail: str) -> None:
    raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, detail=detail)


async def resolve_client(
    session: AsyncSession, tenant_id: int, body: AppointmentWrite
) -> Tutor:
    if body.client_name is not None:
        rows = (
            await session.scalars(
                select(Tutor).where(
                    Tutor.tenant_id == tenant_id,
                    func.lower(Tutor.name) == body.client_name.lower(),
                )
            )
        ).all()
        if len(rows) != 1:
            _reject("client name must match one client")
        return rows[0]
    pets = (
        await session.scalars(
            select(Pet).where(
                Pet.tenant_id == tenant_id,
                Pet.chart_number == body.chart_number,
            )
        )
    ).all()
    tutor_ids = {pet.tutor_id for pet in pets}
    if len(tutor_ids) != 1:
        _reject("chart number must match one client")
    tutor = await session.get(Tutor, tutor_ids.pop())
    if tutor is None or tutor.tenant_id != tenant_id:
        _reject("chart number must match one client")
    return tutor


async def checked_booking(
    session: AsyncSession, tenant_id: int, body: AppointmentWrite
) -> tuple[Tutor, Pet, VisitTypeStatus]:
    visit_type = await session.get(VisitType, body.visit_type_id)
    if visit_type is None or visit_type.tenant_id != tenant_id:
        _reject("visit type is required")
    statuses = (
        await session.scalars(
            select(VisitTypeStatus).where(
                VisitTypeStatus.visit_type_id == visit_type.id
            )
        )
    ).all()
    if not statuses:
        _reject("visit type has no status configured")
    status_row = next(
        (row for row in statuses if row.id == body.visit_type_status_id), None
    )
    if status_row is None:
        _reject("status is not configured on the visit type")
    professional = await session.get(StaffUser, body.professional_id)
    if professional is None or professional.tenant_id != tenant_id:
        _reject("professional is not staff in the tenant")
    tutor = await resolve_client(session, tenant_id, body)
    animal = await session.get(Pet, body.animal_id)
    if animal is None or animal.tenant_id != tenant_id or animal.tutor_id != tutor.id:
        _reject("animal is not linked to the client")
    return tutor, animal, status_row


async def appointment_schema(
    session: AsyncSession, row: AgendaAppointment
) -> AppointmentSchema:
    tutor = await session.get(Tutor, row.tutor_id)
    animal = await session.get(Pet, row.pet_id)
    packages = await active_packages_for(session, row.tenant_id, row.tutor_id)
    return AppointmentSchema(
        id=row.id,
        visit_type_id=row.visit_type_id,
        visit_type_status_id=row.visit_type_status_id,
        professional_id=row.professional_id,
        client_id=row.tutor_id,
        animal_id=row.pet_id,
        appointment_date=row.appointment_date,
        start_time=row.start_time,
        duration_minutes=row.duration_minutes,
        recurring=row.recurring,
        schedule_set="done" if row.schedule_set == "done" else "upcoming",
        client_phone=tutor.phone if tutor is not None else "",
        animal_breed=animal.breed if animal is not None else None,
        active_packages=packages,
    )


def new_appointment(
    tenant_id: int, body: AppointmentWrite, tutor: Tutor, animal: Pet
) -> AgendaAppointment:
    return AgendaAppointment(
        tenant_id=tenant_id,
        visit_type_id=body.visit_type_id,
        visit_type_status_id=body.visit_type_status_id,
        professional_id=body.professional_id,
        tutor_id=tutor.id,
        pet_id=animal.id,
        appointment_date=body.appointment_date,
        start_time=body.start_time,
        duration_minutes=body.duration_minutes,
        recurring=body.recurring,
        schedule_set=body.schedule_set,
    )


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=AppointmentSchema)
async def create_appointment(
    body: AppointmentWrite,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> AppointmentSchema:
    tutor, animal, _status_row = await checked_booking(session, caller.tenant_id, body)
    row = new_appointment(caller.tenant_id, body, tutor, animal)
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return await appointment_schema(session, row)


def span_bounds(span: str, on: date) -> tuple[date, date]:
    if span == "day":
        return on, on
    if span == "week":
        start = on - timedelta(days=on.weekday())
        return start, start + timedelta(days=6)
    start = on.replace(day=1)
    if on.month == 12:
        following = date(on.year + 1, 1, 1)
    else:
        following = date(on.year, on.month + 1, 1)
    return start, following - timedelta(days=1)


@router.get("/", response_model=AppointmentPageSchema)
async def list_appointments(
    request: Request,
    span: Literal["day", "week", "month"] = Query(),
    on: date = Query(),
    schedule_set: Literal["upcoming", "done"] = Query(alias="set"),
    view: Literal["summary", "full"] = Query(),
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_READ),
    session: AsyncSession = Depends(get_session),
) -> AppointmentPageSchema:
    del view
    start, end = span_bounds(span, on)
    stmt = (
        select(AgendaAppointment)
        .where(
            AgendaAppointment.tenant_id == caller.tenant_id,
            AgendaAppointment.deleted_at.is_(None),
            AgendaAppointment.schedule_set == schedule_set,
            AgendaAppointment.appointment_date >= start,
            AgendaAppointment.appointment_date <= end,
        )
        .order_by(
            AgendaAppointment.appointment_date,
            AgendaAppointment.start_time,
            AgendaAppointment.id,
        )
    )
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return AppointmentPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[await appointment_schema(session, row) for row in rows],
    )


async def visible_appointment(
    session: AsyncSession, tenant_id: int, appointment_id: int
) -> AgendaAppointment:
    row = await session.get(AgendaAppointment, appointment_id)
    if row is None or row.tenant_id != tenant_id or row.deleted_at is not None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Appointment not found")
    return row


@router.get("/{appointment_id}", response_model=AppointmentSchema)
async def get_appointment(
    appointment_id: int,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_READ),
    session: AsyncSession = Depends(get_session),
) -> AppointmentSchema:
    row = await visible_appointment(session, caller.tenant_id, appointment_id)
    return await appointment_schema(session, row)


@router.put("/{appointment_id}", response_model=AppointmentSchema)
async def update_appointment(
    appointment_id: int,
    body: AppointmentWrite,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> AppointmentSchema:
    row = await visible_appointment(session, caller.tenant_id, appointment_id)
    tutor, animal, _status_row = await checked_booking(session, caller.tenant_id, body)
    row.visit_type_id = body.visit_type_id
    row.visit_type_status_id = body.visit_type_status_id
    row.professional_id = body.professional_id
    row.tutor_id = tutor.id
    row.pet_id = animal.id
    row.appointment_date = body.appointment_date
    row.start_time = body.start_time
    row.duration_minutes = body.duration_minutes
    row.recurring = body.recurring
    row.schedule_set = body.schedule_set
    await session.commit()
    await session.refresh(row)
    return await appointment_schema(session, row)


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_appointment(
    appointment_id: int,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> None:
    row = await visible_appointment(session, caller.tenant_id, appointment_id)
    row.deleted_at = datetime.now(UTC)
    await session.commit()
