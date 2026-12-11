from datetime import date, datetime, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

ScheduleSet = Literal["upcoming", "done"]
AgendaSpan = Literal["day", "week", "month"]
AgendaView = Literal["summary", "full"]


def _required_text(value: str) -> str:
    stripped = value.strip()
    if not stripped:
        raise ValueError("must not be blank")
    return stripped


class AppointmentWrite(BaseModel):
    """Create and update share the spec's required fields."""

    model_config = ConfigDict(extra="forbid")

    visit_type_id: int
    duration_minutes: int
    appointment_date: date
    professional_id: int
    start_time: time
    visit_type_status_id: int
    client_name: str | None = None
    chart_number: str | None = None
    animal_id: int
    recurring: bool = False
    schedule_set: ScheduleSet = "upcoming"

    @field_validator("duration_minutes")
    @classmethod
    def duration_bounds(cls, value: int) -> int:
        if value < 5 or value > 720 or value % 5 != 0:
            raise ValueError(
                "duration must be a 5-minute step from 5 minutes to 12 hours"
            )
        return value

    @field_validator("client_name", "chart_number")
    @classmethod
    def strip_selector(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @model_validator(mode="after")
    def exactly_one_client_selector(self) -> "AppointmentWrite":
        if (self.client_name is None) == (self.chart_number is None):
            raise ValueError("send exactly one of client_name or chart_number")
        return self


class AppointmentSchema(BaseModel):
    id: int
    visit_type_id: int
    visit_type_status_id: int
    professional_id: int
    client_id: int
    animal_id: int
    appointment_date: date
    start_time: time
    duration_minutes: int
    recurring: bool
    schedule_set: ScheduleSet
    client_phone: str
    animal_breed: str | None
    active_packages: list[object]


class AppointmentPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[AppointmentSchema]


class AgendaSettingDayWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    day_label: str
    start_time: time
    end_time: time

    @field_validator("day_label")
    @classmethod
    def strip_label(cls, value: str) -> str:
        return _required_text(value)

    @model_validator(mode="after")
    def end_not_before_start(self) -> "AgendaSettingDayWrite":
        if self.end_time < self.start_time:
            raise ValueError("end is before start")
        return self


class AgendaSettingCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str
    recurring_block: str | None = None
    interval: str | None = None
    days: list[AgendaSettingDayWrite] = []
    user_ids: list[int] = []

    @field_validator("description")
    @classmethod
    def strip_description(cls, value: str) -> str:
        return _required_text(value)


class AgendaSettingDaySchema(BaseModel):
    day_label: str
    start_time: time
    end_time: time


class AgendaSettingSchema(BaseModel):
    id: int
    description: str
    recurring_block: str | None
    interval: str | None
    days: list[AgendaSettingDaySchema]
    user_ids: list[int]


class AgendaSettingPageSchema(BaseModel):
    count: int
    next: str | None
    previous: str | None
    results: list[AgendaSettingSchema]


class ShiftScaleSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    year: int
    month: int
    confirmed: bool
    confirmed_at: datetime | None
