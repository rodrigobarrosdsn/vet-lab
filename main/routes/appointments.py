from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from main.db import get_session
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
    result = await session.execute(
        text(
            """
            insert into appointments (vet_id, pet_id, starts_at, ends_at)
            values (:vet_id, :pet_id, :starts_at, :ends_at)
            returning id
            """
        ),
        body.model_dump(),
    )
    row = result.one()
    await session.commit()
    return AppointmentResponseSchema(id=row.id, **body.model_dump())


@router.get("", response_model=list[AppointmentResponseSchema])
async def list_appointments(
    vet_id: int,
    session: AsyncSession = Depends(get_session),
) -> list[AppointmentResponseSchema]:
    result = await session.execute(
        text(
            """
            select id, vet_id, pet_id, starts_at, ends_at
            from appointments
            where vet_id = :vet_id
            order by starts_at
            """
        ),
        {"vet_id": vet_id},
    )
    return [AppointmentResponseSchema(**row) for row in result.mappings()]
