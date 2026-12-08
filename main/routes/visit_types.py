from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import VisitType, VisitTypeArea, VisitTypeStatus
from main.pagination import PageParams, page_params, paginate
from main.schemas.visit_types import (
    VisitTypeCreate,
    VisitTypePageSchema,
    VisitTypeSchema,
)

router = APIRouter()


async def visit_type_schema(session: AsyncSession, row: VisitType) -> VisitTypeSchema:
    areas = (
        await session.scalars(
            select(VisitTypeArea.area)
            .where(VisitTypeArea.visit_type_id == row.id)
            .order_by(VisitTypeArea.area)
        )
    ).all()
    status_rows = (
        await session.scalars(
            select(VisitTypeStatus)
            .where(VisitTypeStatus.visit_type_id == row.id)
            .order_by(VisitTypeStatus.id)
        )
    ).all()
    return VisitTypeSchema(
        id=row.id,
        name=row.name,
        agenda_flow=row.agenda_flow,
        attendance_model=row.attendance_model,
        areas=list(areas),
        statuses=[row.label for row in status_rows],
        status_ids=[row.id for row in status_rows],
    )


async def get_tenant_visit_type(
    session: AsyncSession, tenant_id: int, visit_type_id: int
) -> VisitType:
    row = await session.get(VisitType, visit_type_id)
    if row is None or row.tenant_id != tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Visit type not found")
    return row


@router.get("/", response_model=VisitTypePageSchema)
async def list_visit_types(
    request: Request,
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_READ),
    session: AsyncSession = Depends(get_session),
) -> VisitTypePageSchema:
    stmt = (
        select(VisitType)
        .where(VisitType.tenant_id == caller.tenant_id)
        .order_by(VisitType.id)
    )
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return VisitTypePageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[await visit_type_schema(session, row) for row in rows],
    )


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=VisitTypeSchema)
async def create_visit_type(
    body: VisitTypeCreate,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> VisitTypeSchema:
    row = VisitType(
        tenant_id=caller.tenant_id,
        name=body.name,
        agenda_flow=body.agenda_flow,
        attendance_model=body.attendance_model,
    )
    session.add(row)
    await session.flush()
    session.add_all(
        VisitTypeArea(visit_type_id=row.id, area=area) for area in body.areas
    )
    session.add_all(
        VisitTypeStatus(visit_type_id=row.id, label=label) for label in body.statuses
    )
    await session.commit()
    await session.refresh(row)
    return await visit_type_schema(session, row)


@router.get("/{visit_type_id}", response_model=VisitTypeSchema)
async def get_visit_type(
    visit_type_id: int,
    caller: CurrentStaff = require_scopes(Scopes.APPOINTMENT_READ),
    session: AsyncSession = Depends(get_session),
) -> VisitTypeSchema:
    row = await get_tenant_visit_type(session, caller.tenant_id, visit_type_id)
    return await visit_type_schema(session, row)
