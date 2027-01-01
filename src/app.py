import sys

from loguru import logger
from PySide6.QtWidgets import QApplication

from core import AppCentral
from core.config import load_schedule, load_settings
from core.runtime_paths import LOGS_PATH, QML_PATH
from RinUI import RinUIWindow


def configure_logging() -> str:
    try:
        LOGS_PATH.mkdir(parents=True, exist_ok=True)
        logger.add(
            LOGS_PATH / "AVP_{time:YYYYMMDD}.log",
            rotation="4 MB",
            retention="7 days",
            level="DEBUG",
        )
    except OSError as exc:
        logger.error("Cannot write log files to {}: {}", LOGS_PATH, exc)
        return f"日志目录不可写（{LOGS_PATH}）：{exc}"
    return ""


if __name__ == "__main__":
    logger.info("App started.")
    logging_warning = configure_logging()
    if "--smoke-test" in sys.argv:
        load_settings()
        load_schedule()
        if not (QML_PATH / "app.qml").is_file():
            raise SystemExit(f"QML application resource not found: {QML_PATH / 'app.qml'}")
        sys.exit(0)
    app = QApplication(sys.argv)
    gallery = RinUIWindow()
    instance = AppCentral()
    instance.setup_qml_context(gallery)
    if logging_warning:
        instance._set_status(logging_warning)
    gallery.load(str(QML_PATH / "app.qml"))
    app.exec()
    logger.info("App ended.")
