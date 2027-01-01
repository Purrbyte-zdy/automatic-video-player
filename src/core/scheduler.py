from datetime import datetime, timedelta
from typing import Any


def _minutes(value: list[int]) -> int:
    return value[0] * 60 + value[1]


class ScheduleService:
    def __init__(self) -> None:
        self._played_dates: set[tuple[str, str]] = set()

    def due_task(self, schedule: dict[str, Any], now: datetime) -> dict[str, Any] | None:
        minute_now = now.hour * 60 + now.minute
        for task in schedule.get("schedule", []):
            if (
                task.get("enabled", True)
                and task.get("videoType") == "News"
                and task.get("subject") == "CCTV_xw30f"
            ):
                start = task["startTime"]
                begin, end = map(_minutes, start)
                scheduled_date = now.date()
                if begin <= end:
                    in_window = begin <= minute_now <= end
                elif minute_now >= begin:
                    in_window = True
                elif minute_now <= end:
                    scheduled_date -= timedelta(days=1)
                    in_window = True
                else:
                    in_window = False

                if task.get("weekday") != scheduled_date.strftime("%A"):
                    continue
                identity = (scheduled_date.isoformat(), task["weekday"])
                if in_window and identity not in self._played_dates:
                    self._played_dates.add(identity)
                    return task
        return None
