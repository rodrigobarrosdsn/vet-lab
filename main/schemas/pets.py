from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator

Species = Literal["dog", "cat", "other"]
Sex = Literal["male", "female", "unknown"]


def _required_text(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError("must not be blank")
    return stripped


class PetCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    tutor_id: int | None = None
    name: str
    species: Species
    breed: str | None = None
    sex: Sex | None = None
    birthdate: date | None = None
    notes: str | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        return _required_text(value)


class PetUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    species: Species | None = None
    breed: str | None = None
    sex: Sex | None = None
    birthdate: date | None = None
    notes: str | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _required_text(value)


class PetSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tutor_id: int
    name: str
    species: Species
    breed: str | None
    sex: Sex | None
    birthdate: date | None
    notes: str | None
    is_active: bool
    created_at: datetime


class PetPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[PetSchema]
