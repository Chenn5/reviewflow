from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests

DEFAULT_BASE_URL = "http://localhost:23119/api"


@dataclass
class LocalApiStatus:
    ok: bool
    base_url: str
    message: str
    item_count_checked: int = 0
    sample_titles: list[str] | None = None


def _endpoint(base_url: str, path: str) -> str:
    base = base_url.rstrip("/")
    if not path.startswith("/"):
        path = "/" + path
    return base + path


def test_local_api(base_url: str = DEFAULT_BASE_URL, timeout: float = 5.0, limit: int = 5) -> LocalApiStatus:
    """Test Zotero 7 local HTTP API with a read-only GET request."""
    url = _endpoint(base_url, f"/users/0/items?limit={limit}&sort=dateAdded&direction=desc&format=json")
    try:
        resp = requests.get(url, timeout=timeout)
    except requests.RequestException as exc:
        return LocalApiStatus(False, base_url, f"无法连接 Zotero Local API：{exc}")
    if resp.status_code != 200:
        return LocalApiStatus(
            False,
            base_url,
            f"Local API 返回 HTTP {resp.status_code}。请确认 Zotero 7 正在运行，并已开启本机通信/Local API。响应片段：{resp.text[:300]}",
        )
    try:
        items = resp.json()
    except json.JSONDecodeError:
        return LocalApiStatus(False, base_url, f"Local API 响应不是 JSON：{resp.text[:300]}")
    if not isinstance(items, list):
        return LocalApiStatus(False, base_url, f"Local API 响应格式异常：{type(items).__name__}")
    titles = []
    for item in items[:limit]:
        data = item.get("data", {}) if isinstance(item, dict) else {}
        title = data.get("title") or data.get("name") or data.get("key") or item.get("key", "")
        if title:
            titles.append(str(title))
    return LocalApiStatus(True, base_url, "Zotero 7 Local API 可用。", len(items), titles)


def fetch_recent_items(base_url: str = DEFAULT_BASE_URL, limit: int = 25, timeout: float = 10.0) -> list[dict[str, Any]]:
    url = _endpoint(base_url, f"/users/0/items?limit={limit}&sort=dateAdded&direction=desc&format=json")
    resp = requests.get(url, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    if not isinstance(data, list):
        raise ValueError("Zotero Local API returned non-list JSON")
    return data


def item_exists_local(item_key: str, base_url: str = DEFAULT_BASE_URL, timeout: float = 5.0) -> bool:
    key = str(item_key).strip()
    if not key:
        return False
    url = _endpoint(base_url, f"/users/0/items/{key}?format=json")
    try:
        resp = requests.get(url, timeout=timeout)
    except requests.RequestException:
        return False
    return resp.status_code == 200


def write_status_report(status: LocalApiStatus, out: str | Path) -> Path:
    p = Path(out)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "ok": status.ok,
        "base_url": status.base_url,
        "message": status.message,
        "item_count_checked": status.item_count_checked,
        "sample_titles": status.sample_titles or [],
    }
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return p
