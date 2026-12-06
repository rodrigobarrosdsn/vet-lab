from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import Scopes
from main.models import Permission, StaffUser, group_permissions


async def count_role_managers(
    session: AsyncSession,
    tenant_id: int,
    *,
    exclude_group_id: int | None = None,
    exclude_staff_id: int | None = None,
) -> int:
    """Active staff of the tenant whose group grants role:manage."""
    stmt = (
        select(func.count(StaffUser.id))
        .join(group_permissions, group_permissions.c.group_id == StaffUser.group_id)
        .join(Permission, Permission.id == group_permissions.c.permission_id)
        .where(
            StaffUser.tenant_id == tenant_id,
            StaffUser.is_active.is_(True),
            Permission.name == Scopes.ROLE_MANAGE,
        )
    )
    if exclude_group_id is not None:
        stmt = stmt.where(StaffUser.group_id != exclude_group_id)
    if exclude_staff_id is not None:
        stmt = stmt.where(StaffUser.id != exclude_staff_id)
    return await session.scalar(stmt) or 0


async def ensure_role_manager_remains(
    session: AsyncSession,
    tenant_id: int,
    *,
    exclude_group_id: int | None = None,
    exclude_staff_id: int | None = None,
) -> None:
    """409 when a change would leave the tenant without any active role manager."""
    before = await count_role_managers(session, tenant_id)
    after = await count_role_managers(
        session,
        tenant_id,
        exclude_group_id=exclude_group_id,
        exclude_staff_id=exclude_staff_id,
    )
    if before > 0 and after == 0:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            detail="Change would remove the last user with role:manage",
        )
