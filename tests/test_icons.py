"""The charging icon the plugin puts into the user's hicolor theme."""
from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from blueferry.plugin_api.surfaces import icon_name

from blueferry_airpods import icons


def test_the_icon_names_are_ones_blueferry_accepts() -> None:
    assert icons.item_icon(False) == "audio-headphones"
    assert icons.item_icon(True) == "blueferry-airpods-charging-symbolic"
    assert icons.names() == [icons.CHARGING]
    # BlueFerry drops icon names it does not accept.
    assert all(icon_name(name) == name for name in (icons.CHARGING, icons.DEFAULT))


def test_install_writes_a_parseable_icon_once(tmp_path: Path) -> None:
    (path,) = icons.install(tmp_path)
    assert path == (tmp_path / "icons" / "hicolor" / "scalable" / "status"
                    / f"{icons.CHARGING}.svg")
    root = ET.parse(path).getroot()
    assert root.tag.endswith("svg") and root.get("viewBox") == "0 0 16 16"
    assert not list(path.parent.glob("*.tmp"))
    # An unchanged file is left alone, a different one is replaced.
    assert icons.install(tmp_path) == []
    path.write_text("old", encoding="utf-8")
    assert icons.install(tmp_path) == [path]


def test_install_never_raises(tmp_path: Path) -> None:
    blocker = tmp_path / "icons"
    blocker.write_text("a file where the folder should be", encoding="utf-8")
    assert icons.install(tmp_path) == []
