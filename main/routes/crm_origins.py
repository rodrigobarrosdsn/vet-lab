from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import Origin, Tutor
from main.pagination import PageParams, page_params, paginate
from main.schemas.crm import (
    ClientOriginAssign,
    CrmClientSchema,
    OriginCreate,
    OriginPageSchema,
    OriginSchema,
    OriginUpdate,
)

router = APIRouter()


async def tenant_origin(
    session: AsyncSession, tenant_id: int, origin_id: int
) -> Origin:
    row = await session.get(Origin, origin_id)
    if row is None or row.tenant_id != tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Origin not found")
    return row


async def duplicate_name(
    session: AsyncSession, tenant_id: int, name: str, origin_id: int | None = None
) -> bool:
    stmt = select(Origin.id).where(
        Origin.tenant_id == tenant_id,
        func.lower(Origin.name) == name.lower(),
    )
    if origin_id is not None:
        stmt = stmt.where(Origin.id != origin_id)
    return await session.scalar(stmt) is not None


def client_schema(tutor: Tutor, origin_name: str | None) -> CrmClientSchema:
    return CrmClientSchema(
        id=tutor.id,
        name=tutor.name,
        phone=tutor.phone,
        origin_id=tutor.origin_id,
        origin_name=origin_name,
        is_archived=tutor.is_archived,
    )


@router.get("/origins/", response_model=OriginPageSchema)
async def list_origins(
    request: Request,
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.CRM_READ),
    session: AsyncSession = Depends(get_session),
) -> OriginPageSchema:
    stmt = (
        select(Origin).where(Origin.tenant_id == caller.tenant_id).order_by(Origin.id)
    )
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return OriginPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[OriginSchema(id=row.id, name=row.name) for row in rows],
    )


@router.post(
    "/origins/", status_code=status.HTTP_201_CREATED, response_model=OriginSchema
)
async def create_origin(
    body: OriginCreate,
    caller: CurrentStaff = require_scopes(Scopes.CRM_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> OriginSchema:
    if await duplicate_name(session, caller.tenant_id, body.name):
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail="origin name already exists"
        )
    row = Origin(tenant_id=caller.tenant_id, name=body.name)
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return OriginSchema(id=row.id, name=row.name)


@router.patch("/origins/{origin_id}", response_model=OriginSchema)
async def rename_origin(
    origin_id: int,
    body: OriginUpdate,
    caller: CurrentStaff = require_scopes(Scopes.CRM_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> OriginSchema:
    row = await tenant_origin(session, caller.tenant_id, origin_id)
    if await duplicate_name(session, caller.tenant_id, body.name, row.id):
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail="origin name already exists"
        )
    row.name = body.name
    await session.commit()
    await session.refresh(row)
    return OriginSchema(id=row.id, name=row.name)


@router.delete("/origins/{origin_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_origin(
    origin_id: int,
    caller: CurrentStaff = require_scopes(Scopes.CRM_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> None:
    row = await tenant_origin(session, caller.tenant_id, origin_id)
    in_use = await session.scalar(select(Tutor.id).where(Tutor.origin_id == row.id))
    if in_use is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="origin is in use")
    await session.delete(row)
    await session.commit()


@router.put("/clients/{tutor_id}/origin", response_model=CrmClientSchema)
async def assign_origin(
    tutor_id: int,
    body: ClientOriginAssign,
    caller: CurrentStaff = require_scopes(Scopes.CRM_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> CrmClientSchema:
    tutor = await session.get(Tutor, tutor_id)
    if tutor is None or tutor.tenant_id != caller.tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Tutor not found")
    origin = await tenant_origin(session, caller.tenant_id, body.origin_id)
    tutor.origin_id = origin.id
    await session.commit()
    await session.refresh(tutor)
    return client_schema(tutor, origin.name)
