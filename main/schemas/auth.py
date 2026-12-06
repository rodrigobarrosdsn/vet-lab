from pydantic import BaseModel, ConfigDict


class LoginRequestSchema(BaseModel):
    tenant_slug: str
    email: str
    password: str


class LoginResponseSchema(BaseModel):
    """Access token, or `mfa_required` + `mfa_token` when the user enrolled MFA."""

    access_token: str | None = None
    token_type: str | None = None
    expires_in: int | None = None
    mfa_required: bool = False
    mfa_token: str | None = None


class MfaChallengeRequestSchema(BaseModel):
    mfa_token: str
    code: str


class GroupRefSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class MeResponseSchema(BaseModel):
    id: int
    tenant_id: int
    email: str
    name: str
    group: GroupRefSchema
    mfa_enabled: bool
    scopes: list[str]


class ScopesResponseSchema(BaseModel):
    scopes: list[str]
