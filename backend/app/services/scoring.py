"""Pure rules: sleep quality, goal checks and streaks. No database access."""

from dataclasses import dataclass
from datetime import date, time, timedelta

from app.services.targets import Targets

BEDTIME_GRACE_MIN = 15
SLEEP_GRACE_MIN = 15
CALORIE_TOLERANCE = 0.10


def _evening_minutes(t: time) -> int:
    """Minutes since noon, so 23:30 < 00:30 when comparing bedtimes."""
    m = t.hour * 60 + t.minute
    return m - 720 if m >= 720 else m + 720


def minutes_after_wind_down(bed: time, wind_down: time) -> int:
    return _evening_minutes(bed) - _evening_minutes(wind_down)


def sleep_quality(duration_min: int, target_min: int, bed: time, wind_down: time, rested: int | None) -> int:
    """60 pts duration vs goal, 20 pts in bed near wind-down, 20 pts how rested (1-5)."""
    duration_pts = 60 * min(1.0, duration_min / target_min) if target_min > 0 else 60
    late = minutes_after_wind_down(bed, wind_down)
    bedtime_score = 1.0 if late <= BEDTIME_GRACE_MIN else max(0.0, 1 - (late - BEDTIME_GRACE_MIN) / 60)
    rested_pts = 10.0 if rested is None else 20 * (rested - 1) / 4
    return round(duration_pts + 20 * bedtime_score + rested_pts)


@dataclass
class DayValues:
    active_minutes: int = 0
    calories: int = 0
    protein_g: int = 0
    water_glasses: int = 0
    sleep_minutes: int | None = None
    bed_time: time | None = None
    sleep_quality: int | None = None


GOAL_KEYS = ("active", "calories", "protein", "water", "sleep", "wind_down")


def evaluate_goals(v: DayValues, t: Targets) -> dict[str, bool | None]:
    """True = met, False = not met, None = nothing logged for that goal."""
    return {
        "active": v.active_minutes >= t.active_minutes,
        "calories": None if v.calories == 0 else abs(v.calories - t.calories) <= round(t.calories * CALORIE_TOLERANCE),
        "protein": v.protein_g >= t.protein_g,
        "water": v.water_glasses >= t.water_glasses,
        "sleep": None if v.sleep_minutes is None else v.sleep_minutes >= t.sleep_minutes - SLEEP_GRACE_MIN,
        "wind_down": None
        if v.bed_time is None
        else minutes_after_wind_down(v.bed_time, t.wind_down_at) <= BEDTIME_GRACE_MIN,
    }


def current_streak(check_ins: set[date], today: date) -> int:
    """Consecutive check-in days ending today, or yesterday if today has no log yet."""
    day = today if today in check_ins else today - timedelta(days=1)
    count = 0
    while day in check_ins:
        count += 1
        day -= timedelta(days=1)
    return count


def best_streak(check_ins: set[date]) -> int:
    best = run = 0
    previous: date | None = None
    for day in sorted(check_ins):
        run = run + 1 if previous is not None and day - previous == timedelta(days=1) else 1
        best = max(best, run)
        previous = day
    return best
