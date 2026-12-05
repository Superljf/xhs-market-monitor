from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

TZ = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parents[1]
NOTES_PATH = ROOT / "data" / "notes.json"
SNAPSHOT_JS = ROOT / "web" / "snapshot.js"
DISCLAIMER = "本页是舆论观察，不是投资建议。数据为公开可见内容的抽样快照，不是某个板块的全量数据。"


def merge_notes(existing: list[dict[str, Any]], incoming: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Append incoming notes; keep old ones; skip duplicate ids."""
    seen = set()
    merged: list[dict[str, Any]] = []
    # New notes first, then old — so latest append appears on top when sorted later.
    for note in list(incoming) + list(existing):
        key = str(note.get("id") or note.get("url") or note.get("title") or "")
        if not key or key in seen:
            continue
        seen.add(key)
        merged.append(note)
    merged.sort(key=lambda n: str(n.get("published") or ""), reverse=True)
    return merged


def write_snapshot(notes: list[dict[str, Any]], snapshot_at: str | None = None) -> Path:
    payload = {
        "snapshot_at": snapshot_at or datetime.now(TZ).isoformat(timespec="seconds"),
        "timezone": "Asia/Shanghai",
        "disclaimer": DISCLAIMER,
        "notes": notes,
    }
    NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
    NOTES_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    SNAPSHOT_JS.write_text(
        "window.XHS_SNAPSHOT = " + json.dumps(payload, ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    return NOTES_PATH
