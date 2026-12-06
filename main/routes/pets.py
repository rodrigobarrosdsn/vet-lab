from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from main.auth.deps import CurrentStaff, Scopes, require_scopes
from main.db import get_session
from main.models import Pet
from main.pagination import PageParams, page_params, paginate
from main.routes.tutors import get_tenant_tutor
from main.schemas.pets import PetCreate, PetPageSchema, PetSchema, PetUpdate

router = APIRouter()


async def get_tenant_pet(session: AsyncSession, tenant_id: int, pet_id: int) -> Pet:
    pet = await session.get(Pet, pet_id)
    if pet is None or pet.tenant_id != tenant_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Pet not found")
    return pet


@router.get("/", response_model=PetPageSchema)
async def list_pets(
    request: Request,
    tutor_id: int = Query(),
    include_inactive: bool = Query(default=False),
    params: PageParams = Depends(page_params),
    caller: CurrentStaff = require_scopes(Scopes.PET_READ),
    session: AsyncSession = Depends(get_session),
) -> PetPageSchema:
    stmt = select(Pet).where(
        Pet.tenant_id == caller.tenant_id, Pet.tutor_id == tutor_id
    )
    if not include_inactive:
        stmt = stmt.where(Pet.is_active.is_(True))
    stmt = stmt.order_by(Pet.id)
    count, next_url, previous_url, rows = await paginate(session, stmt, request, params)
    return PetPageSchema(
        count=count,
        next=next_url,
        previous=previous_url,
        results=[PetSchema.model_validate(row) for row in rows],
    )


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=PetSchema)
async def create_pet(
    body: PetCreate,
    caller: CurrentStaff = require_scopes(Scopes.PET_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> PetSchema:
    if body.tutor_id is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, detail="tutor_id is required")
    tutor = await get_tenant_tutor(session, caller.tenant_id, body.tutor_id)
    if not tutor.is_active:
        raise HTTPException(status.HTTP_409_CONFLICT, detail="Tutor is inactive")
    pet = Pet(
        tenant_id=tutor.tenant_id,
        tutor_id=tutor.id,
        name=body.name,
        species=body.species,
        breed=body.breed,
        sex=body.sex,
        birthdate=body.birthdate,
        notes=body.notes,
        is_active=True,
    )
    session.add(pet)
    await session.commit()
    await session.refresh(pet)
    return PetSchema.model_validate(pet)


@router.get("/{pet_id}", response_model=PetSchema)
async def get_pet(
    pet_id: int,
    caller: CurrentStaff = require_scopes(Scopes.PET_READ),
    session: AsyncSession = Depends(get_session),
) -> PetSchema:
    return PetSchema.model_validate(
        await get_tenant_pet(session, caller.tenant_id, pet_id)
    )


@router.patch("/{pet_id}", response_model=PetSchema)
async def update_pet(
    pet_id: int,
    body: PetUpdate,
    caller: CurrentStaff = require_scopes(Scopes.PET_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> PetSchema:
    pet = await get_tenant_pet(session, caller.tenant_id, pet_id)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(pet, field, value)
    await session.commit()
    await session.refresh(pet)
    return PetSchema.model_validate(pet)


@router.delete("/{pet_id}", response_model=PetSchema)
async def deactivate_pet(
    pet_id: int,
    caller: CurrentStaff = require_scopes(Scopes.PET_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> PetSchema:
    pet = await get_tenant_pet(session, caller.tenant_id, pet_id)
    pet.is_active = False
    await session.commit()
    await session.refresh(pet)
    return PetSchema.model_validate(pet)


@router.patch("/{pet_id}/activate", response_model=PetSchema)
async def activate_pet(
    pet_id: int,
    caller: CurrentStaff = require_scopes(Scopes.PET_MANAGE),
    session: AsyncSession = Depends(get_session),
) -> PetSchema:
    pet = await get_tenant_pet(session, caller.tenant_id, pet_id)
    pet.is_active = True
    await session.commit()
    await session.refresh(pet)
    return PetSchema.model_validate(pet)
