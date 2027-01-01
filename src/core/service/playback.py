from collections.abc import Callable
from dataclasses import dataclass

from loguru import logger

from core.config import load_settings
from core.player.selenium_player import SeleniumPlayer


@dataclass(frozen=True)
class PlaybackResult:
    success: bool
    message: str


class PlaybackService:
    def __init__(self, player_factory: Callable[..., SeleniumPlayer] = SeleniumPlayer) -> None:
        self.player_factory = player_factory

    def play_news(self) -> PlaybackResult:
        try:
            settings = load_settings()
        except ValueError as exc:
            logger.error("Playback configuration error: {}", exc)
            return PlaybackResult(False, str(exc))

        last_error = "Playback failed."
        for attempt in range(1, settings["retry_count"] + 1):
            player: SeleniumPlayer | None = None
            playback_succeeded = False
            cleanup_error: Exception | None = None
            try:
                logger.info(
                    "Starting CCTV 新闻30分 playback (attempt {}/{})",
                    attempt,
                    settings["retry_count"],
                )
                player = self.player_factory(browser_name=settings["browser_name"])
                player.play_cctv_news()
                playback_succeeded = True
            except Exception as exc:
                last_error = (
                    f"CCTV 新闻30分播放失败（第 {attempt}/{settings['retry_count']} 次）：{exc}"
                )
                logger.exception("{}", last_error)
                if player is not None:
                    try:
                        screenshot = player.save_failure_screenshot()
                        if screenshot:
                            last_error = f"{last_error} 截图：{screenshot}"
                    except Exception as screenshot_error:
                        logger.exception(
                            "Cannot save playback failure screenshot: {}", screenshot_error
                        )
            finally:
                if player is not None:
                    try:
                        player.close()
                    except Exception as exc:
                        logger.exception("Browser driver cleanup failed: {}", exc)
                        cleanup_error = exc
            if playback_succeeded and cleanup_error is None:
                return PlaybackResult(True, "CCTV 新闻30分播放完成。")
            if playback_succeeded:
                last_error = f"播放成功，但浏览器清理失败：{cleanup_error}"
                break
        return PlaybackResult(False, last_error)
