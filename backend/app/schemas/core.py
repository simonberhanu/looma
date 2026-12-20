import uuid
from datetime import date, datetime, time
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.dates import is_valid_timezone

Theme = Literal["jukebox", "classic"]
Appearance = Literal["light", "dark", "auto"]
ActivityKind = Literal["yoga", "cardio", "strength", "walk", "other"]
MealSlot = Literal["breakfast", "lunch", "dinner", "snack"]
MealStatus = Literal["planned", "eaten"]


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


def _check_tz(value: str) -> str:
    if not is_valid_timezone(value):
        raise ValueError("Unknown time zone")
    return value


# --- auth / profile ---------------------------------------------------------


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=200)
    display_name: str = Field(min_length=1, max_length=40)
    timezone: str = "UTC"
    theme: Theme = "jukebox"
    appearance: Appearance = "light"

    _tz = field_validator("timezone")(_check_tz)


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=200)


class UserOut(ORM):
    id: uuid.UUID
    email: str
    display_name: str
    timezone: str
    theme: Theme
    appearance: Appearance


class MePatch(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=40)
    timezone: str | None = None
    theme: Theme | None = None
    appearance: Appearance | None = None

    @field_validator("timezone")
    @classmethod
    def _tz(cls, value: str | None) -> str | None:
        return None if value is None else _check_tz(value)


# --- targets ----------------------------------------------------------------


class TargetsIn(BaseModel):
    active_minutes: int = Field(ge=5, le=600)
    calories: int = Field(ge=800, le=8000)
    protein_g: int = Field(ge=0, le=600)
    water_glasses: int = Field(ge=1, le=30)
    sleep_minutes: int = Field(ge=180, le=840)
    wind_down_at: time
    effective_from: date | None = None


class TargetsOut(BaseModel):
    active_minutes: int
    calories: int
    protein_g: int
    water_glasses: int
    sleep_minutes: int
    wind_down_at: time


# --- logs -------------------------------------------------------------------


class ActivityIn(BaseModel):
    log_date: date
    title: str = Field(min_length=1, max_length=80)
    kind: ActivityKind
    minutes: int = Field(ge=1, le=1440)
    note: str | None = Field(default=None, max_length=500)


class ActivityPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=80)
    kind: ActivityKind | None = None
    minutes: int | None = Field(default=None, ge=1, le=1440)
    note: str | None = Field(default=None, max_length=500)


class ActivityOut(ORM):
    id: uuid.UUID
    log_date: date
    title: str
    kind: ActivityKind
    minutes: int
    note: str | None
    created_at: datetime


class MealIn(BaseModel):
    log_date: date
    slot: MealSlot
    name: str = Field(min_length=1, max_length=80)
    calories: int = Field(ge=0, le=5000)
    protein_g: int = Field(ge=0, le=500)
    status: MealStatus = "eaten"


class MealPatch(BaseModel):
    slot: MealSlot | None = None
    name: str | None = Field(default=None, min_length=1, max_length=80)
    calories: int | None = Field(default=None, ge=0, le=5000)
    protein_g: int | None = Field(default=None, ge=0, le=500)
    status: MealStatus | None = None


class MealOut(ORM):
    id: uuid.UUID
    log_date: date
    slot: MealSlot
    name: str
    calories: int
    protein_g: int
    status: MealStatus
    created_at: datetime


class HydrationIn(BaseModel):
    glasses: int = Field(ge=0, le=40)


class HydrationOut(BaseModel):
    log_date: date
    glasses: int


class SleepIn(BaseModel):
    bed_at: AwareDatetime
    wake_at: AwareDatetime
    rested_rating: int | None = Field(default=None, ge=1, le=5)


class SleepOut(ORM):
    id: uuid.UUID
    sleep_date: date
    bed_at: datetime
    wake_at: datetime
    duration_min: int
    quality_pct: int
    rested_rating: int | None
