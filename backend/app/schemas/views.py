from datetime import date

from pydantic import BaseModel

from app.schemas.core import ActivityOut, MealOut, SleepOut, TargetsOut


class WeekDay(BaseModel):
    date: date
    checked_in: bool
    is_today: bool
    is_future: bool


class Streak(BaseModel):
    current: int
    best: int


class FitnessToday(BaseModel):
    minutes: int
    target: int
    activities: list[ActivityOut]


class NutritionToday(BaseModel):
    calories: int
    calories_target: int
    protein_g: int
    protein_target: int
    water_glasses: int
    water_target: int
    meals: list[MealOut]


class SleepPoint(BaseModel):
    date: date
    duration_min: int | None


class SleepToday(BaseModel):
    session: SleepOut | None
    target_minutes: int
    wind_down_at: str
    trend: list[SleepPoint]


class TodayOut(BaseModel):
    date: date
    today: date
    display_name: str
    streak: Streak
    week: list[WeekDay]
    fitness: FitnessToday
    nutrition: NutritionToday
    sleep: SleepToday


class InsightDay(BaseModel):
    date: date
    is_today: bool
    is_future: bool
    active_minutes: int
    calories: int
    protein_g: int
    water_glasses: int
    sleep_minutes: int | None
    bed_time: str | None
    sleep_quality: int | None
    targets: TargetsOut
    goals: dict[str, bool | None]


class GoalSummary(BaseModel):
    met: int
    counted: int
    avg: float | None
    prev_avg: float | None


class InsightsWeek(BaseModel):
    start: date
    end: date
    today: date
    days: list[InsightDay]
    summary: dict[str, GoalSummary]
