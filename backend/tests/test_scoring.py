from datetime import date, time, timedelta

from app.services.scoring import DayValues, best_streak, current_streak, evaluate_goals, sleep_quality
from app.services.targets import DEFAULT_TARGETS, Targets, resolve


def test_sleep_quality_matches_mockup_example():
    # 7h42m against 8h, in bed 29 min after a 10:15 PM wind-down, rested 4/5.
    assert sleep_quality(462, 480, time(22, 44), time(22, 15), 4) == 88


def test_sleep_quality_handles_bedtime_after_midnight():
    on_time = sleep_quality(480, 480, time(22, 20), time(22, 15), 5)
    very_late = sleep_quality(480, 480, time(1, 30), time(22, 15), 5)
    assert on_time == 100
    assert very_late == 80  # bedtime points drop to zero, nothing else changes


def test_streaks():
    today = date(2026, 12, 19)
    days = {today - timedelta(days=i) for i in range(7)} | {date(2026, 11, 1), date(2026, 11, 2)}
    assert current_streak(days, today) == 7
    # No log yet today: the streak still counts through yesterday.
    assert current_streak(days - {today}, today) == 6
    assert current_streak(days - {today, today - timedelta(days=1)}, today) == 0
    assert best_streak(days) == 7
    assert best_streak(set()) == 0


def test_goal_rules():
    t = DEFAULT_TARGETS
    v = DayValues(active_minutes=60, calories=2050, protein_g=150, water_glasses=6, sleep_minutes=466, bed_time=time(22, 25))
    goals = evaluate_goals(v, t)
    assert goals == {
        "active": True,
        "calories": True,  # within ±10% of 2,200
        "protein": False,
        "water": True,
        "sleep": True,  # within 15 min of 8h
        "wind_down": True,  # within 15 min of 10:15 PM
    }
    empty = evaluate_goals(DayValues(), t)
    assert empty["calories"] is None and empty["sleep"] is None and empty["active"] is False


def test_target_history_resolution():
    early = Targets(30, 2000, 120, 5, 450, time(22, 0))
    later = Targets(60, 2200, 160, 6, 480, time(22, 15))
    history = [(date(2026, 12, 1), early), (date(2026, 12, 15), later)]
    assert resolve(history, date(2026, 11, 20)) == early  # before the first row
    assert resolve(history, date(2026, 12, 14)) == early
    assert resolve(history, date(2026, 12, 15)) == later
    assert resolve([], date(2026, 12, 15)) == DEFAULT_TARGETS
