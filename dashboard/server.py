#!/usr/bin/env python3
"""Local dashboard server for the Starlink Africa Decision Engine.

Standard library only. Serves dashboard/index.html at / and one
combined data payload at /data.json. The payload is assembled live on
every request from the engine's own output files, so the dashboard
can never drift from the Python engine, which is the source of
record:

- results/engine/dashboard_data.json (simulator scenarios, Guinea
  cap tests and Guinea prices, written by src/engine/simulator.py);
- results/engine/country_engine_outputs.csv (the funnel pool for
  every market the country engine could compute);
- results/engine/baseline_paths.csv (the do nothing path: the latest
  subscriber count carried forward three years);
- results/engine/first_month_cap_test.csv (first month cap rows for
  Guinea and Ghana);
- data/engine/country_inputs.csv (one row per market: stage of
  entry, launch date, kit and monthly price, latest count).

No number is stored in this file or in the page. If a market or a
figure is missing from those files, the page says so in plain words
instead of filling the gap.

Run from the repo root: .venv/bin/python dashboard/server.py
Then open http://127.0.0.1:8765 in a browser. Ctrl C stops it.
For a self contained snapshot page, run:
.venv/bin/python dashboard/export.py
"""

import csv
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ENGINE = ROOT / "results" / "engine"
INPUTS = ROOT / "data" / "engine" / "country_inputs.csv"


def _number(value):
    """Return an int or float for numeric text, else the text or None."""
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return text


def _rows(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return [{key: _number(val) for key, val in row.items()}
                for row in csv.DictReader(handle)]


def build_payload():
    """Assemble every view's data from the engine output files."""
    dash = json.loads((ENGINE / "dashboard_data.json").read_text())
    markets = []
    for row in _rows(INPUTS):
        markets.append({key: row.get(key) for key in (
            "country", "iso3", "role", "status", "launch_date",
            "households", "household_size", "gdp_per_capita_usd",
            "electricity_access_pct", "internet_use_pct",
            "account_pct", "mobile_money_pct", "kit_usd", "monthly_usd",
            "price_basis", "subscribers_latest", "subscribers_date",
            "months_since_launch")})
    return {
        "generated": dash.get("generated"),
        "source": dash.get("source"),
        "guinea_prices": dash.get("guinea_prices"),
        "scenarios": dash.get("scenarios", []),
        "cap_tests": dash.get("cap_tests", []),
        "markets": markets,
        "engine_outputs": _rows(ENGINE / "country_engine_outputs.csv"),
        "baseline_paths": _rows(ENGINE / "baseline_paths.csv"),
        "first_month_cap_rows": _rows(ENGINE / "first_month_cap_test.csv"),
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (HERE / "index.html").read_bytes()
            ctype = "text/html; charset=utf-8"
        elif self.path == "/data.json":
            body = json.dumps(build_payload()).encode()
            ctype = "application/json"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
