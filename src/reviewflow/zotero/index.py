from __future__ import annotations

import json
import os
import re
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import quote

import requests

from reviewflow.connectors.zotero_fulltext import (
    DEFAULT_ZOTERO_LOCAL_API,
    extract_pdf_text,
    resolve_attachment_path,
)

DEFAULT_INDEX_PATH = "runs/zotero_index.sqlite"
WEB_API_BASE = "https://api.zotero.org"
DEFAULT_EXCLUDE_ITEM_TYPES = ["note", "attachment"]
MAX_LIST_LIMIT = 200


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def zotero_index_path(path: str | Path | None = None) -> Path:
    raw = path or os.environ.get("REVIEWFLOW_ZOTERO_INDEX_PATH") or DEFAULT_INDEX_PATH
    return Path(raw).expanduser()


def _connect(path: str | Path | None = None) -> sqlite3.Connection:
    p = zotero_index_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(p))
    conn.row_factory = sqlite3.Row
    return conn


def _init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS items (
            key TEXT PRIMARY KEY,
            title TEXT,
            authors TEXT,
            year TEXT,
            date TEXT,
            publication TEXT,
            doi TEXT,
            url TEXT,
            abstract TEXT,
            item_type TEXT,
            date_added TEXT,
            date_modified TEXT,
            raw_json TEXT
        );
        CREATE TABLE IF NOT EXISTS tags (
            tag TEXT PRIMARY KEY,
            normalized_tag TEXT
        );
        CREATE TABLE IF NOT EXISTS item_tags (
            item_key TEXT,
            tag TEXT,
            PRIMARY KEY(item_key, tag)
        );
        CREATE TABLE IF NOT EXISTS collections (
            collection_key TEXT PRIMARY KEY,
            name TEXT,
            raw_json TEXT
        );
        CREATE TABLE IF NOT EXISTS item_collections (
            item_key TEXT,
            collection_key TEXT,
            collection_name TEXT,
            PRIMARY KEY(item_key, collection_key)
        );
        CREATE TABLE IF NOT EXISTS notes (
            note_key TEXT PRIMARY KEY,
            parent_key TEXT,
            note_text TEXT,
            raw_json TEXT
        );
        CREATE TABLE IF NOT EXISTS attachments (
            attachment_key TEXT PRIMARY KEY,
            parent_key TEXT,
            title TEXT,
            content_type TEXT,
            local_path TEXT,
            link_mode TEXT,
            raw_json TEXT
        );
        CREATE TABLE IF NOT EXISTS index_meta (
            key TEXT PRIMARY KEY,
            value TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_items_item_type ON items(item_type);
        CREATE INDEX IF NOT EXISTS idx_items_doi ON items(doi);
        CREATE INDEX IF NOT EXISTS idx_items_title ON items(title);
        CREATE INDEX IF NOT EXISTS idx_item_tags_tag ON item_tags(tag);
        CREATE INDEX IF NOT EXISTS idx_item_tags_item ON item_tags(item_key);
        CREATE INDEX IF NOT EXISTS idx_item_collections_name ON item_collections(collection_name);
        CREATE INDEX IF NOT EXISTS idx_item_collections_key ON item_collections(collection_key);
        CREATE INDEX IF NOT EXISTS idx_notes_parent ON notes(parent_key);
        CREATE INDEX IF NOT EXISTS idx_attachments_parent ON attachments(parent_key);
        """
    )
    conn.commit()


def _clear_index(conn: sqlite3.Connection) -> None:
    for table in [
        "item_tags",
        "tags",
        "item_collections",
        "collections",
        "notes",
        "attachments",
        "items",
        "index_meta",
    ]:
        conn.execute(f"DELETE FROM {table}")
    conn.commit()


def _set_meta(conn: sqlite3.Connection, key: str, value: Any) -> None:
    conn.execute("INSERT OR REPLACE INTO index_meta(key, value) VALUES (?, ?)", (key, str(value)))


def _get_meta(conn: sqlite3.Connection, key: str, default: str = "") -> str:
    row = conn.execute("SELECT value FROM index_meta WHERE key = ?", (key,)).fetchone()
    return str(row["value"]) if row else default


def _creators_to_string(data: dict[str, Any]) -> str:
    names: list[str] = []
    for c in data.get("creators") or []:
        if not isinstance(c, dict):
            continue
        if c.get("name"):
            names.append(str(c["name"]).strip())
            continue
        first = str(c.get("firstName") or "").strip()
        last = str(c.get("lastName") or "").strip()
        full = " ".join(x for x in [first, last] if x)
        if full:
            names.append(full)
    return "; ".join(x for x in names if x)


def _canonical_url(key: str, data: dict[str, Any]) -> str:
    doi = str(data.get("DOI") or data.get("doi") or "").strip()
    if doi:
        return "https://doi.org/" + quote(doi, safe="/.:;()")
    url = str(data.get("url") or "").strip()
    if url:
        return url
    return f"zotero://select/library/items/{key}"


def _year_from_date(date_value: Any) -> str:
    s = str(date_value or "").strip()
    m = re.search(r"(18|19|20|21)\d{2}", s)
    return m.group(0) if m else s[:4]


def _publication(data: dict[str, Any]) -> str:
    return str(
        data.get("publicationTitle")
        or data.get("journalAbbreviation")
        or data.get("conferenceName")
        or data.get("proceedingsTitle")
        or data.get("websiteTitle")
        or data.get("bookTitle")
        or ""
    )


def _normalize_item(raw: dict[str, Any]) -> dict[str, Any]:
    data = raw.get("data", {}) if isinstance(raw, dict) else {}
    if not isinstance(data, dict):
        data = {}
    key = str(raw.get("key") or data.get("key") or "").strip()
    title = str(data.get("title") or data.get("name") or data.get("filename") or key or "").strip()
    date = str(data.get("date") or "")
    return {
        "key": key,
        "title": title,
        "authors": _creators_to_string(data),
        "year": _year_from_date(date),
        "date": date,
        "publication": _publication(data),
        "doi": str(data.get("DOI") or data.get("doi") or "").strip(),
        "url": _canonical_url(key, data),
        "abstract": str(data.get("abstractNote") or ""),
        "item_type": str(data.get("itemType") or ""),
        "date_added": str(data.get("dateAdded") or ""),
        "date_modified": str(data.get("dateModified") or ""),
        "raw_json": json.dumps(raw, ensure_ascii=False),
    }


def _tags_from_raw(raw: dict[str, Any]) -> list[str]:
    data = raw.get("data", {}) if isinstance(raw, dict) else {}
    tags = []
    for t in data.get("tags") or []:
        if isinstance(t, dict) and t.get("tag"):
            tags.append(str(t["tag"]))
        elif isinstance(t, str) and t:
            tags.append(t)
    return list(dict.fromkeys(tags))


def _collection_keys_from_raw(raw: dict[str, Any]) -> list[str]:
    data = raw.get("data", {}) if isinstance(raw, dict) else {}
    return [str(x) for x in data.get("collections") or [] if x]


def _parent_key_from_raw(raw: dict[str, Any]) -> str:
    data = raw.get("data", {}) if isinstance(raw, dict) else {}
    return str(data.get("parentItem") or raw.get("parentItem") or "").strip()


def _attachment_local_path(raw: dict[str, Any]) -> str:
    data = raw.get("data", {}) if isinstance(raw, dict) else {}
    key = str(raw.get("key") or data.get("key") or "")
    path_field = str(data.get("path") or "")
    filename = str(data.get("filename") or "")
    try:
        resolved = resolve_attachment_path(key, path_field, filename)
    except Exception:
        resolved = None
    return str(resolved) if resolved else ""


def _insert_raw_item(conn: sqlite3.Connection, raw: dict[str, Any], collection_names: dict[str, str]) -> None:
    item = _normalize_item(raw)
    if not item["key"]:
        return
    conn.execute(
        """
        INSERT OR REPLACE INTO items(
            key, title, authors, year, date, publication, doi, url, abstract, item_type,
            date_added, date_modified, raw_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            item["key"],
            item["title"],
            item["authors"],
            item["year"],
            item["date"],
            item["publication"],
            item["doi"],
            item["url"],
            item["abstract"],
            item["item_type"],
            item["date_added"],
            item["date_modified"],
            item["raw_json"],
        ),
    )
    for tag in _tags_from_raw(raw):
        conn.execute("INSERT OR IGNORE INTO tags(tag, normalized_tag) VALUES (?, ?)", (tag, tag.casefold()))
        conn.execute("INSERT OR IGNORE INTO item_tags(item_key, tag) VALUES (?, ?)", (item["key"], tag))
    for ckey in _collection_keys_from_raw(raw):
        cname = collection_names.get(ckey, "")
        conn.execute("INSERT OR IGNORE INTO item_collections(item_key, collection_key, collection_name) VALUES (?, ?, ?)", (item["key"], ckey, cname))
    if item["item_type"] == "note":
        data = raw.get("data", {}) if isinstance(raw, dict) else {}
        conn.execute(
            "INSERT OR REPLACE INTO notes(note_key, parent_key, note_text, raw_json) VALUES (?, ?, ?, ?)",
            (item["key"], _parent_key_from_raw(raw), str(data.get("note") or ""), json.dumps(raw, ensure_ascii=False)),
        )
    elif item["item_type"] == "attachment":
        data = raw.get("data", {}) if isinstance(raw, dict) else {}
        conn.execute(
            """
            INSERT OR REPLACE INTO attachments(
                attachment_key, parent_key, title, content_type, local_path, link_mode, raw_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["key"],
                _parent_key_from_raw(raw),
                item["title"],
                str(data.get("contentType") or ""),
                _attachment_local_path(raw),
                str(data.get("linkMode") or ""),
                json.dumps(raw, ensure_ascii=False),
            ),
        )


def _local_base_url() -> str:
    return os.environ.get("ZOTERO_LOCAL_API", DEFAULT_ZOTERO_LOCAL_API).rstrip("/")


def _local_get(path: str, params: dict[str, Any] | None = None, timeout: float = 20.0) -> Any:
    if not path.startswith("/"):
        path = "/" + path
    resp = requests.get(_local_base_url() + path, params=params or {}, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def _fetch_local_api_items() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    start = 0
    limit = 100
    while True:
        data = _local_get("/users/0/items", {"format": "json", "limit": limit, "start": start, "sort": "dateModified", "direction": "desc"})
        if not isinstance(data, list):
            raise ValueError("Zotero Local API returned non-list items JSON")
        out.extend(x for x in data if isinstance(x, dict))
        if len(data) < limit:
            break
        start += limit
        if start > 200000:
            break
    return out


def _fetch_local_api_collections() -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    start = 0
    limit = 100
    while True:
        data = _local_get("/users/0/collections", {"format": "json", "limit": limit, "start": start})
        if not isinstance(data, list):
            return out
        out.extend(x for x in data if isinstance(x, dict))
        if len(data) < limit:
            break
        start += limit
    return out


def _web_api_library_path() -> str:
    library_id = os.environ.get("ZOTERO_LIBRARY_ID") or os.environ.get("REVIEWFLOW_ZOTERO_LIBRARY_ID") or ""
    library_type = (os.environ.get("ZOTERO_LIBRARY_TYPE") or os.environ.get("REVIEWFLOW_ZOTERO_LIBRARY_TYPE") or "user").strip().lower()
    if not library_id:
        raise RuntimeError("ZOTERO_LIBRARY_ID is required for Zotero Web API indexing")
    if library_type in {"user", "users"}:
        return f"users/{library_id}"
    if library_type in {"group", "groups"}:
        return f"groups/{library_id}"
    raise RuntimeError("ZOTERO_LIBRARY_TYPE must be user or group")


def _web_api_headers() -> dict[str, str]:
    key = os.environ.get("ZOTERO_API_KEY") or os.environ.get("REVIEWFLOW_ZOTERO_API_KEY") or ""
    headers = {"Accept": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    return headers


def _web_get(path: str, params: dict[str, Any] | None = None, timeout: float = 30.0) -> tuple[Any, dict[str, Any]]:
    url = WEB_API_BASE.rstrip("/") + "/" + path.lstrip("/")
    resp = requests.get(url, params=params or {}, headers=_web_api_headers(), timeout=timeout)
    resp.raise_for_status()
    meta = {"total_results": resp.headers.get("Total-Results", "")}
    return resp.json(), meta


def _fetch_web_api_items() -> list[dict[str, Any]]:
    lib = _web_api_library_path()
    out: list[dict[str, Any]] = []
    start = 0
    limit = 100
    total: int | None = None
    while True:
        data, meta = _web_get(f"/{lib}/items", {"format": "json", "limit": limit, "start": start, "sort": "dateModified", "direction": "desc"})
        if not isinstance(data, list):
            raise ValueError("Zotero Web API returned non-list items JSON")
        out.extend(x for x in data if isinstance(x, dict))
        if total is None:
            try:
                total = int(meta.get("total_results") or 0)
            except Exception:
                total = None
        if len(data) < limit or (total is not None and start + limit >= total):
            break
        start += limit
        if start > 200000:
            break
    return out


def _fetch_web_api_collections() -> list[dict[str, Any]]:
    lib = _web_api_library_path()
    out: list[dict[str, Any]] = []
    start = 0
    limit = 100
    while True:
        data, _meta = _web_get(f"/{lib}/collections", {"format": "json", "limit": limit, "start": start})
        if not isinstance(data, list):
            return out
        out.extend(x for x in data if isinstance(x, dict))
        if len(data) < limit:
            break
        start += limit
    return out


def _collection_name_map(collections: Iterable[dict[str, Any]]) -> dict[str, str]:
    out: dict[str, str] = {}
    for raw in collections:
        data = raw.get("data", {}) if isinstance(raw, dict) else {}
        key = str(raw.get("key") or data.get("key") or "").strip()
        if not key:
            continue
        name = str(data.get("name") or raw.get("name") or "").strip()
        out[key] = name
    return out


def _insert_collections(conn: sqlite3.Connection, collections: Iterable[dict[str, Any]]) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for raw in collections:
        data = raw.get("data", {}) if isinstance(raw, dict) else {}
        key = str(raw.get("key") or data.get("key") or "").strip()
        if not key:
            continue
        name = str(data.get("name") or raw.get("name") or "").strip()
        mapping[key] = name
        conn.execute(
            "INSERT OR REPLACE INTO collections(collection_key, name, raw_json) VALUES (?, ?, ?)",
            (key, name, json.dumps(raw, ensure_ascii=False)),
        )
    return mapping


def rebuild_index(
    *,
    source: str = "auto",
    collection: str = "",
    include_notes: bool = True,
    include_attachments: bool = True,
    include_pdf_text: bool = False,
    force: bool = False,
    index_path: str | Path | None = None,
) -> dict[str, Any]:
    """Rebuild the local Zotero metadata index.

    The index stores metadata, tags, collections, note metadata/text and attachment metadata.
    It never stores PDF body text; include_pdf_text is accepted for schema compatibility and
    intentionally ignored here.
    """
    pdf_text_requested = bool(include_pdf_text)
    if include_pdf_text:
        # Explicitly keep the metadata index PDF-free.
        include_pdf_text = False
    src = (source or "auto").strip().lower()
    if src not in {"auto", "web_api", "local_api"}:
        raise ValueError("source must be auto, web_api, or local_api")
    started = utc_now()
    errors: list[str] = []
    actual_source = ""
    items: list[dict[str, Any]] = []
    collections: list[dict[str, Any]] = []
    attempts = [src] if src != "auto" else ["web_api", "local_api"]
    for attempt in attempts:
        try:
            if attempt == "web_api":
                items = _fetch_web_api_items()
                collections = _fetch_web_api_collections()
            elif attempt == "local_api":
                items = _fetch_local_api_items()
                collections = _fetch_local_api_collections()
            else:
                continue
            actual_source = attempt
            break
        except Exception as exc:
            errors.append(f"{attempt}: {exc}")
    if not actual_source:
        raise RuntimeError("Could not rebuild Zotero index. " + "; ".join(errors))

    p = zotero_index_path(index_path)
    with closing(_connect(p)) as conn:
        _init_schema(conn)
        # Rebuilds are full snapshots so stale rows cannot survive item/tag deletion in Zotero.
        _clear_index(conn)
        collection_names = _insert_collections(conn, collections)
        # Some libraries may have items with collection keys that were not returned; keep keys anyway.
        for raw in items:
            data = raw.get("data", {}) if isinstance(raw, dict) else {}
            item_type = str(data.get("itemType") or "")
            if item_type == "note" and not include_notes:
                continue
            if item_type == "attachment" and not include_attachments:
                continue
            _insert_raw_item(conn, raw, collection_names)
        counted_items = conn.execute("SELECT COUNT(*) AS n FROM items WHERE item_type NOT IN ('note','attachment')").fetchone()["n"]
        counted_notes = conn.execute("SELECT COUNT(*) AS n FROM notes").fetchone()["n"]
        counted_attachments = conn.execute("SELECT COUNT(*) AS n FROM attachments").fetchone()["n"]
        counted_tags = conn.execute("SELECT COUNT(*) AS n FROM tags").fetchone()["n"]
        _set_meta(conn, "updated_at", utc_now())
        _set_meta(conn, "source", actual_source)
        _set_meta(conn, "collection_scope", collection or "")
        _set_meta(conn, "pdf_text_indexed", "false")
        _set_meta(conn, "errors", json.dumps(errors, ensure_ascii=False))
        conn.commit()
    return {
        "status": "ok",
        "source": actual_source,
        "indexed_items": int(counted_items),
        "indexed_notes": int(counted_notes),
        "indexed_attachments": int(counted_attachments),
        "indexed_tags": int(counted_tags),
        "started_at": started,
        "finished_at": utc_now(),
        "index_path": str(p),
        "warnings": (["include_pdf_text was ignored because metadata index never stores PDF text"] if pdf_text_requested else []) + errors,
    }


def index_status(index_path: str | Path | None = None) -> dict[str, Any]:
    p = zotero_index_path(index_path)
    if not p.exists():
        return {
            "exists": False,
            "index_path": str(p),
            "updated_at": "",
            "items": 0,
            "notes": 0,
            "attachments": 0,
            "tags": 0,
            "collections": 0,
            "source": "",
        }
    with closing(_connect(p)) as conn:
        _init_schema(conn)
        return {
            "exists": True,
            "index_path": str(p),
            "updated_at": _get_meta(conn, "updated_at", ""),
            "items": int(conn.execute("SELECT COUNT(*) AS n FROM items WHERE item_type NOT IN ('note','attachment')").fetchone()["n"]),
            "notes": int(conn.execute("SELECT COUNT(*) AS n FROM notes").fetchone()["n"]),
            "attachments": int(conn.execute("SELECT COUNT(*) AS n FROM attachments").fetchone()["n"]),
            "tags": int(conn.execute("SELECT COUNT(*) AS n FROM tags").fetchone()["n"]),
            "collections": int(conn.execute("SELECT COUNT(*) AS n FROM collections").fetchone()["n"]),
            "source": _get_meta(conn, "source", "local_index"),
        }


def ensure_index(index_path: str | Path | None = None, *, auto_rebuild: bool = True) -> tuple[Path, dict[str, Any] | None]:
    p = zotero_index_path(index_path)
    if p.exists():
        return p, None
    if not auto_rebuild:
        raise FileNotFoundError("index_missing")
    rebuild = rebuild_index(source="auto", index_path=p, force=True)
    return p, rebuild


def _index_missing_payload(kind: str, *, index_path: str | Path | None = None, rebuild_error: str = "", **extra: Any) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "error": "index_missing",
        "message": "Run zotero_rebuild_index first. Auto-rebuild was attempted but did not complete." if rebuild_error else "Run zotero_rebuild_index first.",
        "index_path": str(zotero_index_path(index_path)),
        "source": "local_index",
        "index_updated_at": "",
        "warnings": [],
    }
    if rebuild_error:
        payload["rebuild_error"] = rebuild_error
        payload["warnings"] = ["index_missing_auto_rebuild_failed"]
    payload.update(extra)
    if kind == "list":
        payload.setdefault("total", 0)
        payload.setdefault("returned", 0)
        payload.setdefault("limit", 0)
        payload.setdefault("offset", 0)
        payload.setdefault("next_offset", None)
        payload.setdefault("has_more", False)
        payload.setdefault("items", [])
    elif kind == "count":
        payload.setdefault("total", 0)
        payload.setdefault("by_tag", {})
        payload.setdefault("by_item_type", {})
        payload.setdefault("excluded", {})
        payload.setdefault("deduped_duplicates", 0)
    elif kind == "summary":
        payload.setdefault("total", 0)
        payload.setdefault("total_items_counted", 0)
        payload.setdefault("tags", [])
    elif kind == "batch":
        payload.setdefault("requested", 0)
        payload.setdefault("returned", 0)
        payload.setdefault("missing", [])
        payload.setdefault("items", [])
        payload.setdefault("error_per_item", {})
    return payload


def _ensure_index_or_error(index_path: str | Path | None = None) -> tuple[Path | None, dict[str, Any] | None, str]:
    try:
        p, rebuild = ensure_index(index_path)
        return p, rebuild, ""
    except Exception as exc:
        return None, None, str(exc)


def _unique_tags(tag: str, also_tags: list[str] | None = None) -> list[str]:
    values = [tag] + list(also_tags or [])
    out: list[str] = []
    seen: set[str] = set()
    for t in values:
        s = str(t or "").strip()
        if s and s not in seen:
            out.append(s)
            seen.add(s)
    return out


def _normalize_item_types(values: list[str] | None, default: list[str] | None = None) -> list[str]:
    vals = values if values is not None else default
    return [str(x).strip() for x in vals or [] if str(x).strip()]


def _collection_exists(conn: sqlite3.Connection, collection: str) -> bool:
    c = (collection or "").strip()
    if not c:
        return True
    row = conn.execute(
        "SELECT 1 FROM collections WHERE collection_key = ? OR name = ? LIMIT 1",
        (c, c),
    ).fetchone()
    if row:
        return True
    row2 = conn.execute(
        "SELECT 1 FROM item_collections WHERE collection_key = ? OR collection_name = ? LIMIT 1",
        (c, c),
    ).fetchone()
    return bool(row2)


def _filter_rows(
    conn: sqlite3.Connection,
    keys: Iterable[str],
    *,
    collection: str = "",
    include_item_types: list[str] | None = None,
    exclude_item_types: list[str] | None = None,
) -> list[sqlite3.Row]:
    key_list = list(dict.fromkeys(str(k) for k in keys if k))
    if not key_list:
        return []
    clauses = ["key IN (" + ",".join("?" for _ in key_list) + ")"]
    params: list[Any] = list(key_list)
    include_types = _normalize_item_types(include_item_types)
    exclude_types = _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES)
    if include_types:
        clauses.append("item_type IN (" + ",".join("?" for _ in include_types) + ")")
        params.extend(include_types)
    elif exclude_types:
        clauses.append("item_type NOT IN (" + ",".join("?" for _ in exclude_types) + ")")
        params.extend(exclude_types)
    if collection:
        clauses.append(
            "key IN (SELECT item_key FROM item_collections WHERE collection_key = ? OR collection_name = ?)"
        )
        params.extend([collection, collection])
    return list(conn.execute("SELECT * FROM items WHERE " + " AND ".join(clauses), params).fetchall())


def _keys_for_tag(conn: sqlite3.Connection, tag: str) -> set[str]:
    return {str(r["item_key"]) for r in conn.execute("SELECT item_key FROM item_tags WHERE tag = ?", (tag,)).fetchall()}


def _dedupe_rows(rows: list[sqlite3.Row], dedupe_by: str) -> tuple[list[sqlite3.Row], int]:
    mode = (dedupe_by or "zotero_key").strip().lower()
    if mode not in {"zotero_key", "doi", "title"}:
        mode = "zotero_key"
    seen: set[str] = set()
    out: list[sqlite3.Row] = []
    duplicates = 0
    for row in rows:
        if mode == "doi":
            val = str(row["doi"] or "").strip().lower() or str(row["key"])
        elif mode == "title":
            val = re.sub(r"\s+", " ", str(row["title"] or "").strip().casefold()) or str(row["key"])
        else:
            val = str(row["key"])
        if val in seen:
            duplicates += 1
            continue
        seen.add(val)
        out.append(row)
    return out, duplicates


def _tags_for_item(conn: sqlite3.Connection, key: str) -> list[str]:
    return [str(r["tag"]) for r in conn.execute("SELECT tag FROM item_tags WHERE item_key = ? ORDER BY tag", (key,)).fetchall()]


def _collections_for_item(conn: sqlite3.Connection, key: str) -> tuple[list[str], list[str]]:
    rows = conn.execute(
        "SELECT collection_key, collection_name FROM item_collections WHERE item_key = ? ORDER BY collection_name, collection_key",
        (key,),
    ).fetchall()
    keys = [str(r["collection_key"] or "") for r in rows if r["collection_key"]]
    names = [str(r["collection_name"] or r["collection_key"] or "") for r in rows if r["collection_name"] or r["collection_key"]]
    return list(dict.fromkeys(names)), list(dict.fromkeys(keys))


def _row_to_item(conn: sqlite3.Connection, row: sqlite3.Row, fields: list[str] | None = None) -> dict[str, Any]:
    requested = fields or ["key", "title", "year", "doi", "tags", "item_type", "collections"]
    allowed = set(requested) | {"key"}
    item: dict[str, Any] = {}
    base = {
        "key": row["key"],
        "zotero_key": row["key"],
        "title": row["title"],
        "authors": row["authors"],
        "year": row["year"],
        "date": row["date"],
        "publication": row["publication"],
        "doi": row["doi"],
        "url": row["url"] or f"zotero://select/library/items/{row['key']}",
        "abstract": row["abstract"],
        "item_type": row["item_type"],
        "itemType": row["item_type"],
        "date_added": row["date_added"],
        "date_modified": row["date_modified"],
    }
    collections, collection_keys = _collections_for_item(conn, str(row["key"]))
    base["tags"] = _tags_for_item(conn, str(row["key"]))
    base["collections"] = collections
    base["collection_keys"] = collection_keys
    for field in allowed:
        if field in base:
            item[field] = base[field]
    if "url" in requested and "url" not in item:
        item["url"] = base["url"]
    return item


def _sort_rows(rows: list[sqlite3.Row], sort: str) -> list[sqlite3.Row]:
    s = (sort or "").strip().lower()
    if s == "year_desc":
        return sorted(rows, key=lambda r: (str(r["year"] or ""), str(r["title"] or "")), reverse=True)
    if s == "year_asc":
        return sorted(rows, key=lambda r: (str(r["year"] or ""), str(r["title"] or "")))
    if s == "title_asc":
        return sorted(rows, key=lambda r: str(r["title"] or "").casefold())
    if s == "title_desc":
        return sorted(rows, key=lambda r: str(r["title"] or "").casefold(), reverse=True)
    if s == "date_added_asc":
        return sorted(rows, key=lambda r: str(r["date_added"] or ""))
    if s == "date_added_desc":
        return sorted(rows, key=lambda r: str(r["date_added"] or ""), reverse=True)
    if s == "date_modified_desc":
        return sorted(rows, key=lambda r: str(r["date_modified"] or ""), reverse=True)
    return sorted(rows, key=lambda r: (str(r["year"] or ""), str(r["title"] or "")), reverse=True)


def count_by_tag(
    *,
    tag: str,
    also_tags: list[str] | None = None,
    collection: str = "",
    include_item_types: list[str] | None = None,
    exclude_item_types: list[str] | None = None,
    dedupe_by: str = "zotero_key",
    include_breakdown: bool = True,
    index_path: str | Path | None = None,
) -> dict[str, Any]:
    p, rebuild, ensure_error = _ensure_index_or_error(index_path)
    tags = _unique_tags(tag, also_tags)
    if p is None:
        return _index_missing_payload(
            "count",
            index_path=index_path,
            rebuild_error=ensure_error,
            query={
                "tags": tags,
                "collection": collection,
                "include_item_types": _normalize_item_types(include_item_types),
                "exclude_item_types": _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES),
                "dedupe_by": dedupe_by or "zotero_key",
            },
        )
    with closing(_connect(p)) as conn:
        _init_schema(conn)
        warnings: list[str] = []
        if collection and not _collection_exists(conn, collection):
            warnings.append(f"collection_not_found: {collection}")
            return {
                "query": {
                    "tags": tags,
                    "collection": collection,
                    "include_item_types": _normalize_item_types(include_item_types),
                    "exclude_item_types": _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES),
                    "dedupe_by": dedupe_by or "zotero_key",
                },
                "total": 0,
                "by_tag": {t: 0 for t in tags},
                "by_item_type": {},
                "excluded": {},
                "deduped_duplicates": 0,
                "source": "local_index",
                "index_source": _get_meta(conn, "source", ""),
                "index_updated_at": _get_meta(conn, "updated_at", ""),
                "warnings": warnings,
            }
        union_keys: set[str] = set()
        by_tag: dict[str, int] = {}
        for t in tags:
            tkeys = _keys_for_tag(conn, t)
            union_keys.update(tkeys)
            filtered = _filter_rows(conn, tkeys, collection=collection, include_item_types=include_item_types, exclude_item_types=exclude_item_types)
            by_tag[t] = len(_dedupe_rows(filtered, dedupe_by)[0])
        excluded_types = _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES)
        excluded: dict[str, int] = {}
        if excluded_types:
            unfiltered_for_excluded = _filter_rows(conn, union_keys, collection=collection, include_item_types=None, exclude_item_types=[])
            for row in unfiltered_for_excluded:
                it = str(row["item_type"] or "")
                if it in excluded_types:
                    excluded[it] = excluded.get(it, 0) + 1
        rows = _filter_rows(conn, union_keys, collection=collection, include_item_types=include_item_types, exclude_item_types=exclude_item_types)
        deduped, duplicates = _dedupe_rows(rows, dedupe_by)
        by_item_type: dict[str, int] = {}
        if include_breakdown:
            for row in deduped:
                it = str(row["item_type"] or "")
                by_item_type[it] = by_item_type.get(it, 0) + 1
        return {
            "query": {
                "tags": tags,
                "collection": collection,
                "include_item_types": _normalize_item_types(include_item_types),
                "exclude_item_types": _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES),
                "dedupe_by": dedupe_by or "zotero_key",
            },
            "total": len(deduped),
            "by_tag": by_tag if include_breakdown else {},
            "by_item_type": by_item_type,
            "excluded": excluded,
            "deduped_duplicates": duplicates,
            "source": "local_index",
            "index_source": _get_meta(conn, "source", ""),
            "index_updated_at": _get_meta(conn, "updated_at", ""),
            "warnings": (["index_missing_auto_rebuilt"] if rebuild else []) + warnings,
        }


def items_by_tag(
    *,
    tag: str,
    also_tags: list[str] | None = None,
    collection: str = "",
    limit: int = 50,
    offset: int = 0,
    include_item_types: list[str] | None = None,
    exclude_item_types: list[str] | None = None,
    fields: list[str] | None = None,
    sort: str = "year_desc",
    dedupe_by: str = "zotero_key",
    index_path: str | Path | None = None,
) -> dict[str, Any]:
    p, rebuild, ensure_error = _ensure_index_or_error(index_path)
    tags = _unique_tags(tag, also_tags)
    lim = max(1, min(int(limit or 50), MAX_LIST_LIMIT))
    off = max(0, int(offset or 0))
    if p is None:
        return _index_missing_payload(
            "list",
            index_path=index_path,
            rebuild_error=ensure_error,
            query={
                "tags": tags,
                "collection": collection,
                "include_item_types": _normalize_item_types(include_item_types),
                "exclude_item_types": _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES),
                "dedupe_by": dedupe_by or "zotero_key",
                "sort": sort or "year_desc",
            },
            limit=lim,
            offset=off,
        )
    with closing(_connect(p)) as conn:
        _init_schema(conn)
        warnings: list[str] = []
        if collection and not _collection_exists(conn, collection):
            warnings.append(f"collection_not_found: {collection}")
            return {
                "query": {"tags": tags, "collection": collection},
                "total": 0,
                "returned": 0,
                "limit": lim,
                "offset": off,
                "next_offset": None,
                "has_more": False,
                "items": [],
                "source": "local_index",
                "index_updated_at": _get_meta(conn, "updated_at", ""),
                "warnings": warnings,
            }
        union_keys: set[str] = set()
        for t in tags:
            union_keys.update(_keys_for_tag(conn, t))
        rows = _filter_rows(conn, union_keys, collection=collection, include_item_types=include_item_types, exclude_item_types=exclude_item_types)
        rows = _sort_rows(rows, sort)
        deduped, duplicates = _dedupe_rows(rows, dedupe_by)
        page = deduped[off : off + lim]
        items = [_row_to_item(conn, row, fields) for row in page]
        total = len(deduped)
        next_offset = off + lim if off + lim < total else None
        return {
            "query": {
                "tags": tags,
                "collection": collection,
                "include_item_types": _normalize_item_types(include_item_types),
                "exclude_item_types": _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES),
                "dedupe_by": dedupe_by or "zotero_key",
                "sort": sort or "year_desc",
            },
            "total": total,
            "returned": len(items),
            "limit": lim,
            "offset": off,
            "next_offset": next_offset,
            "has_more": next_offset is not None,
            "items": items,
            "deduped_duplicates": duplicates,
            "source": "local_index",
            "index_source": _get_meta(conn, "source", ""),
            "index_updated_at": _get_meta(conn, "updated_at", ""),
            "warnings": (["index_missing_auto_rebuilt"] if rebuild else []) + warnings,
        }


def tag_summary(
    *,
    collection: str = "",
    tag_prefixes: list[str] | None = None,
    exclude_item_types: list[str] | None = None,
    include_item_types: list[str] | None = None,
    min_count: int = 1,
    sort: str = "count_desc",
    index_path: str | Path | None = None,
) -> dict[str, Any]:
    p, rebuild, ensure_error = _ensure_index_or_error(index_path)
    prefixes = [str(x) for x in tag_prefixes or [] if str(x)]
    minc = max(1, int(min_count or 1))
    if p is None:
        return _index_missing_payload(
            "summary",
            index_path=index_path,
            rebuild_error=ensure_error,
            query={
                "collection": collection,
                "tag_prefixes": prefixes,
                "include_item_types": _normalize_item_types(include_item_types),
                "exclude_item_types": _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES),
                "min_count": minc,
                "sort": sort or "count_desc",
            },
            collection=collection,
            exclude_item_types=_normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES),
            include_item_types=_normalize_item_types(include_item_types),
        )
    with closing(_connect(p)) as conn:
        _init_schema(conn)
        warnings: list[str] = []
        if collection and not _collection_exists(conn, collection):
            warnings.append(f"collection_not_found: {collection}")
            return {
                "query": {"collection": collection, "tag_prefixes": prefixes},
                "collection": collection,
                "total": 0,
                "total_items_counted": 0,
                "exclude_item_types": _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES),
                "include_item_types": _normalize_item_types(include_item_types),
                "excluded": {},
                "tags": [],
                "source": "local_index",
                "index_updated_at": _get_meta(conn, "updated_at", ""),
                "warnings": warnings,
            }
        clauses = ["1=1"]
        params: list[Any] = []
        include_types = _normalize_item_types(include_item_types)
        exclude_types = _normalize_item_types(exclude_item_types, DEFAULT_EXCLUDE_ITEM_TYPES)
        if include_types:
            clauses.append("i.item_type IN (" + ",".join("?" for _ in include_types) + ")")
            params.extend(include_types)
        elif exclude_types:
            clauses.append("i.item_type NOT IN (" + ",".join("?" for _ in exclude_types) + ")")
            params.extend(exclude_types)
        if collection:
            clauses.append("i.key IN (SELECT item_key FROM item_collections WHERE collection_key = ? OR collection_name = ?)")
            params.extend([collection, collection])
        if prefixes:
            clauses.append("(" + " OR ".join("it.tag LIKE ?" for _ in prefixes) + ")")
            params.extend([pfx + "%" for pfx in prefixes])
        where = " AND ".join(clauses)
        rows = conn.execute(
            f"""
            SELECT it.tag AS tag, COUNT(DISTINCT it.item_key) AS n
            FROM item_tags it
            JOIN items i ON i.key = it.item_key
            WHERE {where}
            GROUP BY it.tag
            HAVING n >= ?
            """,
            params + [minc],
        ).fetchall()

        total_clauses = ["1=1"]
        total_params: list[Any] = []
        if include_types:
            total_clauses.append("i.item_type IN (" + ",".join("?" for _ in include_types) + ")")
            total_params.extend(include_types)
        elif exclude_types:
            total_clauses.append("i.item_type NOT IN (" + ",".join("?" for _ in exclude_types) + ")")
            total_params.extend(exclude_types)
        if collection:
            total_clauses.append("i.key IN (SELECT item_key FROM item_collections WHERE collection_key = ? OR collection_name = ?)")
            total_params.extend([collection, collection])
        total_where = " AND ".join(total_clauses)
        total_items = conn.execute(f"SELECT COUNT(DISTINCT i.key) AS n FROM items i WHERE {total_where}", total_params).fetchone()["n"]
        tags = [{"tag": str(r["tag"]), "count": int(r["n"])} for r in rows]
        if (sort or "count_desc") == "tag_asc":
            tags.sort(key=lambda x: x["tag"])
        else:
            tags.sort(key=lambda x: (-int(x["count"]), x["tag"]))

        excluded: dict[str, int] = {}
        if exclude_types:
            excluded_clauses = ["1=1", "i.item_type IN (" + ",".join("?" for _ in exclude_types) + ")"]
            excluded_params: list[Any] = list(exclude_types)
            if collection:
                excluded_clauses.append("i.key IN (SELECT item_key FROM item_collections WHERE collection_key = ? OR collection_name = ?)")
                excluded_params.extend([collection, collection])
            if prefixes:
                excluded_clauses.append("i.key IN (SELECT item_key FROM item_tags WHERE " + " OR ".join("tag LIKE ?" for _ in prefixes) + ")")
                excluded_params.extend([pfx + "%" for pfx in prefixes])
            excluded_where = " AND ".join(excluded_clauses)
            for r in conn.execute(
                f"SELECT i.item_type AS item_type, COUNT(DISTINCT i.key) AS n FROM items i WHERE {excluded_where} GROUP BY i.item_type",
                excluded_params,
            ).fetchall():
                excluded[str(r["item_type"] or "")] = int(r["n"])

        return {
            "query": {
                "collection": collection,
                "tag_prefixes": prefixes,
                "include_item_types": include_types,
                "exclude_item_types": exclude_types,
                "min_count": minc,
                "sort": sort or "count_desc",
            },
            "collection": collection,
            "total": len(tags),
            "total_items_counted": int(total_items),
            "exclude_item_types": exclude_types,
            "include_item_types": include_types,
            "excluded": excluded,
            "tags": tags,
            "source": "local_index",
            "index_source": _get_meta(conn, "source", ""),
            "index_updated_at": _get_meta(conn, "updated_at", ""),
            "warnings": (["index_missing_auto_rebuilt"] if rebuild else []) + warnings,
        }


def _notes_for_item(conn: sqlite3.Connection, key: str) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT note_key, note_text FROM notes WHERE parent_key = ? ORDER BY note_key", (key,)).fetchall()
    return [{"note_key": str(r["note_key"]), "note_text": str(r["note_text"] or "")} for r in rows]


def _attachments_for_item(conn: sqlite3.Connection, key: str, *, include_pdf_text: bool = False, max_pdf_chars_per_item: int = 0) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows = conn.execute(
        "SELECT attachment_key, title, content_type, local_path, link_mode FROM attachments WHERE parent_key = ? ORDER BY title, attachment_key",
        (key,),
    ).fetchall()
    attachments: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    chars_left = max(0, int(max_pdf_chars_per_item or 0))
    for r in rows:
        att = {
            "attachment_key": str(r["attachment_key"]),
            "title": str(r["title"] or ""),
            "content_type": str(r["content_type"] or ""),
            "has_local_path": bool(r["local_path"]),
            "local_path": str(r["local_path"] or "") if include_pdf_text else "",
            "link_mode": str(r["link_mode"] or ""),
        }
        if include_pdf_text:
            path = str(r["local_path"] or "")
            ctype = str(r["content_type"] or "").lower()
            looks_pdf = "pdf" in ctype or path.lower().endswith(".pdf")
            if not path:
                errors.append({"attachment_key": att["attachment_key"], "error": "local_path_missing"})
            elif not looks_pdf:
                errors.append({"attachment_key": att["attachment_key"], "error": "not_pdf"})
            elif chars_left <= 0:
                errors.append({"attachment_key": att["attachment_key"], "error": "max_pdf_chars_per_item_is_zero"})
            else:
                try:
                    text = extract_pdf_text(path, max_chars=chars_left)
                    att["pdf_text"] = text
                    chars_left = max(0, chars_left - len(text))
                except Exception as exc:
                    errors.append({"attachment_key": att["attachment_key"], "error": str(exc)})
        attachments.append(att)
    return attachments, errors


def batch_fetch(
    *,
    keys: list[str],
    include_notes: bool = False,
    include_attachments: bool = False,
    include_pdf_text: bool = False,
    max_pdf_chars_per_item: int = 0,
    fields: list[str] | None = None,
    index_path: str | Path | None = None,
) -> dict[str, Any]:
    p, rebuild, ensure_error = _ensure_index_or_error(index_path)
    requested_keys = [str(k).strip() for k in keys or [] if str(k).strip()]
    if p is None:
        return _index_missing_payload(
            "batch",
            index_path=index_path,
            rebuild_error=ensure_error,
            requested=len(requested_keys),
            missing=requested_keys,
            include_notes=bool(include_notes),
            include_attachments=bool(include_attachments or include_pdf_text),
            include_pdf_text=bool(include_pdf_text),
        )
    with closing(_connect(p)) as conn:
        _init_schema(conn)
        items: list[dict[str, Any]] = []
        missing: list[str] = []
        error_per_item: dict[str, list[dict[str, Any]]] = {}
        for key in requested_keys:
            row = conn.execute("SELECT * FROM items WHERE key = ?", (key,)).fetchone()
            if not row:
                missing.append(key)
                continue
            item = _row_to_item(conn, row, fields or ["key", "title", "authors", "year", "publication", "doi", "tags", "collections", "item_type", "url", "abstract"])
            if include_notes:
                item["notes"] = _notes_for_item(conn, key)
            if include_attachments or include_pdf_text:
                attachments, errors = _attachments_for_item(
                    conn,
                    key,
                    include_pdf_text=include_pdf_text,
                    max_pdf_chars_per_item=max_pdf_chars_per_item,
                )
                item["attachments"] = attachments
                if errors:
                    error_per_item[key] = errors
            items.append(item)
        return {
            "requested": len(requested_keys),
            "returned": len(items),
            "missing": missing,
            "items": items,
            "include_notes": bool(include_notes),
            "include_attachments": bool(include_attachments or include_pdf_text),
            "include_pdf_text": bool(include_pdf_text),
            "error_per_item": error_per_item,
            "source": "local_index",
            "index_source": _get_meta(conn, "source", ""),
            "index_updated_at": _get_meta(conn, "updated_at", ""),
            "warnings": ["index_missing_auto_rebuilt"] if rebuild else [],
        }


__all__ = [
    "DEFAULT_EXCLUDE_ITEM_TYPES",
    "batch_fetch",
    "count_by_tag",
    "ensure_index",
    "index_status",
    "items_by_tag",
    "rebuild_index",
    "tag_summary",
    "zotero_index_path",
    "_init_schema",
]
