from __future__ import annotations

import os
import re
import sqlite3
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

import requests

DEFAULT_ZOTERO_LOCAL_API = "http://localhost:23119/api"
_COLLECTION_NAME_CACHE: dict[str, str] = {}


def base_url() -> str:
    return os.environ.get("ZOTERO_LOCAL_API", DEFAULT_ZOTERO_LOCAL_API).rstrip("/")


def data_dir_candidates() -> list[Path]:
    env = os.environ.get("ZOTERO_DATA_DIR") or os.environ.get("ZOTERO_STORAGE_ROOT")
    candidates: list[Path] = []
    if env:
        candidates.append(Path(env).expanduser())
    candidates.extend([
        Path.home() / "Zotero",
        Path.home() / "zotero",
        Path.home() / "Documents" / "Zotero",
        Path.home() / "Documents" / "Zotero.nosync",
    ])
    out: list[Path] = []
    seen: set[str] = set()
    for p in candidates:
        s = str(p)
        if s not in seen:
            seen.add(s)
            out.append(p)
    return out


def _endpoint(path: str) -> str:
    if not path.startswith("/"):
        path = "/" + path
    return base_url() + path


def _get(path: str, params: dict[str, Any] | None = None, timeout: float = 10.0) -> Any:
    resp = requests.get(_endpoint(path), params=params or {}, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def search_items(query: str, limit: int = 10) -> list[dict[str, Any]]:
    q = (query or "").strip()
    if not q:
        return []
    lim = max(1, min(int(limit), 50))
    data = _get("/users/0/items", {"q": q, "qmode": "everything", "limit": lim, "format": "json"})
    return [x for x in data if isinstance(x, dict)]


def item_by_key(key: str) -> dict[str, Any]:
    return _get(f"/users/0/items/{key}", {"format": "json"})


def children_for_item(key: str, limit: int = 100) -> list[dict[str, Any]]:
    data = _get(f"/users/0/items/{key}/children", {"format": "json", "limit": limit})
    return [x for x in data if isinstance(x, dict)]


def collection_name(collection_key: str) -> str:
    key = (collection_key or "").strip()
    if not key:
        return ""
    if key in _COLLECTION_NAME_CACHE:
        return _COLLECTION_NAME_CACHE[key]
    try:
        data = _get(f"/users/0/collections/{key}", {"format": "json"})
        name = str(((data or {}).get("data") or {}).get("name") or "")
    except Exception:
        name = ""
    _COLLECTION_NAME_CACHE[key] = name
    return name


def _creator_string(data: dict[str, Any]) -> str:
    names: list[str] = []
    for c in data.get("creators") or []:
        if not isinstance(c, dict):
            continue
        if c.get("name"):
            names.append(str(c["name"]))
        else:
            names.append(" ".join(x for x in [str(c.get("firstName") or "").strip(), str(c.get("lastName") or "").strip()] if x))
    return "; ".join(x for x in names if x)


def format_zotero_item(item: dict[str, Any]) -> dict[str, Any]:
    data = item.get("data", {}) if isinstance(item, dict) else {}
    key = item.get("key") or data.get("key") or ""
    tags = [t.get("tag") for t in data.get("tags") or [] if isinstance(t, dict) and t.get("tag")]
    collection_keys = [str(x) for x in data.get("collections") or [] if x]
    return {
        "zotero_key": key,
        "title": data.get("title") or key,
        "authors": _creator_string(data),
        "year": str(data.get("date") or "")[:4],
        "date": data.get("date") or "",
        "publication": data.get("publicationTitle") or data.get("journalAbbreviation") or "",
        "doi": data.get("DOI") or "",
        "url": data.get("url") or ("https://doi.org/" + str(data.get("DOI")) if data.get("DOI") else f"zotero://select/library/items/{key}"),
        "abstract": data.get("abstractNote") or "",
        "tags": tags,
        "collection_keys": collection_keys,
        "collections": [name for name in (collection_name(x) for x in collection_keys) if name],
        "item_type": data.get("itemType") or "",
    }


def attachment_candidates(parent_key: str) -> list[dict[str, Any]]:
    children = children_for_item(parent_key)
    attachments: list[dict[str, Any]] = []
    for child in children:
        data = child.get("data", {}) if isinstance(child, dict) else {}
        if data.get("itemType") != "attachment":
            continue
        key = child.get("key") or data.get("key")
        title = data.get("title") or data.get("filename") or key
        content_type = data.get("contentType") or ""
        path = data.get("path") or ""
        filename = data.get("filename") or _filename_from_storage_path(path) or title
        attachments.append({
            "attachment_key": key,
            "title": title,
            "content_type": content_type,
            "path": path,
            "filename": filename,
            "is_pdf": "pdf" in content_type.lower() or str(filename).lower().endswith(".pdf"),
        })
    return attachments


def _filename_from_storage_path(path: str) -> str:
    if not path:
        return ""
    if path.startswith("storage:"):
        return path.split(":", 1)[1]
    return Path(path).name


def resolve_attachment_path(attachment_key: str, path_field: str = "", filename: str = "") -> Path | None:
    """Resolve a Zotero attachment path without modifying Zotero.

    For stored attachments, Zotero uses data_dir/storage/<attachmentKey>/<filename>.
    Linked files may appear as absolute paths or file:// URLs.
    """
    path_field = (path_field or "").strip()
    if path_field.startswith("file://"):
        parsed = urlparse(path_field)
        raw_path = parsed.path if parsed.scheme == "file" else path_field.removeprefix("file://")
        p = Path(unquote(raw_path)).expanduser()
        return p if p.exists() else None
    if path_field and not path_field.startswith("storage:"):
        p = Path(path_field).expanduser()
        return p if p.exists() else None
    fn = filename or _filename_from_storage_path(path_field)
    if not fn or not attachment_key:
        return None
    for data_dir in data_dir_candidates():
        candidate = data_dir / "storage" / attachment_key / fn
        if candidate.exists():
            return candidate
    return None


def extract_pdf_text(path: str | Path, max_chars: int = 40000, max_pages: int = 20) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("pypdf is required for PDF text extraction. Install with: pip install pypdf") from exc
    p = Path(path)
    reader = PdfReader(str(p))
    parts: list[str] = []
    for i, page in enumerate(reader.pages[: max(1, max_pages)]):
        try:
            txt = page.extract_text() or ""
        except Exception:
            txt = ""
        if txt.strip():
            parts.append(f"[PDF page {i + 1}]\n{txt.strip()}")
        if sum(len(x) for x in parts) >= max_chars:
            break
    text = "\n\n".join(parts)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) > max_chars:
        text = text[:max_chars].rstrip() + f"\n\n[TRUNCATED to {max_chars} characters by ReviewFlow]"
    return text


