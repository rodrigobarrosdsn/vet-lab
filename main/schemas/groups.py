from pydantic import BaseModel, ConfigDict, Field

from main.schemas.permissions import PermissionSchema


class GroupCreateSchema(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    permission_ids: list[int]


class GroupUpdateSchema(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    permission_ids: list[int] | None = None


class GroupSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    permissions: list[PermissionSchema]


class GroupPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[GroupSchema]
