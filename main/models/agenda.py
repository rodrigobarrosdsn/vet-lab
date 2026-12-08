from datetime import date, datetime, time

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    PrimaryKeyConstraint,
    Text,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from main.models.base import Base


class VisitType(Base):
    __tablename__ = "visit_types"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    tenant_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tenants.id"), nullable=False
    )
    name: Mapped[str] = mapped_column(Text, nullable=False)
    agenda_flow: Mapped[str | None] = mapped_column(Text)
    attendance_model: Mapped[str | None] = mapped_column(Text)


class VisitTypeStatus(Base):
    __tablename__ = "visit_type_statuses"
    __table_args__ = (UniqueConstraint("visit_type_id", "label"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    visit_type_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("visit_types.id"), nullable=False
    )
    label: Mapped[str] = mapped_column(Text, nullable=False)


class VisitTypeArea(Base):
    __tablename__ = "visit_type_areas"
    __table_args__ = (PrimaryKeyConstraint("visit_type_id", "area"),)

    visit_type_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("visit_types.id"), nullable=False
    )
    area: Mapped[str] = mapped_column(Text, nullable=False)


class AgendaAppointment(Base):
    __tablename__ = "agenda_appointments"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    tenant_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tenants.id"), nullable=False
    )
    visit_type_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("visit_types.id"), nullable=False
    )
    visit_type_status_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("visit_type_statuses.id"), nullable=False
    )
    professional_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("staff_users.id"), nullable=False
    )
    tutor_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tutors.id"), nullable=False
    )
    pet_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("pets.id"), nullable=False
    )
    appointment_date: Mapped[date] = mapped_column(Date, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    recurring: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    schedule_set: Mapped[str] = mapped_column(
        Text, nullable=False, default="upcoming", server_default="upcoming"
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class AgendaSetting(Base):
    __tablename__ = "agenda_settings"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    tenant_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tenants.id"), nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    recurring_block: Mapped[str | None] = mapped_column(Text)
    interval: Mapped[str | None] = mapped_column(Text)


class AgendaSettingDay(Base):
    __tablename__ = "agenda_setting_days"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    agenda_setting_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("agenda_settings.id"), nullable=False
    )
    day_label: Mapped[str] = mapped_column(Text, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)


class AgendaSettingUser(Base):
    __tablename__ = "agenda_setting_users"
    __table_args__ = (PrimaryKeyConstraint("agenda_setting_id", "staff_user_id"),)

    agenda_setting_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("agenda_settings.id"), nullable=False
    )
    staff_user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("staff_users.id"), nullable=False
    )


class ShiftMonthConfirmation(Base):
    __tablename__ = "shift_month_confirmations"
    __table_args__ = (PrimaryKeyConstraint("tenant_id", "year", "month"),)

    tenant_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("tenants.id"), nullable=False
    )
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    month: Mapped[int] = mapped_column(Integer, nullable=False)
    confirmed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    staff_user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("staff_users.id"), nullable=False
    )
