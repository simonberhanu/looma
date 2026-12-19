from dataclasses import asdict
from datetime import date

from fastapi import APIRouter, Query

from app.api.deps import DbDep, UserDep
from app.core.dates import local_today, week_start
from app.schemas.core import TargetsIn, TargetsOut
from app.schemas.views import InsightsWeek, TodayOut
from app.services import targets as target_service
from app.services.views import build_today, build_week

router = APIRouter()


@router.get("/today", response_model=TodayOut, tags=["views"])
async def today(user: UserDep, db: DbDep, day: date | None = Query(default=None, alias="date")) -> TodayOut:
    """Everything the Today screen draws, in one request."""
    return await build_today(db, user, day or local_today(user.timezone))


@router.get("/insights/week", response_model=InsightsWeek, tags=["views"])
async def insights_week(user: UserDep, db: DbDep, start: date | None = None) -> InsightsWeek:
    """Seven days per pillar with targets and goal results; also powers the Habits tab."""
    return await build_week(db, user, start or week_start(local_today(user.timezone)))


@router.get("/targets", response_model=TargetsOut, tags=["targets"])
async def get_targets(user: UserDep, db: DbDep, day: date | None = Query(default=None, alias="date")) -> TargetsOut:
    values = await target_service.targets_on(db, user.id, day or local_today(user.timezone))
    return TargetsOut(**asdict(values))


@router.put("/targets", response_model=TargetsOut, tags=["targets"])
async def put_targets(body: TargetsIn, user: UserDep, db: DbDep) -> TargetsOut:
    """Saves targets starting today (or effective_from); past days keep the goals they had."""
    data = body.model_dump(exclude={"effective_from"})
    values = target_service.Targets(**data)
    await target_service.set_targets(db, user.id, values, body.effective_from or local_today(user.timezone))
    await db.commit()
    return TargetsOut(**data)
