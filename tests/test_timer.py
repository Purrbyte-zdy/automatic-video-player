from datetime import datetime

from core.timer import Timer


def test_time_delta_uses_days_and_minutes(monkeypatch):
    class FixedDatetime:
        @staticmethod
        def now():
            return datetime(2026, 1, 1, 12, 0, 0)

    monkeypatch.setattr("core.timer.datetime", FixedDatetime)

    assert Timer.time(delta=1, minute=30) == (2025, 12, 31, "Wednesday", 11, 30, 0)
