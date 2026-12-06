from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from main.db import get_session
from main.models import Appointment
from main.schemas.appointments import (
    AppointmentRequestSchema,
    AppointmentResponseSchema,
)

router = APIRouter()


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=AppointmentResponseSchema,
)
async def create_appointment(
    body: AppointmentRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> AppointmentResponseSchema:
    # TODO (topic 3): today, two bookings for the same vet and an overlapping time
    # slot both succeed. Make the database refuse the overlap, then turn that
    # refusal into HTTP 409.
    appointment = Appointment(
        vet_id=body.vet_id,
        pet_id=body.pet_id,
        starts_at=body.starts_at,
        ends_at=body.ends_at,
    )
    session.add(appointment)
    await session.commit()
    await session.refresh(appointment)
    return AppointmentResponseSchema(
        id=appointment.id,
        vet_id=appointment.vet_id,
        pet_id=appointment.pet_id,
        starts_at=appointment.starts_at,
        ends_at=appointment.ends_at,
    )


@router.get("", response_model=list[AppointmentResponseSchema])
async def list_appointments(
    vet_id: int,
    session: AsyncSession = Depends(get_session),
) -> list[AppointmentResponseSchema]:
    result = await session.scalars(
        select(Appointment)
        .where(Appointment.vet_id == vet_id)
        .order_by(Appointment.starts_at)
    )
    return [
        AppointmentResponseSchema(
            id=row.id,
            vet_id=row.vet_id,
            pet_id=row.pet_id,
            starts_at=row.starts_at,
            ends_at=row.ends_at,
        )
        for row in result.all()
    ]
