from datetime import datetime, time

from night_light_mini.scheduler import is_schedule_active


def test_daytime_schedule_inside_and_outside():
    days = {0}  # Monday
    assert is_schedule_active(datetime(2026, 12, 21, 10, 0), time(8, 0), time(17, 0), days)
    assert not is_schedule_active(datetime(2026, 12, 21, 7, 59), time(8, 0), time(17, 0), days)
    assert not is_schedule_active(datetime(2026, 12, 22, 10, 0), time(8, 0), time(17, 0), days)


def test_overnight_schedule_continues_into_next_day():
    monday = {0}
    assert is_schedule_active(datetime(2026, 12, 21, 22, 0), time(20, 0), time(7, 0), monday)
    assert is_schedule_active(datetime(2026, 12, 22, 6, 59), time(20, 0), time(7, 0), monday)
    assert not is_schedule_active(datetime(2026, 12, 22, 7, 0), time(20, 0), time(7, 0), monday)


def test_empty_days_and_equal_times_are_inactive():
    now = datetime(2026, 12, 21, 12, 0)
    assert not is_schedule_active(now, time(8, 0), time(17, 0), set())
    assert not is_schedule_active(now, time(8, 0), time(8, 0), {0})
