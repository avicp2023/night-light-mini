"""Pure scheduling helpers (kept independent from the GUI for easy testing)."""

from __future__ import annotations

from datetime import datetime, time
from collections.abc import Set


def is_schedule_active(
    now: datetime,
    start: time,
    end: time,
    active_days: Set[int],
) -> bool:
    """Return whether a schedule is active at `now`.

    Weekdays use Python's convention: Monday=0 .. Sunday=6.
    For overnight schedules, the selected day is the day on which the
    schedule starts. For example, a Monday 20:00-07:00 schedule also covers
    Tuesday from midnight until 07:00.
    Equal start/end times are treated as a disabled time interval.
    """
    if not active_days or start == end:
        return False

    current_time = now.time().replace(tzinfo=None)
    current_day = now.weekday()

    if start < end:
        return current_day in active_days and start <= current_time < end

    # Overnight interval: current evening belongs to today's schedule;
    # the early morning belongs to the previous day's schedule.
    if current_time >= start:
        return current_day in active_days
    if current_time < end:
        previous_day = (current_day - 1) % 7
        return previous_day in active_days
    return False
