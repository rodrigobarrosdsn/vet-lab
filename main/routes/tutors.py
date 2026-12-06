from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import Tutor
from main.pagination import PageParams, page_params, paginate
from main.schemas.tutors import (
    TutorCreate,
    TutorPageSchema,
    TutorSchema,
    TutorUpdate,
)

router = APIRouter()

_LIKE_ESCAPE = "\\"


def _literal_contains(value: str) -> str:
    escaped = (
        value.replace(_LIKE_ESCAPE, _LIKE_ESCAPE * 2)
        .replace("%", _LIKE_ESCAPE + "%")
        .replace("_", _LIKE_ESCAPE + "_")
    )
    return f"%{escaped}%"


async def get_tenant_tutor(
    session: AsyncSession, tenant_id: int, tutor_id: int
) -> Tutor:
    tutor = await session.get(Tutor, tutor_id)
    if tutor is None or tutor.tenant_id != tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Tutor not found")
    return tutor


@router.get("/", response_model=TutorPageSchema)
async def list_tutors(
    request: Request,
    q: str | None = Query(default=None),
    include_inactive: bool = Query(default=False),
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.TUTOR_READ),
    session: AsyncSession = Depends(get_session),
) -> TutorPageSchema:
    stmt = select(Tutor).where(Tutor.tenant_id == caller.tenant_id)
    if not include_inactive:
        stmt = stmt.where(Tutor.is_active.is_(True))
    if q:
        pattern = _literal_contains(q)
        stmt = stmt.where(
            or_(
                Tutor.name.ilike(pattern, escape=_LIKE_ESCAPE),
                Tutor.phone.ilike(pattern, escape=_LIKE_ESCAPE),
            )
        )
    stmt = stmt.order_by(Tutor.id.desc())
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return TutorPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[TutorSchema.model_validate(row) for row in rows],
    )


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=TutorSchema)
async def create_tutor(
    body: TutorCreate,
    caller: CurrentStaff = require_scopes(Scopes.TUTOR_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> TutorSchema:
    tutor = Tutor(
        tenant_id=caller.tenant_id,
        name=body.name,
        phone=body.phone,
        email=body.email,
        notes=body.notes,
        is_active=True,
    )
    session.add(tutor)
    await session.commit()
    await session.refresh(tutor)
    return TutorSchema.model_validate(tutor)


@router.get("/{tutor_id}", response_model=TutorSchema)
async def get_tutor(
    tutor_id: int,
    caller: CurrentStaff = require_scopes(Scopes.TUTOR_READ),
    session: AsyncSession = Depends(get_session),
) -> TutorSchema:
    return TutorSchema.model_validate(
        await get_tenant_tutor(session, caller.tenant_id, tutor_id)
    )


@router.patch("/{tutor_id}", response_model=TutorSchema)
async def update_tutor(
    tutor_id: int,
    body: TutorUpdate,
    caller: CurrentStaff = require_scopes(Scopes.TUTOR_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> TutorSchema:
    tutor = await get_tenant_tutor(session, caller.tenant_id, tutor_id)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(tutor, field, value)
    await session.commit()
    await session.refresh(tutor)
    return TutorSchema.model_validate(tutor)


@router.delete("/{tutor_id}", response_model=TutorSchema)
async def deactivate_tutor(
    tutor_id: int,
    caller: CurrentStaff = require_scopes(Scopes.TUTOR_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> TutorSchema:
    tutor = await get_tenant_tutor(session, caller.tenant_id, tutor_id)
    tutor.is_active = False
    await session.commit()
    await session.refresh(tutor)
    return TutorSchema.model_validate(tutor)


@router.patch("/{tutor_id}/activate", response_model=TutorSchema)
async def activate_tutor(
    tutor_id: int,
    caller: CurrentStaff = require_scopes(Scopes.TUTOR_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> TutorSchema:
    tutor = await get_tenant_tutor(session, caller.tenant_id, tutor_id)
    tutor.is_active = True
    await session.commit()
    await session.refresh(tutor)
    return TutorSchema.model_validate(tutor)
