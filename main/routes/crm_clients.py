from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.crm import clock
from main.crm.lifecycle import FORMULA_LESS, LABELS, ranged_band
from main.db import get_session
from main.models import AgendaAppointment, Origin, Pet, Tutor
from main.pagination import PageParams, page_params, paginate
from main.routes.crm_origins import client_schema
from main.schemas.crm import CrmClientPageSchema

router = APIRouter()


def empty_page() -> CrmClientPageSchema:
    return CrmClientPageSchema(count=0, next=None, previous=None, results=[])


@router.get("/lifecycle-labels")
async def list_lifecycle_labels(
    caller: CurrentStaff = require_scopes(Scopes.CRM_READ),
) -> list[str]:
    del caller
    return list(LABELS)


@router.get("/clients/", response_model=CrmClientPageSchema)
async def list_clients(
    request: Request,
    lifecycle: str = Query(),
    origin_id: int | None = None,
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.CRM_READ),
    session: AsyncSession = Depends(get_session),
) -> CrmClientPageSchema:
    if lifecycle in FORMULA_LESS:
        return empty_page()
    if lifecycle not in LABELS:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY, detail="unknown lifecycle"
        )
    stmt = select(Tutor).where(Tutor.tenant_id == caller.tenant_id)
    if origin_id is not None:
        stmt = stmt.where(Tutor.origin_id == origin_id)
    if lifecycle == "archived":
        stmt = stmt.where(Tutor.is_archived.is_(True))
    else:
        last_visit = (
            select(
                Pet.tutor_id.label("tutor_id"),
                func.max(AgendaAppointment.appointment_date).label("visit"),
            )
            .join(AgendaAppointment, AgendaAppointment.pet_id == Pet.id)
            .where(
                AgendaAppointment.tenant_id == caller.tenant_id,
                AgendaAppointment.schedule_set == "done",
                AgendaAppointment.deleted_at.is_(None),
            )
            .group_by(Pet.tutor_id)
            .subquery()
        )
        older, newer = ranged_band(lifecycle, clock.today())
        stmt = stmt.join(last_visit, last_visit.c.tutor_id == Tutor.id).where(
            Tutor.is_archived.is_(False)
        )
        if older is not None:
            stmt = stmt.where(last_visit.c.visit <= older)
        if newer is not None:
            stmt = stmt.where(last_visit.c.visit > newer)
    stmt = stmt.order_by(Tutor.id)
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    origin_ids = [row.origin_id for row in rows if row.origin_id is not None]
    names: dict[int, str] = {}
    if origin_ids:
        pairs = (
            await session.execute(
                select(Origin.id, Origin.name).where(Origin.id.in_(origin_ids))
            )
        ).all()
        names = {origin_id: name for origin_id, name in pairs}
    return CrmClientPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[client_schema(row, names.get(row.origin_id)) for row in rows],
    )
