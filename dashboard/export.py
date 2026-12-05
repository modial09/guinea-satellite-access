#!/usr/bin/env python3
"""Build a self contained snapshot of the dashboard.

Writes dashboard/dist/index.html: the same page the server serves,
with the current engine payload inlined into it, so the file can be
opened on its own with no server and no network. It is a snapshot,
not a live page: the numbers are the engine outputs at the moment
this script runs. Rerun it after rerunning the engine to refresh.
The live route stays dashboard/server.py.

Run from the repo root: .venv/bin/python dashboard/export.py
"""

import json
from pathlib import Path

from server import HERE, build_payload


def main() -> None:
    page = (HERE / "index.html").read_text(encoding="utf-8")
    payload_obj = build_payload()
    payload = json.dumps(payload_obj)
    inline = "<script>window.__DASHBOARD_DATA__ = " + payload + ";</script>\n<script>"
    if "<script>" not in page:
        raise SystemExit("dashboard/index.html has no script block to inline into")
    out = page.replace("<script>", inline, 1)
    dist = HERE / "dist"
    dist.mkdir(exist_ok=True)
    target = dist / "index.html"
    target.write_text(out, encoding="utf-8")
    print("Wrote", target, "with data generated", payload_obj.get("generated"))


if __name__ == "__main__":
    main()
