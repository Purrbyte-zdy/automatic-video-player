from datetime import datetime, timedelta
from threading import Event
from typing import Any

from core.config import load_schedule


class Timer:
    config: dict[str, Any]
    start_time: datetime
    end_time: datetime
    weekday_name: str
    weekday_cfg: dict[str, Any]

    def __init__(self, force_mode: bool = False) -> None:
        self.force_mode = force_mode
        self.config = load_schedule()
        self.weekday_name = datetime.now().strftime("%A")
        self.weekday_cfg = next(
            (entry for entry in self.config["schedule"] if entry["weekday"] == self.weekday_name),
            {},
        )
        self.starting_time = self.weekday_cfg.get("startTime", [[0, 0], [0, 0]])
        end_time = self.weekday_cfg.get("endTime", [[23, 59], 0])
        end_hour, end_minute = end_time[0]
        self.start_time = datetime.now()
        self.end_time = self.start_time.replace(
            hour=end_hour, minute=end_minute, second=0, microsecond=0
        )

    @staticmethod
    def time(delta: int = 0, minute: int = 0) -> tuple[int, int, int, str, int, int, int]:
        dt = datetime.now() - timedelta(days=delta, minutes=minute)
        return dt.year, dt.month, dt.day, dt.strftime("%A"), dt.hour, dt.minute, dt.second

    def is_time_to_start(self) -> bool:
        now = datetime.now()
        current_minute = now.hour * 60 + now.minute
        start = self.starting_time
        start_minute = start[0][0] * 60 + start[0][1]
        end_minute = start[1][0] * 60 + start[1][1]
        return (
            start_minute <= current_minute <= end_minute
            if start_minute <= end_minute
            else (current_minute >= start_minute or current_minute <= end_minute)
        )

    def is_time_for_stop(self) -> bool:
        """
        Check time for stop.
        Return True when is time for stop.
        """
        return datetime.now() >= self.end_time

    @staticmethod
    def wait(second: float = 5) -> None:
        Event().wait(second)
