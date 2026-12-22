"""python -m capture <flow> [steps...]

flows: jd | oma | future | website | account | explore | fetch-audio | fetch-screens | pack-screens
"""
from __future__ import annotations

import importlib
import sys

FLOWS = {"jd": "capture.flows.jd", "oma": "capture.flows.oma", "future": "capture.flows.future",
         "website": "capture.flows.website", "account": "capture.account", "explore": "capture.explore"}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd in FLOWS:
        importlib.import_module(FLOWS[cmd]).main(rest)
    elif cmd in ("fetch-audio", "fetch-screens", "pack-screens"):
        from capture import fetch
        fetch.main([cmd, *rest])
    else:
        raise SystemExit(f"unknown command '{cmd}'.\n{__doc__}")


if __name__ == "__main__":
    main()
