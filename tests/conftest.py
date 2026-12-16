"""Keep tests away from the user's configuration, cache and buses."""
from __future__ import annotations

import os

from blueferry_plugin_kit.testing import isolate_environment

# No test may reach a real bus: BlueZ and the session bus are faked.
isolate_environment("blueferry-airpods-tests-", bus_name="blueferry-airpods-tests")
os.environ["DBUS_SYSTEM_BUS_ADDRESS"] = "unix:path=/nonexistent/blueferry-airpods-tests-system"

# The card assertions are in English; one test switches to German.
for _variable in ("LC_ALL", "LC_MESSAGES", "LANGUAGE"):
    os.environ.pop(_variable, None)
os.environ["LANG"] = "C.UTF-8"


def _allow_glance() -> None:
    """Let the kit's strict host accept the ``glance`` key of plugin API 1.7.

    The kit (0.4.1) checks replies against plugin API 1.6, where a card item
    has exactly five keys. Until a kit release knows 1.7, check the glance
    here (a short plain string) and hand the rest to the kit unchanged; the
    items the tests get back keep their glance.
    """
    import json

    from blueferry_plugin_kit.testing import host

    strict = host.check_card

    def check_card(reply: str) -> list[dict]:
        data = json.loads(reply)
        glances: dict[str, str] = {}
        for item in data.get("items", []) if isinstance(data, dict) else []:
            if isinstance(item, dict) and "glance" in item:
                glance = item.pop("glance")
                if not isinstance(glance, str) or not 0 < len(glance) <= 20 or "\n" in glance:
                    raise host.SpecViolation(f"glance: {glance!r}")
                glances[str(item.get("id"))] = glance
        items = strict(json.dumps(data))
        for item in items:
            if item["id"] in glances:
                item["glance"] = glances[item["id"]]
        return items

    host.check_card = check_card


_allow_glance()
