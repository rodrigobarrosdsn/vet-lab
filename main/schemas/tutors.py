from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator


def _required_text(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError("must not be blank")
    return stripped


class TutorCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    phone: str
    email: str | None = None
    notes: str | None = None

    @field_validator("name", "phone")
    @classmethod
    def strip_required(cls, value: str) -> str:
        return _required_text(value)


class TutorUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    phone: str | None = None
    email: str | None = None
    notes: str | None = None

    @field_validator("name", "phone")
    @classmethod
    def strip_required(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _required_text(value)


class TutorSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    phone: str
    email: str | None
    notes: str | None
    is_active: bool
    created_at: datetime


class TutorPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[TutorSchema]
