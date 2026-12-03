from datetime import datetime

from pydantic import BaseModel, model_validator


class AppointmentRequestSchema(BaseModel):
    vet_id: int
    pet_id: int
    starts_at: datetime
    ends_at: datetime

    @model_validator(mode="after")
    def check_range(self) -> "AppointmentRequestSchema":
        if self.ends_at <= self.starts_at:
            raise ValueError("ends_at must be after starts_at")
        return self


class AppointmentResponseSchema(AppointmentRequestSchema):
    id: int
