from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import DocumentTemplate
from main.pagination import PageParams, page_params, paginate
from main.schemas.document_templates import (
    DocumentTemplateCreate,
    DocumentTemplatePageSchema,
    DocumentTemplateSchema,
    DocumentTemplateUpdate,
)

router = APIRouter()


async def get_tenant_template(
    session: AsyncSession, tenant_id: int, template_id: int
) -> DocumentTemplate:
    template = await session.get(DocumentTemplate, template_id)
    if template is None or template.tenant_id != tenant_id:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, detail="Document template not found"
        )
    return template


def _apply_kind_rules(template: DocumentTemplate, data: dict[str, Any]) -> None:
    """Receita stores both flags. Documento stores neither."""
    kind = data.get("kind", template.kind)
    if kind == "documento":
        if ("shared" in data and data["shared"] is not None) or (
            "controlled" in data and data["controlled"] is not None
        ):
            raise HTTPException(
                status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="shared and controlled apply only to receita",
            )
        data["shared"] = None
        data["controlled"] = None
        return
    shared = data["shared"] if "shared" in data else template.shared
    controlled = data["controlled"] if "controlled" in data else template.controlled
    if not isinstance(shared, bool) or not isinstance(controlled, bool):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="receita requires shared and controlled",
        )


@router.get("/", response_model=DocumentTemplatePageSchema)
async def list_document_templates(
    request: Request,
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.DOCUMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> DocumentTemplatePageSchema:
    stmt = (
        select(DocumentTemplate)
        .where(DocumentTemplate.tenant_id == caller.tenant_id)
        .order_by(DocumentTemplate.id.desc())
    )
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return DocumentTemplatePageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[DocumentTemplateSchema.model_validate(row) for row in rows],
    )


@router.post(
    "/", status_code=status.HTTP_201_CREATED, response_model=DocumentTemplateSchema
)
async def create_document_template(
    body: DocumentTemplateCreate,
    caller: CurrentStaff = require_scopes(Scopes.DOCUMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> DocumentTemplateSchema:
    template = DocumentTemplate(
        tenant_id=caller.tenant_id,
        name=body.name,
        kind=body.kind,
        shared=body.shared,
        controlled=body.controlled,
        header_layout=body.header_layout,
        identification_layout=body.identification_layout,
        body=body.body,
        footer_layout=body.footer_layout,
        status=body.status,
    )
    session.add(template)
    await session.commit()
    await session.refresh(template)
    return DocumentTemplateSchema.model_validate(template)


@router.get("/{template_id}", response_model=DocumentTemplateSchema)
async def get_document_template(
    template_id: int,
    caller: CurrentStaff = require_scopes(Scopes.DOCUMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> DocumentTemplateSchema:
    return DocumentTemplateSchema.model_validate(
        await get_tenant_template(session, caller.tenant_id, template_id)
    )


@router.patch("/{template_id}", response_model=DocumentTemplateSchema)
async def update_document_template(
    template_id: int,
    body: DocumentTemplateUpdate,
    caller: CurrentStaff = require_scopes(Scopes.DOCUMENT_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> DocumentTemplateSchema:
    template = await get_tenant_template(session, caller.tenant_id, template_id)
    data = body.model_dump(exclude_unset=True)
    _apply_kind_rules(template, data)
    for field, value in data.items():
        setattr(template, field, value)
    await session.commit()
    await session.refresh(template)
    return DocumentTemplateSchema.model_validate(template)
