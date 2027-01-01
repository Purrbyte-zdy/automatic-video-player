from datetime import datetime

from core.scheduler import ScheduleService


def test_schedule_fires_once_inside_time_window():
    scheduler = ScheduleService()
    schedule = {
        "schedule": [
            {
                "weekday": "Monday",
                "videoType": "News",
                "subject": "CCTV_xw30f",
                "startTime": [[6, 40], [7, 0]],
                "enabled": True,
            }
        ]
    }

    assert scheduler.due_task(schedule, datetime(2026, 6, 1, 6, 45)) is not None
    assert scheduler.due_task(schedule, datetime(2026, 6, 1, 6, 45)) is None


def test_disabled_and_out_of_window_tasks_do_not_fire():
    scheduler = ScheduleService()
    task = {
        "weekday": "Monday",
        "videoType": "News",
        "subject": "CCTV_xw30f",
        "startTime": [[6, 40], [7, 0]],
        "enabled": False,
    }

    assert scheduler.due_task({"schedule": [task]}, datetime(2026, 6, 1, 6, 45)) is None
    task["enabled"] = True
    assert scheduler.due_task({"schedule": [task]}, datetime(2026, 6, 1, 7, 1)) is None


def test_overnight_window_is_deduplicated_by_start_date():
    scheduler = ScheduleService()
    task = {
        "weekday": "Monday",
        "videoType": "News",
        "subject": "CCTV_xw30f",
        "startTime": [[23, 50], [0, 20]],
        "enabled": True,
    }

    assert scheduler.due_task({"schedule": [task]}, datetime(2026, 6, 2, 0, 5)) is not None
    assert scheduler.due_task({"schedule": [task]}, datetime(2026, 6, 2, 0, 10)) is None
