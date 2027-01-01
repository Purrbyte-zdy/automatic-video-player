from collections.abc import Callable

from PySide6.QtCore import QObject, QTimer


def start_playing(
    parent: QObject, callback: Callable[[], None], interval_ms: int = 15_000
) -> QTimer:
    timer = QTimer(parent)
    timer.setInterval(interval_ms)
    timer.timeout.connect(callback)
    timer.start()
    return timer
