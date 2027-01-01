from collections.abc import Callable

from keyboard import press_and_release
from loguru import logger
from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as expected
from selenium.webdriver.support.ui import WebDriverWait

from core.runtime_paths import SCREENSHOTS_PATH
from core.source.cctv import CCTV_NEWS_URL, news_date

DriverFactory = Callable[[], WebDriver]


def create_driver(browser_name: str) -> WebDriver:
    factories: dict[str, DriverFactory] = {
        "Firefox": webdriver.Firefox,
        "Chrome": webdriver.Chrome,
        "Edge": webdriver.Edge,
        "Safari": webdriver.Safari,
    }
    try:
        return factories[browser_name]()
    except KeyError as exc:
        raise ValueError(f"Unsupported browser: {browser_name}") from exc


class SeleniumPlayer:
    def __init__(
        self,
        browser_name: str = "Firefox",
        driver_factory: DriverFactory | None = None,
        wait_seconds: int = 20,
    ) -> None:
        self.driver: WebDriver | None = (driver_factory or (lambda: create_driver(browser_name)))()
        self.wait_seconds = wait_seconds

    def play_cctv_news(self) -> None:
        driver = self.driver
        if driver is None:
            raise RuntimeError("The browser driver did not start.")
        driver.get(CCTV_NEWS_URL)
        wait = WebDriverWait(driver, self.wait_seconds)
        wait.until(
            lambda current: current.execute_script("return document.readyState") == "complete"
        )
        target = (
            f'//a[contains(., "新闻30分") and contains(., "{news_date()}") '
            'and .//i[contains(@class, "sql0")]]'
        )
        item = wait.until(expected.element_to_be_clickable((By.XPATH, target)))
        logger.info("Found CCTV 新闻30分 episode: {}", item.text.strip())
        initial_handles = set(driver.window_handles)
        item.click()
        wait.until(
            lambda current: (
                len(set(current.window_handles) - initial_handles) > 0
                or len(current.window_handles) == 1
            )
        )
        new_handles = set(driver.window_handles) - initial_handles
        if new_handles:
            driver.switch_to.window(next(iter(new_handles)))

        video = wait.until(lambda current: current.find_element(By.TAG_NAME, "video"))
        wait.until(
            lambda current: current.execute_script("return arguments[0].readyState >= 2;", video)
        )
        if not driver.execute_script("return !arguments[0].paused;", video):
            play_button = wait.until(
                expected.element_to_be_clickable(
                    (
                        By.CSS_SELECTOR,
                        "button[aria-label*='Play'], .vjs-big-play-button, .jw-icon-playback",
                    )
                )
            )
            play_button.click()
        driver.execute_script("arguments[0].play();", video)
        wait.until(lambda current: current.execute_script("return !arguments[0].paused;", video))
        logger.success("CCTV 新闻30分 playback started.")
        self.enter_fullscreen()
        wait.until(lambda current: current.execute_script("return arguments[0].ended;", video))
        logger.info("CCTV 新闻30分 playback completed.")

    def enter_fullscreen(self) -> bool:
        driver = self.driver
        if driver is None:
            return False

        fullscreen_active = (
            "return !!(document.fullscreenElement || "
            "document.webkitFullscreenElement || document.msFullscreenElement);"
        )
        for keys in (("f",), ("shift", "f")):
            try:
                for key in keys:
                    press_and_release(key)
                WebDriverWait(driver, 2, 0.1).until(
                    lambda current: current.execute_script(fullscreen_active)
                )
                logger.success("Video fullscreen enabled.")
                return True
            except TimeoutException:
                logger.warning("Fullscreen shortcut {} did not activate.", "+".join(keys))
        logger.warning("Video playback continues without fullscreen.")
        return False

    def save_failure_screenshot(self) -> str | None:
        if self.driver is None:
            return None
        SCREENSHOTS_PATH.mkdir(parents=True, exist_ok=True)
        path = SCREENSHOTS_PATH / f"playback-{datetime_stamp()}.png"
        if self.driver.save_screenshot(str(path)):
            logger.error("Playback screenshot saved to {}", path)
            return str(path)
        logger.warning("Browser did not save playback screenshot to {}", path)
        return None

    def close(self) -> None:
        if self.driver is not None:
            driver, self.driver = self.driver, None
            driver.quit()
            logger.info("Browser driver closed.")


def datetime_stamp() -> str:
    from datetime import datetime

    return datetime.now().strftime("%Y%m%d-%H%M%S-%f")
