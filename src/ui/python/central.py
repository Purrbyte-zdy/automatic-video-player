import os
import sys
from datetime import datetime
from typing import Any, Protocol

from loguru import logger
from PySide6.QtCore import Property, QObject, QThread, Signal, Slot
from PySide6.QtWidgets import QApplication

from core.config import ConfigError, load_schedule, load_settings
from core.runtime_paths import DRIVER_PATH, QML_PATH, RuntimePathManager
from core.scheduler import ScheduleService
from core.service.playback import PlaybackService
from core.timer.start_playing import start_playing


class QmlContextWindow(Protocol):
    engine: Any


class PlaybackThread(QThread):
    playback_finished = Signal(bool, str)

    def run(self) -> None:
        result = PlaybackService().play_news()
        self.playback_finished.emit(result.success, result.message)


class AppCentral(QObject):
    _instance: "AppCentral | None" = None
    initialized = Signal()
    schedule_changed = Signal()
    status_changed = Signal()

    def __init__(self) -> None:  # 初始化
        super().__init__()

        if AppCentral._instance is not None:
            raise RuntimeError("AppCentral is a singleton. Use AppCentral.instance() instead.")
        AppCentral._instance = self

        self.app_instance = QApplication.instance()
        self.path_manager = RuntimePathManager()
        self._schedule_model: list[dict[str, Any]] = []
        self._status_message = ""
        self._play_thread: PlaybackThread | None = None
        self._schedule_service = ScheduleService()
        self._load_schedule()
        self._scheduler = start_playing(self, self.check_schedule)
        logger.info("AppCentral initialization completed.")

    @Slot()
    def init(self) -> None:
        self._continue_init()

    def _continue_init(self) -> None:
        self.initialized.emit()  # 发送信号
        logger.info("Initialization completed.")

    def setup_qml_context(self, window: QmlContextWindow) -> None:
        context = window.engine.rootContext()
        window.engine.addImportPath(QML_PATH)
        context.setContextProperty("AppCentral", self)
        context.setContextProperty("PathManager", self.path_manager)

    @Property("QVariantList", notify=schedule_changed)
    def schedule_model(self) -> list[dict[str, Any]]:
        return self._schedule_model

    @Property(str, notify=status_changed)
    def status_message(self) -> str:
        return self._status_message

    def _set_status(self, message: str) -> None:
        self._status_message = message
        self.status_changed.emit()

    def _load_schedule(self) -> None:
        try:
            load_settings()
            config = load_schedule()
            self._schedule_model = [
                {
                    "program": "CCTV 新闻30分"
                    if task.get("subject") == "CCTV_xw30f"
                    else task.get("subject", "未命名节目"),
                    "weekday": task["weekday"],
                    "time": f"{task['startTime'][0][0]:02d}:{task['startTime'][0][1]:02d}–"
                    f"{task['startTime'][1][0]:02d}:{task['startTime'][1][1]:02d}",
                    "enabled": task.get("enabled", True),
                }
                for task in config["schedule"]
                if task.get("videoType") == "News" and task.get("subject") == "CCTV_xw30f"
            ]
            self.schedule_changed.emit()
            if not self._status_message:
                self._set_status("就绪")
        except ConfigError as exc:
            logger.error("Schedule configuration error: {}", exc)
            self._schedule_model = []
            self.schedule_changed.emit()
            self._set_status(f"配置错误：{exc}")

    @Slot()
    def check_schedule(self) -> None:
        try:
            task = self._schedule_service.due_task(load_schedule(), datetime.now())
        except ConfigError as exc:
            logger.error("Schedule configuration error: {}", exc)
            self._set_status(f"配置错误：{exc}")
            return
        if task is not None:
            logger.info("Scheduled CCTV news playback is due.")
            self._start_playback()

    def _start_playback(self) -> None:
        if self._play_thread is not None and self._play_thread.isRunning():
            logger.info("Playback is already running; ignoring duplicate trigger.")
            return
        self._set_status("正在启动浏览器并播放 CCTV 新闻30分…")
        thread = PlaybackThread(self)
        thread.playback_finished.connect(self._playback_finished)
        thread.finished.connect(thread.deleteLater)
        self._play_thread = thread
        thread.start()

    @Slot(bool, str)
    def _playback_finished(self, success: bool, message: str) -> None:
        self._set_status(message if success else f"播放失败：{message}")
        self._play_thread = None

    @Slot()
    def force_play(self) -> None:
        self._start_playback()

    @Slot()
    def normal_play(self) -> None:
        self._start_playback()

    @Slot(str)
    def video_type_changed(self, new_type: str) -> None:
        logger.info("Selected program type is fixed to CCTV news for the current MVP: {}", new_type)

    @Slot()
    def new_timeline(self) -> None:
        logger.warning("Additional timelines are not available in the MVP.")

    @Slot()
    def open_github(self) -> None:
        import webbrowser

        webbrowser.open("https://github.com/Purrbyte-zdy/automatic-video-player")

    @Slot()
    def open_driver_folder(self) -> None:

        DRIVER_PATH.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(DRIVER_PATH)
        else:
            logger.info("Driver folder: {}", DRIVER_PATH)

    @Slot(str)
    def set_browser_driver_name(self, driver_name: str) -> None:
        logger.info("Driver name setting retained for compatibility: {}", driver_name)

    @Slot(int, int, int)
    def set_time(self, hour: int, minute: int, time_type: int) -> None:
        logger.info(
            "Schedule time editing is not available in the MVP: {}:{:02d}, type {}",
            hour,
            minute,
            time_type,
        )
