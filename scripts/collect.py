#!/usr/bin/env python3
"""Fetch a new snapshot from a signed official or paid API, then refresh the page data."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv

from collectors.merge import write_snapshot
from collectors.paid_api import ConfigError, fetch_notes


def main() -> int:
    parser = argparse.ArgumentParser(description="通过已签约的官方或付费接口更新监测数据")
    parser.add_argument("--dry-run", action="store_true", help="只请求并打印条数，不写文件")
    args = parser.parse_args()

    load_dotenv(ROOT / ".env")
    try:
        notes = fetch_notes()
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        print("签约并拿到接口文档后，把根地址和密钥写入 .env 再运行本脚本。", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 — show the API error plainly
        print(f"接口请求失败：{exc}", file=sys.stderr)
        return 1

    if args.dry_run:
        print(f"拿到 {len(notes)} 条，未写入文件。")
        return 0

    path = write_snapshot(notes)
    print(f"已写入 {len(notes)} 条到 {path}，并同步更新 web/snapshot.js。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
