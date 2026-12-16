"""The plugin's own symbolic icon: headphones with a bolt, shown while the
AirPods charge.

Icon themes have headphones but none that says "charging", and a card item
names its icon by theme name. So the plugin puts its icon into the user's
``hicolor`` theme (``$XDG_DATA_HOME/icons/hicolor/scalable/status``), where
GTK and Qt find it under any theme and recolour it like every other
``-symbolic`` icon. Files are only written when missing or different.
"""
from __future__ import annotations

import logging
import os
from importlib import resources
from pathlib import Path

log = logging.getLogger(__name__)

CHARGING = "blueferry-airpods-charging-symbolic"
DEFAULT = "audio-headphones"


def item_icon(charging: bool) -> str:
    """The card item's icon: the theme's headphones, or the plugin's
    headphones with a bolt while a pod charges."""
    return CHARGING if charging else DEFAULT


def names() -> list[str]:
    return [CHARGING]


def _data_home() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")


def install(data_home: Path | None = None) -> list[Path]:
    """Copy the icons into the user's hicolor theme; returns what was written.

    Never raises: without the icons the clients show their placeholder.
    """
    base = (data_home or _data_home()) / "icons" / "hicolor"
    target = base / "scalable" / "status"
    written: list[Path] = []
    try:
        source = resources.files("blueferry_airpods") / "icons"
        target.mkdir(parents=True, exist_ok=True)
        for name in names():
            data = (source / f"{name}.svg").read_bytes()
            path = target / f"{name}.svg"
            if path.is_file() and path.read_bytes() == data:
                continue
            temporary = path.with_name(path.name + ".tmp")
            temporary.write_bytes(data)
            os.replace(temporary, path)
            written.append(path)
        if written:
            # Icon themes notice new files by the theme directory's mtime.
            os.utime(base)
    except OSError as error:
        log.info("could not install the AirPods icons: %s", type(error).__name__)
    return written
