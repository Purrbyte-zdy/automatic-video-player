from datetime import datetime

from loguru import logger
from selenium.webdriver.remote.webdriver import WebDriver

from core.config import load_settings
from core.player.selenium_player import SeleniumPlayer
from core.source.cctv import news_date


class Play:
    def __init__(self, force_mode: bool = False) -> None:
        settings = load_settings()
        self._player = SeleniumPlayer(browser_name=settings["browser_name"])
        self.force_mode = force_mode

    @property
    def driver(self) -> WebDriver | None:
        return self._player.driver

    @property
    def format_cctv_time(self) -> str:
        return news_date(datetime.now())

    def open_page(self) -> bool:
        try:
            self._player.play_cctv_news()
            return True
        except Exception as exc:
            logger.exception("CCTV 新闻30分 playback failed: {}", exc)
            try:
                self._player.save_failure_screenshot()
            except Exception as screenshot_error:
                logger.exception("Cannot save playback failure screenshot: {}", screenshot_error)
            return False
        finally:
            self._player.close()

    def exit_playing(self) -> None:
        self._player.close()
