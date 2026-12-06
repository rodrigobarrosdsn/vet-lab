from typing import Any

from fastapi import Query, Request
from pydantic import BaseModel
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession


class PageParams(BaseModel):
    page: int
    limit: int


def page_params(
    page: int = Query(1, ge=1), limit: int = Query(50, ge=1, le=100)
) -> PageParams:
    return PageParams(page=page, limit=limit)


async def paginate(
    session: AsyncSession, stmt: Select, request: Request, params: PageParams
) -> tuple[int, str | None, str | None, list[Any]]:
    """SAQ-style list page: total count, next/previous URLs and this page's rows."""
    count = await session.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = (
        await session.scalars(
            stmt.offset((params.page - 1) * params.limit).limit(params.limit)
        )
    ).all()
    has_next = params.page * params.limit < count
    next_url = (
        str(request.url.include_query_params(page=params.page + 1))
        if has_next
        else None
    )
    previous_url = (
        str(request.url.include_query_params(page=params.page - 1))
        if params.page > 1
        else None
    )
    return count, next_url, previous_url, list(rows)
