"""Collect notes through an official or paid HTTP API.

This module does not scrape xiaohongshu.com, and does not bypass login or
anti-bot protections. Fill .env after you have a signed API or data contract.
"""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import urljoin

import requests

DEFAULT_PATH = "/v1/notes/search"


class ConfigError(RuntimeError):
    pass


def _required(name: str) -> str:
    value = (os.environ.get(name) or "").strip()
    if not value:
        raise ConfigError(
            f"缺少 {name}。请先复制 .env.example 为 .env，并填入签约后拿到的接口信息。"
        )
    return value


def load_queries() -> list[str]:
    raw = os.environ.get("XHS_QUERY", "股市,A股,债市,债券,国债")
    return [part.strip() for part in raw.split(",") if part.strip()]


def _headers() -> dict[str, str]:
    key = _required("XHS_API_KEY")
    scheme = (os.environ.get("XHS_API_AUTH_SCHEME") or "Bearer").strip()
    secret = (os.environ.get("XHS_API_SECRET") or "").strip()
    headers = {
        "Accept": "application/json",
        "Authorization": f"{scheme} {key}".strip(),
    }
    if secret:
        headers["X-Api-Secret"] = secret
    return headers


def _normalize_item(item: dict[str, Any], query: str) -> dict[str, Any] | None:
    title = str(item.get("title") or item.get("name") or "").strip()
    url = str(item.get("url") or item.get("permalink") or item.get("link") or "").strip()
    if not title and not url:
        return None
    note_id = str(item.get("id") or item.get("note_id") or "")
    if not note_id and "explore/" in url:
        note_id = url.rstrip("/").split("/")[-1]
    topics = item.get("topics") or item.get("tags") or [query]
    if isinstance(topics, str):
        topics = [part.strip() for part in topics.split(",") if part.strip()]
    return {
        "id": note_id or url or title,
        "title": title or "未标题笔记",
        "author": str(item.get("author") or item.get("nickname") or "").strip(),
        "account_type": str(item.get("account_type") or item.get("user_type") or "未知"),
        "published": str(item.get("published") or item.get("time") or item.get("created_at") or ""),
        "likes": int(item.get("likes") or item.get("like_count") or 0),
        "summary": str(item.get("summary") or item.get("desc") or item.get("content") or "").strip(),
        "url": url,
        "topics": topics,
        "sentiment": str(item.get("sentiment") or "未标注"),
        "source": f"付费/官方接口 · {query}",
    }


def _extract_items(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if not isinstance(payload, dict):
        return []
    for key in ("notes", "items", "data", "list", "records", "results"):
        value = payload.get(key)
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
        if isinstance(value, dict):
            nested = _extract_items(value)
            if nested:
                return nested
    return []


def fetch_notes() -> list[dict[str, Any]]:
    base = _required("XHS_API_BASE_URL")
    if not base.startswith("https://"):
        raise ConfigError("XHS_API_BASE_URL 必须是 https:// 地址。")
    path = (os.environ.get("XHS_API_PATH") or DEFAULT_PATH).strip() or DEFAULT_PATH
    page_size = int(os.environ.get("XHS_PAGE_SIZE") or "20")
    endpoint = urljoin(base.rstrip("/") + "/", path.lstrip("/"))
    collected: list[dict[str, Any]] = []
    seen: set[str] = set()
    for query in load_queries():
        response = requests.get(
            endpoint,
            headers=_headers(),
            params={"keyword": query, "q": query, "limit": page_size},
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        for item in _extract_items(payload):
            note = _normalize_item(item, query)
            if not note:
                continue
            key = note["id"] or note["url"] or note["title"]
            if key in seen:
                continue
            seen.add(key)
            collected.append(note)
    return collected
