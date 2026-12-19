"""Builds the aggregate payloads the Today, Habits and Insights screens draw."""

from dataclasses import asdict
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dates import date_range, local_today, week_start
from app.models import Activity, Meal, SleepSession, User
from app.schemas.core import ActivityOut, MealOut, SleepOut, TargetsOut
from app.schemas.views import (
    FitnessToday,
    GoalSummary,
    InsightDay,
    InsightsWeek,
    NutritionToday,
    SleepPoint,
    SleepToday,
    Streak,
    TodayOut,
    WeekDay,
)
from app.services import targets as target_service
from app.services.daily import check_in_dates, daily_values
from app.services.scoring import GOAL_KEYS, DayValues, best_streak, current_streak, evaluate_goals

SLOT_ORDER = {"breakfast": 0, "lunch": 1, "snack": 2, "dinner": 3}
SLEEP_TREND_NIGHTS = 14


def _hhmm(t) -> str:  # type: ignore[no-untyped-def]
    return t.strftime("%H:%M")


async def build_today(db: AsyncSession, user: User, day: date) -> TodayOut:
    today = local_today(user.timezone)
    history = await target_service.load_history(db, user.id)
    targets = target_service.resolve(history, day)

    check_ins = await check_in_dates(db, user.id)
    monday = week_start(day)
    week = [
        WeekDay(date=d, checked_in=d in check_ins, is_today=d == today, is_future=d > today)
        for d in date_range(monday, monday + timedelta(days=6))
    ]

    activities = (
        await db.scalars(
            select(Activity).where(Activity.user_id == user.id, Activity.log_date == day).order_by(Activity.created_at)
        )
    ).all()
    meals = sorted(
        (await db.scalars(select(Meal).where(Meal.user_id == user.id, Meal.log_date == day))).all(),
        key=lambda m: (SLOT_ORDER[m.slot], m.created_at),
    )
    trend_start = day - timedelta(days=SLEEP_TREND_NIGHTS - 1)
    values = await daily_values(db, user.id, user.timezone, trend_start, day)
    v = values[day]
    session = await db.scalar(
        select(SleepSession).where(SleepSession.user_id == user.id, SleepSession.sleep_date == day)
    )

    return TodayOut(
        date=day,
        today=today,
        display_name=user.display_name,
        streak=Streak(current=current_streak(check_ins, today), best=best_streak(check_ins)),
        week=week,
        fitness=FitnessToday(
            minutes=v.active_minutes,
            target=targets.active_minutes,
            activities=[ActivityOut.model_validate(a) for a in activities],
        ),
        nutrition=NutritionToday(
            calories=v.calories,
            calories_target=targets.calories,
            protein_g=v.protein_g,
            protein_target=targets.protein_g,
            water_glasses=v.water_glasses,
            water_target=targets.water_glasses,
            meals=[MealOut.model_validate(m) for m in meals],
        ),
        sleep=SleepToday(
            session=SleepOut.model_validate(session) if session else None,
            target_minutes=targets.sleep_minutes,
            wind_down_at=_hhmm(targets.wind_down_at),
            trend=[SleepPoint(date=d, duration_min=values[d].sleep_minutes) for d in sorted(values)],
        ),
    )


_AVG_FIELD = {
    "active": "active_minutes",
    "calories": "calories",
    "protein": "protein_g",
    "water": "water_glasses",
    "sleep": "sleep_minutes",
    "wind_down": None,
}


def _average(values: dict[date, DayValues], field: str | None, until: date) -> float | None:
    if field is None:
        return None
    logged = [getattr(v, field) for d, v in values.items() if d <= until and getattr(v, field)]
    return round(sum(logged) / len(logged), 1) if logged else None


async def build_week(db: AsyncSession, user: User, start: date) -> InsightsWeek:
    start = week_start(start)
    end = start + timedelta(days=6)
    today = local_today(user.timezone)
    history = await target_service.load_history(db, user.id)
    values = await daily_values(db, user.id, user.timezone, start - timedelta(days=7), end)
    this_week = {d: v for d, v in values.items() if d >= start}
    last_week = {d: v for d, v in values.items() if d < start}

    days: list[InsightDay] = []
    met = dict.fromkeys(GOAL_KEYS, 0)
    counted = dict.fromkeys(GOAL_KEYS, 0)
    for d in date_range(start, end):
        v = this_week[d]
        t = target_service.resolve(history, d)
        goals = evaluate_goals(v, t)
        for key, result in goals.items():
            # Past days always count; today counts only once the goal is met.
            if d < today or (d == today and result):
                counted[key] += 1
                met[key] += 1 if result else 0
        days.append(
            InsightDay(
                date=d,
                is_today=d == today,
                is_future=d > today,
                active_minutes=v.active_minutes,
                calories=v.calories,
                protein_g=v.protein_g,
                water_glasses=v.water_glasses,
                sleep_minutes=v.sleep_minutes,
                bed_time=_hhmm(v.bed_time) if v.bed_time else None,
                sleep_quality=v.sleep_quality,
                targets=TargetsOut(**{**asdict(t)}),
                goals=goals,
            )
        )

    summary = {
        key: GoalSummary(
            met=met[key],
            counted=counted[key],
            avg=_average(this_week, _AVG_FIELD[key], min(end, today)),
            prev_avg=_average(last_week, _AVG_FIELD[key], start - timedelta(days=1)),
        )
        for key in GOAL_KEYS
    }
    return InsightsWeek(start=start, end=end, today=today, days=days, summary=summary)
