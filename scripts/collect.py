#!/usr/bin/env python3
"""Append local demo notes into the snapshot (same as page refresh)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from collectors.merge import NOTES_PATH, merge_notes, write_snapshot
from collectors.sample_data import generate_notes


def main() -> int:
    parser = argparse.ArgumentParser(description="追加本地样板到快照（不覆盖旧数据）")
    parser.add_argument("--count", type=int, default=15, help="本次新增条数，默认 15")
    parser.add_argument("--replace", action="store_true", help="清空后重写（默认是追加）")
    parser.add_argument("--dry-run", action="store_true", help="只打印，不写文件")
    args = parser.parse_args()

    incoming = generate_notes(count=max(1, args.count))
    if args.replace:
        merged = incoming
        existing_n = 0
    else:
        existing = []
        if NOTES_PATH.exists():
            existing = list((json.loads(NOTES_PATH.read_text(encoding="utf-8")).get("notes") or []))
        existing_n = len(existing)
        merged = merge_notes(existing, incoming)

    if args.dry_run:
        print(f"将新增 {len(incoming)} 条，当前已有 {existing_n} 条，合并后约 {len(merged)} 条。")
        return 0

    path = write_snapshot(merged)
    print(f"新增 {len(incoming)} 条，合计 {len(merged)} 条 -> {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
