from sqlalchemy.ext.asyncio import AsyncSession


async def active_packages_for(
    session: AsyncSession, tenant_id: int, tutor_id: int
) -> list[object]:
    """Active packages for a client. sales-pos fills this read later."""
    del session, tenant_id, tutor_id
    return []
