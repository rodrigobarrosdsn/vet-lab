from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import Permission
from main.pagination import PageParams, page_params, paginate
from main.schemas.permissions import PermissionPageSchema, PermissionSchema

router = APIRouter()


@router.get("/", response_model=PermissionPageSchema)
async def list_permissions(
    request: Request,
    params: PageParams = Depends(page_params),
    _: CurrentStaff = require_scopes(Scopes.PERMISSION_READ),
    session: AsyncSession = Depends(get_session),
) -> PermissionPageSchema:
    count, next_url, previous_url, rows = await paginate(
        session, select(Permission).order_by(Permission.id), request, params
    )
    return PermissionPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[PermissionSchema.model_validate(row) for row in rows],
    )


@router.get("/{permission_id}", response_model=PermissionSchema)
async def get_permission(
    permission_id: int,
    _: CurrentStaff = require_scopes(Scopes.PERMISSION_READ),
    session: AsyncSession = Depends(get_session),
) -> PermissionSchema:
    permission = await session.get(Permission, permission_id)
    if permission is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Permission not found")
    return PermissionSchema.model_validate(permission)
