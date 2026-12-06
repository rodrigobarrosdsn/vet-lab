from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from main.schemas.auth import GroupRefSchema


class StaffCreateSchema(BaseModel):
    # The admin never chooses the long-term password: the invitee sets it on activation.
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    name: str = Field(min_length=1, max_length=200)
    group_id: int


class StaffUpdateSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=200)
    group_id: int | None = None


class StaffSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    group: GroupRefSchema
    is_active: bool
    mfa_enabled: bool
    created_at: datetime


class StaffPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[StaffSchema]
