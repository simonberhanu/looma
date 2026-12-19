import uuid
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import date, time

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import UserTarget


@dataclass(frozen=True)
class Targets:
    active_minutes: int
    calories: int
    protein_g: int
    water_glasses: int
    sleep_minutes: int
    wind_down_at: time


DEFAULT_TARGETS = Targets(
    active_minutes=60, calories=2200, protein_g=160, water_glasses=6, sleep_minutes=480, wind_down_at=time(22, 15)
)

TargetHistory = Sequence[tuple[date, Targets]]


def resolve(history: TargetHistory, day: date) -> Targets:
    """Target in effect on `day`. history is sorted by effective_from ascending.

    Days before the first row use the first row, so early logs still have goals.
    """
    chosen: Targets | None = None
    for effective_from, values in history:
        if effective_from <= day:
            chosen = values
        else:
            break
    if chosen is None:
        chosen = history[0][1] if history else DEFAULT_TARGETS
    return chosen


def _from_row(row: UserTarget) -> Targets:
    return Targets(
        active_minutes=row.active_minutes,
        calories=row.calories,
        protein_g=row.protein_g,
        water_glasses=row.water_glasses,
        sleep_minutes=row.sleep_minutes,
        wind_down_at=row.wind_down_at,
    )


async def load_history(db: AsyncSession, user_id: uuid.UUID) -> list[tuple[date, Targets]]:
    rows = await db.scalars(
        select(UserTarget).where(UserTarget.user_id == user_id).order_by(UserTarget.effective_from)
    )
    return [(row.effective_from, _from_row(row)) for row in rows]


async def targets_on(db: AsyncSession, user_id: uuid.UUID, day: date) -> Targets:
    return resolve(await load_history(db, user_id), day)


async def set_targets(db: AsyncSession, user_id: uuid.UUID, values: Targets, effective_from: date) -> None:
    """Upsert the row starting on effective_from; earlier days keep their goals."""
    data = asdict(values)
    stmt = insert(UserTarget).values(user_id=user_id, effective_from=effective_from, **data)
    stmt = stmt.on_conflict_do_update(index_elements=["user_id", "effective_from"], set_=data)
    await db.execute(stmt)
