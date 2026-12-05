#!/usr/bin/env python3
"""Local dashboard server for the Starlink Africa Decision Engine.

Standard library only. Serves dashboard/index.html at / and the
engine's own computed data at /data.json, read live from
results/engine/dashboard_data.json so the dashboard can never drift
from the Python simulator, which is the source of record.

Run from the repo root: .venv/bin/python dashboard/server.py
Then open http://127.0.0.1:8765 in a browser. Ctrl C stops it.
"""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "results" / "engine" / "dashboard_data.json"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (HERE / "index.html").read_bytes()
            ctype = "text/html; charset=utf-8"
        elif self.path == "/data.json":
            body = json.dumps(json.loads(DATA.read_text())).encode()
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
