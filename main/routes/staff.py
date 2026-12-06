from datetime import timedelta

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth import mail
from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.auth.guards import ensure_role_manager_remains
from main.auth.tokens import ACTIVATION, PASSWORD_RESET, invalidate_tokens, issue_token
from main.config import settings
from main.db import get_session
from main.models import Group, StaffMfaDevice, StaffUser
from main.pagination import PageParams, page_params, paginate
from main.routes.groups import get_tenant_group
from main.schemas.staff import (
    StaffCreateSchema,
    StaffPageSchema,
    StaffSchema,
    StaffUpdateSchema,
)

router = APIRouter()


async def get_tenant_staff(
    session: AsyncSession, tenant_id: int, staff_id: int
) -> StaffUser:
    staff = await session.get(StaffUser, staff_id)
    if staff is None or staff.tenant_id != tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Staff not found")
    return staff


def grants_role_manage(group: Group) -> bool:
    return Scopes.ROLE_MANAGE in {p.name for p in group.permissions}


async def issue_activation(
    session: AsyncSession, staff: StaffUser, background: BackgroundTasks
) -> None:
    raw = await issue_token(
        session,
        staff.id,
        ACTIVATION,
        timedelta(hours=settings.ACTIVATION_TOKEN_EXPIRE_HOURS),
    )
    background.add_task(mail.send_activation_email, staff.email, staff.name, raw)


@router.get("/", response_model=StaffPageSchema)
async def list_staff(
    request: Request,
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.STAFF_READ),
    session: AsyncSession = Depends(get_session),
) -> StaffPageSchema:
    stmt = (
        select(StaffUser)
        .where(StaffUser.tenant_id == caller.tenant_id)
        .order_by(StaffUser.id)
    )
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return StaffPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[StaffSchema.model_validate(row) for row in rows],
    )


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=StaffSchema)
async def create_staff(
    body: StaffCreateSchema,
    background: BackgroundTasks,
    caller: CurrentStaff = require_scopes(Scopes.STAFF_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> StaffSchema:
    group = await get_tenant_group(session, caller.tenant_id, body.group_id)
    staff = StaffUser(
        tenant_id=caller.tenant_id,
        group=group,
        email=body.email.lower(),
        name=body.name,
        password_hash=None,
        is_active=False,
    )
    session.add(staff)
    try:
        await session.flush()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail="Email already registered"
        ) from None
    await issue_activation(session, staff, background)
    await session.commit()
    await session.refresh(staff, ["created_at"])
    return StaffSchema.model_validate(staff)


@router.get("/{staff_id}", response_model=StaffSchema)
async def get_staff(
    staff_id: int,
    caller: CurrentStaff = require_scopes(Scopes.STAFF_READ),
    session: AsyncSession = Depends(get_session),
) -> StaffSchema:
    return StaffSchema.model_validate(
        await get_tenant_staff(session, caller.tenant_id, staff_id)
    )


@router.patch("/{staff_id}", response_model=StaffSchema)
async def update_staff(
    staff_id: int,
    body: StaffUpdateSchema,
    caller: CurrentStaff = require_scopes(Scopes.STAFF_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> StaffSchema:
    staff = await get_tenant_staff(session, caller.tenant_id, staff_id)
    if body.group_id is not None and body.group_id != staff.group_id:
        group = await get_tenant_group(session, caller.tenant_id, body.group_id)
        if not grants_role_manage(group):
            await ensure_role_manager_remains(
                session, caller.tenant_id, exclude_staff_id=staff.id
            )
        staff.group = group
    if body.name is not None:
        staff.name = body.name
    await session.commit()
    return StaffSchema.model_validate(staff)


@router.patch("/{staff_id}/activate", response_model=StaffSchema)
async def activate_staff(
    staff_id: int,
    caller: CurrentStaff = require_scopes(Scopes.STAFF_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> StaffSchema:
    staff = await get_tenant_staff(session, caller.tenant_id, staff_id)
    staff.is_active = True
    await session.commit()
    return StaffSchema.model_validate(staff)


@router.post("/{staff_id}/resend-activation", status_code=status.HTTP_204_NO_CONTENT)
async def resend_activation(
    staff_id: int,
    background: BackgroundTasks,
    caller: CurrentStaff = require_scopes(Scopes.STAFF_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> Response:
    staff = await get_tenant_staff(session, caller.tenant_id, staff_id)
    await issue_activation(session, staff, background)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/{staff_id}", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_staff(
    staff_id: int,
    caller: CurrentStaff = require_scopes(Scopes.STAFF_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> Response:
    staff = await get_tenant_staff(session, caller.tenant_id, staff_id)
    await ensure_role_manager_remains(
        session, caller.tenant_id, exclude_staff_id=staff.id
    )
    staff.is_active = False
    await invalidate_tokens(session, staff.id, (PASSWORD_RESET, ACTIVATION))
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/{staff_id}/mfa", status_code=status.HTTP_204_NO_CONTENT)
async def clear_staff_mfa(
    staff_id: int,
    caller: CurrentStaff = require_scopes(Scopes.STAFF_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> Response:
    staff = await get_tenant_staff(session, caller.tenant_id, staff_id)
    device = await session.get(StaffMfaDevice, staff.id)
    if device is not None:
        await session.delete(device)
    staff.mfa_enabled = False
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
