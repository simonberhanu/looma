import uuid
from datetime import date, timedelta
from typing import TypeVar

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dates import local_today
from app.models import User

T = TypeVar("T")


def check_log_date(day: date, user: User, future_days: int = 1) -> None:
    """Logs can't be far in the future; one day of slack covers time-zone edges."""
    if day > local_today(user.timezone) + timedelta(days=future_days):
        raise HTTPException(422, "That date is in the future")


async def get_owned(db: AsyncSession, model: type[T], item_id: uuid.UUID, user: User) -> T:
    item = await db.get(model, item_id)
    if item is None or getattr(item, "user_id") != user.id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not found")
    return item
