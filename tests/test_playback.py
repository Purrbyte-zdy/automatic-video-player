from datetime import datetime

import pytest
from selenium.common.exceptions import TimeoutException

from core.player import selenium_player
from core.player.news import PlayNews
from core.service.playback import PlaybackService


class FakeElement:
    text = "新闻30分 完整版"

    def __init__(self, click_callback=None):
        self.click_callback = click_callback

    def click(self):
        if self.click_callback:
            self.click_callback()


class FakeDriver:
    window_handles = ["main"]

    def __init__(self):
        self.paused = True
        self.ended = True
        self.closed = False
        self.fullscreen = False
        self.video = FakeElement()
        self.play_button = FakeElement(lambda: setattr(self, "paused", False))
        self.switch_to = self

    def get(self, url):
        assert url == "https://tv.cctv.com/lm/xw30f/"

    def maximize_window(self):
        pass

    def execute_script(self, script, *_args):
        if "readyState" in script and "document" in script:
            return "complete"
        if "readyState >= 2" in script:
            return True
        if "arguments[0].paused" in script:
            return not self.paused
        if "arguments[0].ended" in script:
            return self.ended
        if "document.fullscreenElement" in script:
            return self.fullscreen
        if "arguments[0].play()" in script:
            self.paused = False
        return None

    def find_element(self, by, value):
        assert by == selenium_player.By.TAG_NAME
        assert value == "video"
        return self.video

    def save_screenshot(self, _path):
        return True

    def quit(self):
        self.closed = True

    def window(self, _handle):
        pass


def test_selenium_player_waits_for_video_and_closes_driver(monkeypatch):
    driver = FakeDriver()
    fullscreen_attempts = []
    monkeypatch.setattr(
        selenium_player.SeleniumPlayer,
        "enter_fullscreen",
        lambda self: fullscreen_attempts.append(self.driver.paused),
    )
    monkeypatch.setattr(
        selenium_player,
        "WebDriverWait",
        lambda current, _timeout: type(
            "Wait", (), {"until": lambda _, condition: condition(current)}
        )(),
    )
    monkeypatch.setattr(
        selenium_player.expected,
        "element_to_be_clickable",
        lambda _locator: lambda _driver: driver.play_button,
    )
    player = selenium_player.SeleniumPlayer(driver_factory=lambda: driver)

    player.play_cctv_news()
    player.close()

    assert driver.paused is False
    assert fullscreen_attempts == [False]
    assert driver.closed


def test_fullscreen_uses_player_shortcut_and_waits_for_fullscreen(monkeypatch):
    driver = FakeDriver()
    player = selenium_player.SeleniumPlayer(driver_factory=lambda: driver)
    pressed_keys = []

    def press_key(key):
        pressed_keys.append(key)
        if pressed_keys == ["f", "shift", "f"]:
            driver.fullscreen = True

    class ImmediateWait:
        def __init__(self, _driver, _timeout, _poll_frequency):
            pass

        def until(self, condition):
            if not condition(driver):
                raise TimeoutException("fullscreen did not activate")

    monkeypatch.setattr(selenium_player, "press_and_release", press_key)
    monkeypatch.setattr(selenium_player, "WebDriverWait", ImmediateWait)

    assert player.enter_fullscreen()
    assert pressed_keys == ["f", "shift", "f"]


def test_playback_retries_and_cleans_up(monkeypatch):
    monkeypatch.setattr(
        "core.service.playback.load_settings",
        lambda: {"browser_name": "Firefox", "retry_count": 2},
    )
    players = []

    class Player:
        def __init__(self, **_kwargs):
            self.closed = False
            self.attempt = len(players) + 1
            players.append(self)

        def play_cctv_news(self):
            if self.attempt == 1:
                raise RuntimeError("test failure")

        def save_failure_screenshot(self):
            return "logs/screenshots/failure.png"

        def close(self):
            self.closed = True

    result = PlaybackService(player_factory=Player).play_news()

    assert result.success
    assert len(players) == 2
    assert all(player.closed for player in players)


def test_cctv_date_uses_previous_day_before_edition(monkeypatch):
    from core.source.cctv import news_date

    assert news_date(datetime(2026, 6, 1, 8, 0)) == "20260531"


def test_legacy_player_startup_failure_is_visible_and_driver_is_closed(monkeypatch, tmp_path):
    driver = FakeDriver()
    (tmp_path / "settings.json").write_text('{"browser_name": "Firefox"}', encoding="utf-8")
    monkeypatch.setattr("core.player.news.CONFIGS_PATH", tmp_path)
    monkeypatch.setattr("core.player.news.webdriver.Firefox", lambda: driver)

    def fail_maximize():
        raise RuntimeError("bad window")

    monkeypatch.setattr(driver, "maximize_window", fail_maximize)
    with pytest.raises(RuntimeError, match="bad window"):
        PlayNews()

    assert driver.closed
