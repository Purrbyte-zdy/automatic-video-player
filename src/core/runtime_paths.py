import sys
from pathlib import Path

from PySide6.QtCore import QObject, Slot

SOURCE_ROOT = Path(__file__).resolve().parents[1]
RESOURCE_ROOT = Path(getattr(sys, "_MEIPASS", SOURCE_ROOT.parent))
APP_DATA_ROOT = (
    Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else SOURCE_ROOT.parent
)
CONFIGS_PATH = APP_DATA_ROOT / "configs"
LOGS_PATH = APP_DATA_ROOT / "logs"
SCREENSHOTS_PATH = LOGS_PATH / "screenshots"
DRIVER_PATH = APP_DATA_ROOT / "drivers"
QML_PATH = RESOURCE_ROOT / "src" / "ui" / "qml"


class RuntimePathManager(QObject):
    @Slot(str, result=str)
    def root(self, path_name: str) -> str:
        return (APP_DATA_ROOT / path_name).resolve().as_uri()

    @Slot(str, result=str)
    def assets(self, path_name: str) -> str:
        return (RESOURCE_ROOT / "assets" / path_name).resolve().as_uri()

    @Slot(str, result=str)
    def images(self, path_name: str) -> str:
        return (RESOURCE_ROOT / "assets" / "images" / path_name).resolve().as_uri()
