import uuid
from datetime import date, datetime, time

from sqlalchemy import Date, DateTime, ForeignKey, SmallInteger, Text, Time, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, IdMixin


class User(IdMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text)
    display_name: Mapped[str] = mapped_column(Text)
    timezone: Mapped[str] = mapped_column(Text, server_default="UTC")
    theme: Mapped[str] = mapped_column(Text, server_default="jukebox")  # style: jukebox | classic
    appearance: Mapped[str] = mapped_column(Text, server_default="light")  # light | dark | auto
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class UserTarget(IdMixin, Base):
    """Effective-dated targets: the target for day D is the newest row with effective_from <= D."""

    __tablename__ = "user_targets"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    effective_from: Mapped[date] = mapped_column(Date)
    active_minutes: Mapped[int] = mapped_column(SmallInteger)
    calories: Mapped[int] = mapped_column(SmallInteger)
    protein_g: Mapped[int] = mapped_column(SmallInteger)
    water_glasses: Mapped[int] = mapped_column(SmallInteger)
    sleep_minutes: Mapped[int] = mapped_column(SmallInteger)
    wind_down_at: Mapped[time] = mapped_column(Time)


class Activity(IdMixin, Base):
    __tablename__ = "activities"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    log_date: Mapped[date] = mapped_column(Date)
    title: Mapped[str] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(Text)
    minutes: Mapped[int] = mapped_column(SmallInteger)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)


class Meal(IdMixin, Base):
    """Planned and eaten meals share one table; only status='eaten' counts toward progress."""

    __tablename__ = "meals"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    log_date: Mapped[date] = mapped_column(Date)
    slot: Mapped[str] = mapped_column(Text)
    name: Mapped[str] = mapped_column(Text)
    calories: Mapped[int] = mapped_column(SmallInteger)
    protein_g: Mapped[int] = mapped_column(SmallInteger)
    status: Mapped[str] = mapped_column(Text, server_default="eaten")


class Hydration(Base):
    __tablename__ = "hydration"
    __mapper_args__ = {"eager_defaults": True}

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    log_date: Mapped[date] = mapped_column(Date, primary_key=True)
    glasses: Mapped[int] = mapped_column(SmallInteger)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class SleepSession(IdMixin, Base):
    """One main sleep per night, filed under the wake-up date."""

    __tablename__ = "sleep_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    sleep_date: Mapped[date] = mapped_column(Date)
    bed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    wake_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duration_min: Mapped[int] = mapped_column(SmallInteger)
    quality_pct: Mapped[int] = mapped_column(SmallInteger)
    rested_rating: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
