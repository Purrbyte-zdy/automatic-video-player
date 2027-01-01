import json

import pytest

from core.config import DEFAULT_SCHEDULE, ConfigError, load_schedule, load_settings


def test_missing_configuration_uses_writable_defaults(tmp_path):
    settings_path = tmp_path / "settings.json"
    schedule_path = tmp_path / "schedule.json"

    settings = load_settings(settings_path)
    schedule = load_schedule(schedule_path)

    assert settings["browser_name"] == "Firefox"
    assert settings_path.is_file()
    assert schedule == DEFAULT_SCHEDULE
    assert schedule_path.is_file()


def test_missing_packaged_configuration_is_copied_to_application_data(tmp_path, monkeypatch):
    resource_root = tmp_path / "resources"
    app_data = tmp_path / "app"
    bundled_configs = resource_root / "configs"
    bundled_configs.mkdir(parents=True)
    (bundled_configs / "settings.json").write_text('{"browser_name": "Chrome"}', encoding="utf-8")
    monkeypatch.setattr("core.config.RESOURCE_ROOT", resource_root)
    monkeypatch.setattr("core.config.CONFIGS_PATH", app_data / "configs")

    settings = load_settings()

    assert settings["browser_name"] == "Chrome"
    assert (app_data / "configs" / "settings.json").is_file()


def test_invalid_settings_have_readable_error(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"browser_name": "Unknown"}', encoding="utf-8")

    with pytest.raises(ConfigError, match="browser_name"):
        load_settings(path)


def test_invalid_schedule_time_has_readable_error(tmp_path):
    path = tmp_path / "schedule.json"
    path.write_text(
        json.dumps({"schedule": [{"weekday": "Monday", "startTime": "morning"}]}),
        encoding="utf-8",
    )

    with pytest.raises(ConfigError, match="startTime"):
        load_schedule(path)
