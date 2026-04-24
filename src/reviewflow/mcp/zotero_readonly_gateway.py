from __future__ import annotations

import argparse
import json
import os
from typing import Any
from urllib.parse import quote

import requests

DEFAULT_ZOTERO_LOCAL_API = "http://localhost:23119/api"


def _base_url() -> str:
    return os.environ.get("ZOTERO_LOCAL_API", DEFAULT_ZOTERO_LOCAL_API).rstrip("/")


def _get(path: str, params: dict[str, Any] | None = None, timeout: float = 12.0) -> Any:
    if not path.startswith("/"):
        path = "/" + path
    url = _base_url() + path
    resp = requests.get(url, params=params or {}, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def _creators(data: dict[str, Any]) -> str:
    names: list[str] = []
    for creator in data.get("creators") or []:
        if not isinstance(creator, dict):
            continue
        if creator.get("name"):
            names.append(str(creator["name"]))
        else:
            first = str(creator.get("firstName") or "").strip()
            last = str(creator.get("lastName") or "").strip()
            full = " ".join(x for x in [first, last] if x)
            if full:
                names.append(full)
    return "; ".join(names)


def _canonical_url(key: str, data: dict[str, Any]) -> str:
    doi = (data.get("DOI") or "").strip()
    if doi:
        return "https://doi.org/" + quote(doi, safe="/.:;()")
    url = (data.get("url") or "").strip()
    if url:
        return url
    return f"zotero://select/library/items/{key}"


def _format_item(item: dict[str, Any]) -> dict[str, Any]:
    data = item.get("data", {}) if isinstance(item, dict) else {}
    key = item.get("key") or data.get("key") or ""
    title = data.get("title") or data.get("name") or key
    year = str(data.get("date") or "")[:4]
    creators = _creators(data)
    publication = data.get("publicationTitle") or data.get("journalAbbreviation") or data.get("websiteTitle") or ""
    abstract = data.get("abstractNote") or ""
    tags = [t.get("tag") for t in data.get("tags") or [] if isinstance(t, dict) and t.get("tag")]
    return {
        "id": key,
        "title": title,
        "url": _canonical_url(key, data),
        "text": "\n".join(
            x
            for x in [
                f"Title: {title}",
                f"Authors: {creators}" if creators else "",
                f"Year/Date: {data.get('date', '')}" if data.get("date") else "",
                f"Publication: {publication}" if publication else "",
                f"DOI: {data.get('DOI', '')}" if data.get("DOI") else "",
                f"Tags: {', '.join(tags)}" if tags else "",
                f"Abstract: {abstract}" if abstract else "",
            ]
            if x
        ),
        "metadata": {
            "zotero_key": key,
            "item_type": data.get("itemType"),
            "creators": creators,
            "year": year,
            "publication": publication,
            "doi": data.get("DOI"),
            "tags": tags,
        },
    }


def _children_text(key: str, limit: int = 50) -> str:
    """Return child notes/attachment hints without exposing local file paths."""
    try:
        children = _get(f"/users/0/items/{key}/children", params={"format": "json", "limit": limit})
    except Exception:
        return ""
    blocks: list[str] = []
    for child in children if isinstance(children, list) else []:
        data = child.get("data", {}) if isinstance(child, dict) else {}
        item_type = data.get("itemType")
        if item_type == "note":
            note = str(data.get("note") or "")
            if note:
                blocks.append("Note: " + note[:4000])
        elif item_type == "attachment":
            title = data.get("title") or "Attachment"
            ctype = data.get("contentType") or ""
            blocks.append(f"Attachment available in Zotero: {title} ({ctype})")
    return "\n".join(blocks)


def create_server():
    try:
        from fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "fastmcp is required for the ReviewFlow MCP gateway. Install with: pip install -r requirements-mcp.txt"
        ) from exc

    instructions = """
    ReviewFlow Zotero read-only MCP gateway.
    Use search to find Zotero items and fetch to retrieve complete metadata,
    abstracts, tags, and Zotero notes for a single Zotero item key. This server
    intentionally exposes no write/delete/move tools.
    """
    mcp = FastMCP(name="ReviewFlow Zotero Read-Only", instructions=instructions)

    @mcp.tool()
    async def search(query: str, limit: int = 10) -> dict[str, list[dict[str, Any]]]:
        """Search the local Zotero library. Use this when the user asks for papers in Zotero."""
        q = (query or "").strip()
        lim = max(1, min(int(limit or 10), 25))
        if not q:
            return {"results": []}
        data = _get(
            "/users/0/items",
            params={"q": q, "qmode": "everything", "limit": lim, "format": "json", "sort": "date", "direction": "desc"},
        )
        results = [_format_item(item) for item in data if isinstance(item, dict)]
        return {"results": results}

    @mcp.tool()
    async def fetch(id: str) -> dict[str, Any]:
        """Fetch one Zotero item by Zotero item key returned by search."""
        key = (id or "").strip()
        if not key:
            raise ValueError("fetch requires a Zotero item key")
        item = _get(f"/users/0/items/{key}", params={"format": "json"})
        result = _format_item(item)
        child_text = _children_text(key)
        if child_text:
            result["text"] += "\n\nChild notes and attachments:\n" + child_text
        return result

    @mcp.tool()
    async def recent(limit: int = 10) -> dict[str, list[dict[str, Any]]]:
        """Return recently added Zotero items. Use this when the user asks for recent Zotero additions."""
        lim = max(1, min(int(limit or 10), 25))
        data = _get("/users/0/items", params={"limit": lim, "sort": "dateAdded", "direction": "desc", "format": "json"})
        return {"results": [_format_item(item) for item in data if isinstance(item, dict)]}

    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ReviewFlow Zotero read-only MCP gateway")
    parser.add_argument("--transport", default=os.environ.get("REVIEWFLOW_MCP_TRANSPORT", "sse"), choices=["sse", "stdio", "streamable-http"])
    parser.add_argument("--host", default=os.environ.get("REVIEWFLOW_MCP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("REVIEWFLOW_MCP_PORT", "8010")))
    args = parser.parse_args()
    server = create_server()
    if args.transport == "stdio":
        server.run(transport="stdio")
    else:
        server.run(transport=args.transport, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
