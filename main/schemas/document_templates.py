from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

Kind = Literal["documento", "receita"]
HeaderLayout = Literal["logo_left", "logo_narrow", "logo_only", "none"]
IdentificationLayout = Literal["standard", "with_contact", "none"]
FooterLayout = Literal["meta", "none"]
Status = Literal["ativo", "inativo"]


def _required_text(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError("must not be blank")
    return stripped


class DocumentTemplateCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    kind: Kind
    shared: bool | None = None
    controlled: bool | None = None
    header_layout: HeaderLayout
    identification_layout: IdentificationLayout
    body: str = ""
    footer_layout: FooterLayout
    status: Status = "ativo"

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        return _required_text(value)

    @model_validator(mode="after")
    def check_receita_fields(self) -> "DocumentTemplateCreate":
        if self.kind == "documento":
            if self.shared is not None or self.controlled is not None:
                raise ValueError("shared and controlled apply only to receita")
            return self
        if self.shared is None or self.controlled is None:
            raise ValueError("receita requires shared and controlled")
        return self


class DocumentTemplateUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    kind: Kind | None = None
    shared: bool | None = None
    controlled: bool | None = None
    header_layout: HeaderLayout | None = None
    identification_layout: IdentificationLayout | None = None
    body: str | None = None
    footer_layout: FooterLayout | None = None
    status: Status | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _required_text(value)


class DocumentTemplateSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    kind: Kind
    shared: bool | None
    controlled: bool | None
    header_layout: HeaderLayout
    identification_layout: IdentificationLayout
    body: str
    footer_layout: FooterLayout
    status: Status
    created_at: datetime


class DocumentTemplatePageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[DocumentTemplateSchema]
