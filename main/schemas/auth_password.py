from pydantic import BaseModel


class ForgotPasswordRequestSchema(BaseModel):
    tenant_slug: str
    email: str


class MessageResponseSchema(BaseModel):
    detail: str


class SetPasswordRequestSchema(BaseModel):
    """Reset and activation both carry a single-use token and the new password."""

    token: str
    new_password: str
