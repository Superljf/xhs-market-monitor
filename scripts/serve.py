#!/usr/bin/env python3
"""Serve the monitor page locally, with optional refresh API."""

from __future__ import annotations

import argparse
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
NOTES_PATH = ROOT / "data" / "notes.json"

sys.path.insert(0, str(ROOT))


def _json_bytes(payload: dict, status: int = 200) -> tuple[int, bytes, str]:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    return status, body, "application/json; charset=utf-8"


def _read_snapshot() -> dict:
    if not NOTES_PATH.exists():
        return {
            "snapshot_at": "",
            "timezone": "Asia/Shanghai",
            "disclaimer": "",
            "notes": [],
        }
    return json.loads(NOTES_PATH.read_text(encoding="utf-8"))


def _refresh_snapshot() -> dict:
    from dotenv import load_dotenv

    from collectors.merge import write_snapshot
    from collectors.paid_api import fetch_notes

    load_dotenv(ROOT / ".env")
    notes = fetch_notes()
    write_snapshot(notes)
    return _read_snapshot()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB), **kwargs)

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/snapshot":
            status, body, ctype = _json_bytes({"ok": True, "data": _read_snapshot()})
            self._send(status, body, ctype)
            return
        if path == "/api/health":
            status, body, ctype = _json_bytes({"ok": True, "service": "xhs-market-monitor"})
            self._send(status, body, ctype)
            return
        super().do_GET()

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path != "/api/refresh":
            self.send_error(404, "Not Found")
            return
        try:
            data = _refresh_snapshot()
            status, body, ctype = _json_bytes(
                {"ok": True, "message": f"已刷新 {len(data.get('notes') or [])} 条", "data": data}
            )
            self._send(status, body, ctype)
        except Exception as exc:  # noqa: BLE001 — return API error to UI
            # ConfigError and request errors both surface as readable messages.
            from collectors.paid_api import ConfigError

            status_code = 400 if isinstance(exc, ConfigError) else 502
            status, body, ctype = _json_bytes({"ok": False, "error": str(exc)}, status=status_code)
            self._send(status, body, ctype)

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        sys.stderr.write("%s - %s\n" % (self.address_string(), format % args))


def main() -> int:
    parser = argparse.ArgumentParser(description="本地打开舆论监测页（支持一键刷新）")
    parser.add_argument("--port", type=int, default=4173)
    args = parser.parse_args()
    os.chdir(WEB)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"监测页：http://127.0.0.1:{args.port}/")
    print("刷新接口：POST /api/refresh （需配置 .env）")
    print("这是舆论观察，不是投资建议。按 Ctrl+C 结束。")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
