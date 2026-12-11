from pydantic import BaseModel, ConfigDict, field_validator


def _required_text(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError("must not be blank")
    return stripped


class OriginWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        return _required_text(value)


class OriginCreate(OriginWrite):
    pass


class OriginUpdate(OriginWrite):
    pass


class OriginSchema(BaseModel):
    id: int
    name: str


class OriginPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[OriginSchema]


class ClientOriginAssign(BaseModel):
    model_config = ConfigDict(extra="forbid")

    origin_id: int


class CrmClientSchema(BaseModel):
    id: int
    name: str
    phone: str
    origin_id: int | None
    origin_name: str | None
    is_archived: bool


class CrmClientPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[CrmClientSchema]
