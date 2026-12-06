from pydantic import BaseModel


class MfaSetupResponseSchema(BaseModel):
    secret: str
    otpauth_uri: str


class MfaCodeRequestSchema(BaseModel):
    code: str


class MfaConfirmResponseSchema(BaseModel):
    recovery_codes: list[str]
