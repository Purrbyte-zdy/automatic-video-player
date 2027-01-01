from typing import Any


def __getattr__(name: str) -> Any:
    if name == "AppCentral":
        from ui.python.central import AppCentral

        return AppCentral
    if name == "PathManager":
        from directories import PathManager

        return PathManager
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
