#!/usr/bin/env python3
"""Serve the monitor page locally, with sample-data refresh API."""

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
    """Refresh = append a new local demo batch; keep previous notes."""
    from collectors.merge import merge_notes, write_snapshot
    from collectors.sample_data import enrich_notes, generate_notes

    existing = enrich_notes(list((_read_snapshot().get("notes") or [])))
    incoming = generate_notes(count=15)
    merged = merge_notes(existing, incoming)
    write_snapshot(merged)
    data = _read_snapshot()
    data["_added"] = len(incoming)
    data["_total"] = len(merged)
    return data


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
            added = int(data.pop("_added", 0) or 0)
            total = int(data.pop("_total", len(data.get("notes") or [])) or 0)
            status, body, ctype = _json_bytes(
                {
                    "ok": True,
                    "message": f"新增 {added} 条，合计 {total} 条",
                    "data": data,
                }
            )
            self._send(status, body, ctype)
        except Exception as exc:  # noqa: BLE001
            status, body, ctype = _json_bytes({"ok": False, "error": str(exc)}, status=500)
            self._send(status, body, ctype)

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        sys.stderr.write("%s - %s\n" % (self.address_string(), format % args))


def main() -> int:
    parser = argparse.ArgumentParser(description="本地打开舆论监测页（刷新=更新样板数据）")
    parser.add_argument("--port", type=int, default=4173)
    args = parser.parse_args()
    os.chdir(WEB)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"监测页：http://127.0.0.1:{args.port}/")
    print("刷新：POST /api/refresh（追加本地样板，保留旧数据，不访问外网）")
    print("这是舆论观察，不是投资建议。按 Ctrl+C 结束。")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
