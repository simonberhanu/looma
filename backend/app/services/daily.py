import uuid
from datetime import date

from sqlalchemy import func, select, union
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dates import date_range, local_time
from app.models import Activity, Hydration, Meal, SleepSession
from app.services.scoring import DayValues


async def daily_values(db: AsyncSession, user_id: uuid.UUID, tz: str, start: date, end: date) -> dict[date, DayValues]:
    """Per-day totals for every date in [start, end], zero-filled."""
    days = {d: DayValues() for d in date_range(start, end)}

    activity_rows = await db.execute(
        select(Activity.log_date, func.sum(Activity.minutes))
        .where(Activity.user_id == user_id, Activity.log_date.between(start, end))
        .group_by(Activity.log_date)
    )
    for d, minutes in activity_rows:
        days[d].active_minutes = int(minutes)

    meal_rows = await db.execute(
        select(Meal.log_date, func.sum(Meal.calories), func.sum(Meal.protein_g))
        .where(Meal.user_id == user_id, Meal.status == "eaten", Meal.log_date.between(start, end))
        .group_by(Meal.log_date)
    )
    for d, calories, protein in meal_rows:
        days[d].calories = int(calories)
        days[d].protein_g = int(protein)

    water_rows = await db.execute(
        select(Hydration.log_date, Hydration.glasses).where(
            Hydration.user_id == user_id, Hydration.log_date.between(start, end)
        )
    )
    for d, glasses in water_rows:
        days[d].water_glasses = glasses

    sleep_rows = await db.scalars(
        select(SleepSession).where(SleepSession.user_id == user_id, SleepSession.sleep_date.between(start, end))
    )
    for s in sleep_rows:
        day = days[s.sleep_date]
        day.sleep_minutes = s.duration_min
        day.bed_time = local_time(s.bed_at, tz)
        day.sleep_quality = s.quality_pct

    return days


async def check_in_dates(db: AsyncSession, user_id: uuid.UUID) -> set[date]:
    """A day counts as a check-in when anything was logged in any pillar."""
    query = union(
        select(Activity.log_date).where(Activity.user_id == user_id),
        select(Meal.log_date).where(Meal.user_id == user_id, Meal.status == "eaten"),
        select(Hydration.log_date).where(Hydration.user_id == user_id, Hydration.glasses > 0),
        select(SleepSession.sleep_date).where(SleepSession.user_id == user_id),
    )
    return set((await db.scalars(query)).all())
