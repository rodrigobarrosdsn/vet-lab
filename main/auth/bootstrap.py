import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.security import hash_password
from main.models import Group, StaffUser, Tenant

logger = logging.getLogger(__name__)

# The seeded group that holds the whole permission catalog.
ADMIN_GROUP = "Administrador"


async def bootstrap_admin(
    session: AsyncSession, *, tenant_slug: str, email: str, name: str, password: str
) -> None:
    """Create the tenant's first active administrator when it does not exist yet."""
    if not email or not password:
        return
    tenant = await session.scalar(select(Tenant).where(Tenant.slug == tenant_slug))
    if tenant is None:
        logger.warning("Bootstrap admin skipped: tenant %r not seeded.", tenant_slug)
        return
    email = email.lower()
    existing = await session.scalar(
        select(StaffUser).where(
            StaffUser.tenant_id == tenant.id, StaffUser.email == email
        )
    )
    if existing is not None:
        return
    admin_group = await session.scalar(
        select(Group).where(Group.tenant_id == tenant.id, Group.name == ADMIN_GROUP)
    )
    if admin_group is None:
        logger.warning(
            "Bootstrap admin skipped: no %s group in %r.", ADMIN_GROUP, tenant_slug
        )
        return
    session.add(
        StaffUser(
            tenant_id=tenant.id,
            group_id=admin_group.id,
            email=email,
            name=name,
            password_hash=hash_password(password),
            is_active=True,
        )
    )
    await session.commit()
    logger.info("Bootstrap admin %s created for tenant %r.", email, tenant_slug)
