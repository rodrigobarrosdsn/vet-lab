from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator

AreaName = Literal["Bath and groom", "Clinic", "Pet shop"]


def _required_text(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError("must not be blank")
    return stripped


class VisitTypeCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    agenda_flow: str | None = None
    attendance_model: str | None = None
    areas: list[AreaName] = []
    statuses: list[str] = []

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        return _required_text(value)

    @field_validator("statuses")
    @classmethod
    def strip_statuses(cls, value: list[str]) -> list[str]:
        return [_required_text(item) for item in value]


class VisitTypeSchema(BaseModel):
    id: int
    name: str
    agenda_flow: str | None
    attendance_model: str | None
    areas: list[str]
    statuses: list[str]
    status_ids: list[int]


class VisitTypePageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[VisitTypeSchema]
