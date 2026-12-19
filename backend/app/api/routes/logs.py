import uuid
from datetime import date

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from app.api.deps import DbDep, UserDep
from app.api.routes.common import check_log_date, get_owned
from app.core.dates import local_time
from app.models import Activity, Hydration, Meal, SleepSession
from app.schemas.core import (
    ActivityIn,
    ActivityOut,
    ActivityPatch,
    HydrationIn,
    HydrationOut,
    MealIn,
    MealOut,
    MealPatch,
    SleepIn,
    SleepOut,
)
from app.services.scoring import sleep_quality
from app.services.targets import targets_on

router = APIRouter()

# --- fitness ----------------------------------------------------------------


@router.get("/activities", response_model=list[ActivityOut], tags=["fitness"])
async def list_activities(user: UserDep, db: DbDep, day: date = Query(alias="date")) -> list[Activity]:
    rows = await db.scalars(
        select(Activity).where(Activity.user_id == user.id, Activity.log_date == day).order_by(Activity.created_at)
    )
    return list(rows)


@router.post("/activities", response_model=ActivityOut, status_code=status.HTTP_201_CREATED, tags=["fitness"])
async def create_activity(body: ActivityIn, user: UserDep, db: DbDep) -> Activity:
    check_log_date(body.log_date, user)
    activity = Activity(user_id=user.id, **body.model_dump())
    db.add(activity)
    await db.commit()
    return activity


@router.patch("/activities/{activity_id}", response_model=ActivityOut, tags=["fitness"])
async def update_activity(activity_id: uuid.UUID, body: ActivityPatch, user: UserDep, db: DbDep) -> Activity:
    activity = await get_owned(db, Activity, activity_id, user)
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(activity, field, value)
    await db.commit()
    return activity


@router.delete("/activities/{activity_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["fitness"])
async def delete_activity(activity_id: uuid.UUID, user: UserDep, db: DbDep) -> None:
    await db.delete(await get_owned(db, Activity, activity_id, user))
    await db.commit()


# --- nutrition --------------------------------------------------------------


@router.get("/meals", response_model=list[MealOut], tags=["nutrition"])
async def list_meals(user: UserDep, db: DbDep, day: date = Query(alias="date")) -> list[Meal]:
    rows = await db.scalars(
        select(Meal).where(Meal.user_id == user.id, Meal.log_date == day).order_by(Meal.created_at)
    )
    return list(rows)


@router.post("/meals", response_model=MealOut, status_code=status.HTTP_201_CREATED, tags=["nutrition"])
async def create_meal(body: MealIn, user: UserDep, db: DbDep) -> Meal:
    # Planned meals may be up to two weeks ahead; eaten ones not in the future.
    check_log_date(body.log_date, user, future_days=14 if body.status == "planned" else 1)
    meal = Meal(user_id=user.id, **body.model_dump())
    db.add(meal)
    await db.commit()
    return meal


@router.patch("/meals/{meal_id}", response_model=MealOut, tags=["nutrition"])
async def update_meal(meal_id: uuid.UUID, body: MealPatch, user: UserDep, db: DbDep) -> Meal:
    meal = await get_owned(db, Meal, meal_id, user)
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    if changes.get("status") == "eaten":
        check_log_date(meal.log_date, user)
    for field, value in changes.items():
        setattr(meal, field, value)
    await db.commit()
    return meal


@router.delete("/meals/{meal_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["nutrition"])
async def delete_meal(meal_id: uuid.UUID, user: UserDep, db: DbDep) -> None:
    await db.delete(await get_owned(db, Meal, meal_id, user))
    await db.commit()


@router.put("/hydration/{day}", response_model=HydrationOut, tags=["nutrition"])
async def set_hydration(day: date, body: HydrationIn, user: UserDep, db: DbDep) -> HydrationOut:
    """Absolute count, so a retried request can't double-count a glass."""
    check_log_date(day, user)
    stmt = insert(Hydration).values(user_id=user.id, log_date=day, glasses=body.glasses)
    stmt = stmt.on_conflict_do_update(index_elements=["user_id", "log_date"], set_={"glasses": body.glasses})
    await db.execute(stmt)
    await db.commit()
    return HydrationOut(log_date=day, glasses=body.glasses)


# --- sleep ------------------------------------------------------------------


@router.get("/sleep", response_model=list[SleepOut], tags=["sleep"])
async def list_sleep(user: UserDep, db: DbDep, start: date, end: date) -> list[SleepSession]:
    rows = await db.scalars(
        select(SleepSession)
        .where(SleepSession.user_id == user.id, SleepSession.sleep_date.between(start, end))
        .order_by(SleepSession.sleep_date)
    )
    return list(rows)


@router.put("/sleep/{day}", response_model=SleepOut, tags=["sleep"])
async def put_sleep(day: date, body: SleepIn, user: UserDep, db: DbDep) -> SleepSession:
    """Upsert last night's sleep, filed under the wake-up date."""
    check_log_date(day, user)
    duration = int((body.wake_at - body.bed_at).total_seconds() // 60)
    if not 0 < duration <= 24 * 60:
        raise HTTPException(422, "Wake time must be after bedtime, within 24 hours")
    targets = await targets_on(db, user.id, day)
    quality = sleep_quality(
        duration, targets.sleep_minutes, local_time(body.bed_at, user.timezone), targets.wind_down_at, body.rested_rating
    )
    session = await db.scalar(
        select(SleepSession).where(SleepSession.user_id == user.id, SleepSession.sleep_date == day)
    )
    if session is None:
        session = SleepSession(user_id=user.id, sleep_date=day)
        db.add(session)
    session.bed_at = body.bed_at
    session.wake_at = body.wake_at
    session.duration_min = duration
    session.quality_pct = quality
    session.rested_rating = body.rested_rating
    await db.commit()
    return session


@router.delete("/sleep/{day}", status_code=status.HTTP_204_NO_CONTENT, tags=["sleep"])
async def delete_sleep(day: date, user: UserDep, db: DbDep) -> None:
    session = await db.scalar(
        select(SleepSession).where(SleepSession.user_id == user.id, SleepSession.sleep_date == day)
    )
    if session is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    await db.delete(session)
    await db.commit()