def fetch_item_context(zotero_key: str, *, include_pdf_text: bool = False, max_chars: int = 40000, max_pages: int = 20) -> dict[str, Any]:
    item = item_by_key(zotero_key)
    meta = format_zotero_item(item)
    children = children_for_item(zotero_key)
    notes: list[str] = []
    attachments: list[dict[str, Any]] = []
    for child in children:
        data = child.get("data", {}) if isinstance(child, dict) else {}
        item_type = data.get("itemType")
        if item_type == "note" and data.get("note"):
            notes.append(str(data.get("note")))
        elif item_type == "attachment":
            key = child.get("key") or data.get("key") or ""
            links = child.get("links") if isinstance(child.get("links"), dict) else {}
            enclosure = links.get("enclosure") if isinstance(links.get("enclosure"), dict) else {}
            enclosure_href = str(enclosure.get("href") or "")
            att = {
                "attachment_key": key,
                "title": data.get("title") or data.get("filename") or key,
                "content_type": data.get("contentType") or "",
                "filename": data.get("filename") or _filename_from_storage_path(data.get("path") or ""),
                "has_local_path": False,
                "pdf_text": "",
            }
            resolved = resolve_attachment_path(key, data.get("path") or enclosure_href, att["filename"])
            if resolved:
                att["has_local_path"] = True
                att["local_path_hint"] = str(resolved.name)
                if include_pdf_text and str(resolved).lower().endswith(".pdf"):
                    try:
                        att["pdf_text"] = extract_pdf_text(resolved, max_chars=max_chars, max_pages=max_pages)
                    except Exception as exc:
                        att["pdf_text_error"] = str(exc)
            attachments.append(att)
    return {"metadata": meta, "notes": notes, "attachments": attachments}


def search_items_by_doi(doi: str, limit: int = 10) -> list[dict[str, Any]]:
    doi_n = (doi or '').strip().lower()
    if not doi_n:
        return []
    candidates = search_items(doi_n, limit=max(10, limit))
    out = []
    for item in candidates:
        meta = format_zotero_item(item)
        if (meta.get('doi') or '').strip().lower() == doi_n:
            out.append(item)
    return out[:limit]


def search_items_by_title(title: str, limit: int = 10) -> list[dict[str, Any]]:
    q = (title or '').strip()
    if not q:
        return []
    data = _get('/users/0/items', {'q': q, 'qmode': 'titleCreatorYear', 'limit': max(1, min(int(limit), 50)), 'format': 'json'})
    return [x for x in data if isinstance(x, dict)]


def find_item_by_doi(doi: str) -> dict[str, Any] | None:
    matches = search_items_by_doi(doi, limit=3)
    if not matches:
        key = _find_item_key_by_doi_from_index(doi, force_rebuild=False) or _find_item_key_by_doi_from_index(doi, force_rebuild=True)
        return fetch_item_context(key, include_pdf_text=False) if key else None
    item = matches[0]
    key = (item.get('key') or (item.get('data') or {}).get('key') or '')
    if not key:
        return None
    return fetch_item_context(key, include_pdf_text=False)


def _find_item_key_by_doi_from_index(doi: str, *, force_rebuild: bool = False) -> str:
    doi_n = (doi or "").strip().lower()
    if not doi_n:
        return ""
    try:
        from reviewflow.zotero.index import ensure_index, rebuild_index, zotero_index_path

        if force_rebuild:
            rebuild_index(source="local_api", include_notes=True, include_attachments=True, force=True)
        else:
            ensure_index()
        path = zotero_index_path()
        with sqlite3.connect(str(path)) as conn:
            row = conn.execute(
                "SELECT key FROM items WHERE lower(doi) = ? AND item_type NOT IN ('attachment', 'note') ORDER BY date_modified DESC LIMIT 1",
                (doi_n,),
            ).fetchone()
        return str(row[0]) if row else ""
    except Exception:
        return ""


def find_best_item(doi: str = '', title: str = '') -> dict[str, Any] | None:
    if doi:
        item = find_item_by_doi(doi)
        if item:
            return item
    title_q = (title or '').strip()
    if not title_q:
        return None
    matches = search_items_by_title(title_q, limit=5)
    if not matches:
        return None
    return fetch_item_context((matches[0].get('key') or (matches[0].get('data') or {}).get('key') or ''), include_pdf_text=False)
