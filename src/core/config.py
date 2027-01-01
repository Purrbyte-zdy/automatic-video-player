import json
from pathlib import Path
from typing import Any

from core.runtime_paths import CONFIGS_PATH, RESOURCE_ROOT

DEFAULT_SETTINGS: dict[str, Any] = {
    "config_version": "1.0.1",
    "app_version": "0.1.0",
    "first_launch": True,
    "driver_name": "geckodriver",
    "browser_name": "Firefox",
    "retry_count": 2,
}

DEFAULT_SCHEDULE: dict[str, Any] = {
    "version": "1.0.0",
    "schedule": [
        {
            "weekday": day,
            "videoType": "News",
            "subject": "CCTV_xw30f",
            "startTime": [[6, 40], [7, 0]],
            "endTime": [[7, 15], 30],
            "closingMethod": "static",
            "enabled": True,
        }
        for day in (
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        )
    ],
}


class ConfigError(ValueError):
    """Raised when an application configuration file is invalid."""


def _read_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ConfigError(f"Cannot create configuration directory {path.parent}: {exc}") from exc
    if not path.exists():
        bundled_path = RESOURCE_ROOT / "configs" / path.name
        try:
            if path.parent == CONFIGS_PATH and bundled_path.is_file():
                source = bundled_path.read_text(encoding="utf-8")
            else:
                source = json.dumps(default, indent=2)
            path.write_text(source, encoding="utf-8")
        except OSError as exc:
            raise ConfigError(f"Cannot create configuration file {path}: {exc}") from exc
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Cannot read configuration file {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ConfigError(f"Configuration file {path} must contain a JSON object.")
    return value


def load_settings(path: Path | None = None) -> dict[str, Any]:
    settings = _read_json(path or CONFIGS_PATH / "settings.json", DEFAULT_SETTINGS)
    merged = {**DEFAULT_SETTINGS, **settings}
    if not isinstance(merged["browser_name"], str) or merged["browser_name"] not in {
        "Firefox",
        "Chrome",
        "Edge",
        "Safari",
    }:
        raise ConfigError("settings.json: browser_name must be Firefox, Chrome, Edge, or Safari.")
    if type(merged["retry_count"]) is not int or not 1 <= merged["retry_count"] <= 3:
        raise ConfigError("settings.json: retry_count must be an integer from 1 to 3.")
    return merged


def _is_time(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) == 2
        and all(isinstance(part, int) for part in value)
        and 0 <= value[0] <= 23
        and 0 <= value[1] <= 59
    )


def load_schedule(path: Path | None = None) -> dict[str, Any]:
    schedule = _read_json(path or CONFIGS_PATH / "schedule.json", DEFAULT_SCHEDULE)
    entries = schedule.get("schedule")
    if not isinstance(entries, list):
        raise ConfigError("schedule.json: schedule must be a list.")
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            raise ConfigError(f"schedule.json: schedule[{index}] must be an object.")
        weekday = entry.get("weekday")
        if not isinstance(weekday, str) or weekday not in {
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday",
        }:
            raise ConfigError(f"schedule.json: schedule[{index}].weekday is invalid.")
        if not isinstance(entry.get("enabled", True), bool):
            raise ConfigError(f"schedule.json: schedule[{index}].enabled must be true or false.")
        start = entry.get("startTime")
        if not isinstance(start, list) or len(start) != 2 or not all(_is_time(x) for x in start):
            raise ConfigError(
                f"schedule.json: schedule[{index}].startTime must contain two HH:MM values."
            )
    for entry in entries:
        entry.setdefault("enabled", True)
    return schedule
