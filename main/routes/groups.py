from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_any_scope, require_scopes
from main.auth.guards import ensure_role_manager_remains
from main.db import get_session
from main.models import Group, Permission, StaffUser
from main.pagination import PageParams, page_params, paginate
from main.schemas.groups import (
    GroupCreateSchema,
    GroupPageSchema,
    GroupSchema,
    GroupUpdateSchema,
)

router = APIRouter()


async def load_permissions(
    session: AsyncSession, permission_ids: list[int]
) -> list[Permission]:
    wanted = set(permission_ids)
    found = (
        await session.scalars(select(Permission).where(Permission.id.in_(wanted)))
    ).all()
    if len(found) != len(wanted):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="Unknown permission id")
    return sorted(found, key=lambda p: p.id)


async def get_tenant_group(
    session: AsyncSession, tenant_id: int, group_id: int
) -> Group:
    group = await session.get(Group, group_id)
    if group is None or group.tenant_id != tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Group not found")
    return group


async def commit_or_conflict(session: AsyncSession) -> None:
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail="Group name already exists"
        ) from None


@router.get("/", response_model=GroupPageSchema)
async def list_groups(
    request: Request,
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_any_scope(Scopes.STAFF_READ, Scopes.ROLE_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> GroupPageSchema:
    stmt = select(Group).where(Group.tenant_id == caller.tenant_id).order_by(Group.id)
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return GroupPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[GroupSchema.model_validate(row) for row in rows],
    )


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=GroupSchema)
async def create_group(
    body: GroupCreateSchema,
    caller: CurrentStaff = require_scopes(Scopes.ROLE_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> GroupSchema:
    group = Group(
        tenant_id=caller.tenant_id,
        name=body.name,
        permissions=await load_permissions(session, body.permission_ids),
    )
    session.add(group)
    await commit_or_conflict(session)
    return GroupSchema.model_validate(group)


@router.get("/{group_id}", response_model=GroupSchema)
async def get_group(
    group_id: int,
    caller: CurrentStaff = require_any_scope(Scopes.STAFF_READ, Scopes.ROLE_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> GroupSchema:
    return GroupSchema.model_validate(
        await get_tenant_group(session, caller.tenant_id, group_id)
    )


@router.patch("/{group_id}", response_model=GroupSchema)
async def update_group(
    group_id: int,
    body: GroupUpdateSchema,
    caller: CurrentStaff = require_scopes(Scopes.ROLE_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> GroupSchema:
    group = await get_tenant_group(session, caller.tenant_id, group_id)
    if body.permission_ids is not None:
        permissions = await load_permissions(session, body.permission_ids)
        if Scopes.ROLE_MANAGE not in {p.name for p in permissions}:
            await ensure_role_manager_remains(
                session, caller.tenant_id, exclude_group_id=group.id
            )
        group.permissions = permissions
    if body.name is not None:
        group.name = body.name
    await commit_or_conflict(session)
    return GroupSchema.model_validate(group)


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(
    group_id: int,
    caller: CurrentStaff = require_scopes(Scopes.ROLE_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> Response:
    group = await get_tenant_group(session, caller.tenant_id, group_id)
    members = await session.scalar(
        select(func.count(StaffUser.id)).where(StaffUser.group_id == group.id)
    )
    if members:
        raise HTTPException(
            status.HTTP_409_CONFLICT, detail="Group still has staff; reassign first"
        )
    await session.delete(group)
    await session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
