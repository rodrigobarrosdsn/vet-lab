from pydantic import BaseModel, ConfigDict


class PermissionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str


class PermissionPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[PermissionSchema]
