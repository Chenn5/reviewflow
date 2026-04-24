from __future__ import annotations

import json
import os
import re
import time
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable
from urllib.parse import quote

import requests

ELSEVIER_API_BASE = "https://api.elsevier.com"


class ElsevierConfigError(RuntimeError):
    pass


class ElsevierApiError(RuntimeError):
    def __init__(self, message: str, *, status_code: int | None = None, url: str | None = None, body: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.url = url
        self.body = body


@dataclass(frozen=True)
class ElsevierConfig:
    api_key: str
    insttoken: str | None = None
    api_base: str = ELSEVIER_API_BASE
    timeout: float = 30.0
    user_agent: str = "ReviewFlow/0.5 (+local research workflow)"

    @classmethod
    def from_env(cls) -> "ElsevierConfig":
        api_key = os.environ.get("ELSEVIER_API_KEY") or os.environ.get("X_ELS_APIKEY")
        insttoken = os.environ.get("ELSEVIER_INSTTOKEN") or os.environ.get("X_ELS_INSTTOKEN")
        api_base = os.environ.get("ELSEVIER_API_BASE", ELSEVIER_API_BASE)
        if not api_key:
            raise ElsevierConfigError(
                "Missing ELSEVIER_API_KEY. Set it in your shell or .env before using Elsevier connectors."
            )
        return cls(api_key=api_key.strip(), insttoken=(insttoken or "").strip() or None, api_base=api_base.rstrip("/"))


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _first(value: Any, default: str = "") -> str:
    if value is None:
        return default
    if isinstance(value, list):
        if not value:
            return default
        return _first(value[0], default)
    if isinstance(value, dict):
        for key in ("$", "_", "value", "text"):
            if key in value:
                return str(value[key] or default)
        return default
    return str(value)


def _strip_tags_from_xml(xml_text: str) -> str:
    """Extract readable text from Elsevier XML without requiring lxml.

    This is intentionally conservative and keeps only text nodes. It is for AI
    context/snippets, not for preserving article structure.
    """
    if not xml_text:
        return ""
    try:
        root = ET.fromstring(xml_text.encode("utf-8"))
        parts: list[str] = []
        for elem in root.iter():
            txt = (elem.text or "").strip()
            if txt:
                parts.append(txt)
            tail = (elem.tail or "").strip()
            if tail:
                parts.append(tail)
        text = "\n".join(parts)
    except ET.ParseError:
        text = re.sub(r"<[^>]+>", " ", xml_text)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _truncate(text: str, max_chars: int | None) -> str:
    if max_chars is None or max_chars <= 0 or len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + f"\n\n[TRUNCATED to {max_chars} characters by ReviewFlow]"


def normalize_scopus_entry(entry: dict[str, Any]) -> dict[str, Any]:
    """Normalize one Scopus Search API entry into ReviewFlow-friendly metadata."""
    doi = entry.get("prism:doi") or entry.get("doi") or ""
    title = entry.get("dc:title") or entry.get("title") or ""
    creators = entry.get("dc:creator") or entry.get("creator") or ""
    publication = entry.get("prism:publicationName") or entry.get("source-title") or ""
    cover_date = entry.get("prism:coverDate") or entry.get("coverDate") or entry.get("date") or ""
    eid = entry.get("eid") or ""
    scopus_id = entry.get("dc:identifier") or entry.get("scopus-id") or ""
    if scopus_id and isinstance(scopus_id, str) and scopus_id.startswith("SCOPUS_ID:"):
        scopus_id = scopus_id.split(":", 1)[1]
    citedby = entry.get("citedby-count") or entry.get("citedby_count") or ""
    subtype = entry.get("subtypeDescription") or entry.get("subtype") or ""
    return {
        "title": _first(title),
        "authors": _first(creators),
        "year": str(_first(cover_date))[:4],
        "date": _first(cover_date),
        "publication": _first(publication),
        "doi": _first(doi),
        "eid": _first(eid),
        "scopus_id": _first(scopus_id),
        "citedby_count": _first(citedby),
        "document_type": _first(subtype),
        "openaccess": _first(entry.get("openaccess")),
        "source": "scopus",
        "raw": entry,
    }


def normalize_sciencedirect_entry(entry: dict[str, Any]) -> dict[str, Any]:
    """Normalize one ScienceDirect Search API entry."""
    doi = entry.get("prism:doi") or entry.get("doi") or ""
    title = entry.get("dc:title") or entry.get("title") or ""
    creators = entry.get("authors") or entry.get("dc:creator") or ""
    publication = entry.get("prism:publicationName") or entry.get("publicationName") or ""
    cover_date = entry.get("prism:coverDate") or entry.get("coverDate") or entry.get("load-date") or ""
    pii = entry.get("pii") or entry.get("prism:pii") or ""
    return {
        "title": _first(title),
        "authors": _first(creators),
        "year": str(_first(cover_date))[:4],
        "date": _first(cover_date),
        "publication": _first(publication),
        "doi": _first(doi),
        "pii": _first(pii),
        "openaccess": _first(entry.get("openaccess")),
        "source": "sciencedirect",
        "raw": entry,
    }


class ElsevierClient:
    def __init__(self, config: ElsevierConfig | None = None) -> None:
        self.config = config or ElsevierConfig.from_env()
        self.session = requests.Session()

    def headers(self, accept: str = "application/json") -> dict[str, str]:
        h = {
            "X-ELS-APIKey": self.config.api_key,
            "Accept": accept,
            "User-Agent": self.config.user_agent,
        }
        if self.config.insttoken:
            h["X-ELS-Insttoken"] = self.config.insttoken
        return h

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        accept: str = "application/json",
        retries: int = 2,
    ) -> requests.Response:
        url = self.config.api_base.rstrip("/") + (path if path.startswith("/") else "/" + path)
        last: Exception | None = None
        for attempt in range(retries + 1):
            try:
                resp = self.session.request(
                    method.upper(), url, params=params or {}, json=json_body, headers=self.headers(accept=accept), timeout=self.config.timeout
                )
                if resp.status_code in {429, 500, 502, 503, 504} and attempt < retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                if resp.status_code >= 400:
                    raise ElsevierApiError(
                        f"Elsevier API HTTP {resp.status_code}: {resp.text[:500]}",
                        status_code=resp.status_code,
                        url=resp.url,
                        body=resp.text[:2000],
                    )
                return resp
            except requests.RequestException as exc:
                last = exc
                if attempt < retries:
                    time.sleep(1.5 * (attempt + 1))
                    continue
                raise ElsevierApiError(f"Elsevier API request failed: {exc}", url=url) from exc
        raise ElsevierApiError(f"Elsevier API request failed: {last}", url=url)

    def _json(self, method: str, path: str, *, params: dict[str, Any] | None = None, json_body: dict[str, Any] | None = None) -> dict[str, Any]:
        resp = self._request(method, path, params=params, json_body=json_body, accept="application/json")
        try:
            return resp.json()
        except json.JSONDecodeError as exc:
            raise ElsevierApiError(f"Elsevier API did not return JSON: {resp.text[:500]}", status_code=resp.status_code, url=resp.url) from exc

    def scopus_search(self, query: str, *, count: int = 25, start: int = 0, view: str = "STANDARD", sort: str | None = "-coverDate") -> dict[str, Any]:
        params: dict[str, Any] = {
            "query": query,
            "count": max(1, min(int(count), 200)),
            "start": max(0, int(start)),
            "view": view,
            "httpAccept": "application/json",
        }
        if sort:
            params["sort"] = sort
        payload = self._json("GET", "/content/search/scopus", params=params)
        sr = payload.get("search-results") or {}
        entries = [normalize_scopus_entry(e) for e in _as_list(sr.get("entry")) if isinstance(e, dict)]
        return {
            "query": query,
            "total_results": _first(sr.get("opensearch:totalResults")),
            "start_index": _first(sr.get("opensearch:startIndex")),
            "items_per_page": _first(sr.get("opensearch:itemsPerPage")),
            "entries": entries,
            "raw": payload,
        }

    def scopus_abstract(
        self,
        identifier: str,
        *,
        identifier_type: str = "doi",
        view: str = "FULL",
    ) -> dict[str, Any]:
        ident_type = identifier_type.lower().strip()
        if ident_type not in {"doi", "eid", "scopus_id", "pubmed_id", "pii"}:
            raise ValueError("identifier_type must be one of doi, eid, scopus_id, pubmed_id, pii")
        path_ident = quote(identifier.strip(), safe="")
        payload = self._json("GET", f"/content/abstract/{ident_type}/{path_ident}", params={"view": view, "httpAccept": "application/json"})
        return payload

    def sciencedirect_search(self, query: str, *, count: int = 25, start: int = 0, view: str = "STANDARD") -> dict[str, Any]:
        params = {
            "query": query,
            "count": max(1, min(int(count), 200)),
            "start": max(0, int(start)),
            "view": view,
            "httpAccept": "application/json",
        }
        try:
            payload = self._json("GET", "/content/search/sciencedirect", params=params)
        except ElsevierApiError as exc:
            # Some older documentation and client libraries refer to the same
            # service as scidir. Keeping a fallback makes the connector more
            # robust across institutional API configurations.
            if exc.status_code in {400, 404}:
                payload = self._json("GET", "/content/search/scidir", params=params)
            else:
                raise
        sr = payload.get("search-results") or payload.get("resultsFound") or {}
        if isinstance(sr, dict):
            raw_entries = _as_list(sr.get("entry") or sr.get("results"))
            total = _first(sr.get("opensearch:totalResults") or sr.get("resultsFound"))
        else:
            raw_entries = []
            total = ""
        entries = [normalize_sciencedirect_entry(e) for e in raw_entries if isinstance(e, dict)]
        return {"query": query, "total_results": total, "entries": entries, "raw": payload}

    def article_by_doi(self, doi: str, *, accept: str = "text/xml", max_chars: int | None = 80000) -> dict[str, Any]:
        path = f"/content/article/doi/{quote(doi.strip(), safe='')}"
        resp = self._request("GET", path, params={"view": "FULL"}, accept=accept)
        content = resp.text
        text = _strip_tags_from_xml(content) if "xml" in accept or content.lstrip().startswith("<") else content
        return {
            "identifier_type": "doi",
            "identifier": doi,
            "content_type": resp.headers.get("Content-Type", ""),
            "text": _truncate(text, max_chars),
            "raw_text_length": len(text),
            "url": resp.url,
        }

    def article_by_pii(self, pii: str, *, accept: str = "text/xml", max_chars: int | None = 80000) -> dict[str, Any]:
        path = f"/content/article/pii/{quote(pii.strip(), safe='')}"
        resp = self._request("GET", path, params={"view": "FULL"}, accept=accept)
        content = resp.text
        text = _strip_tags_from_xml(content) if "xml" in accept or content.lstrip().startswith("<") else content
        return {
            "identifier_type": "pii",
            "identifier": pii,
            "content_type": resp.headers.get("Content-Type", ""),
            "text": _truncate(text, max_chars),
            "raw_text_length": len(text),
            "url": resp.url,
        }

    def supplement_candidates(
        self,
        query: str,
        *,
        existing_dois: Iterable[str] = (),
        max_results: int = 25,
        sources: tuple[str, ...] = ("scopus", "sciencedirect"),
    ) -> dict[str, Any]:
        existing = {d.strip().lower() for d in existing_dois if d and str(d).strip()}
        seen: set[str] = set()
        candidates: list[dict[str, Any]] = []
        if "scopus" in sources:
            res = self.scopus_search(query, count=max_results)
            for item in res.get("entries", []):
                doi = (item.get("doi") or "").strip().lower()
                key = doi or item.get("eid") or item.get("title") or ""
                if doi and doi in existing:
                    continue
                if key in seen:
                    continue
                seen.add(key)
                candidates.append(item)
        if "sciencedirect" in sources:
            try:
                res = self.sciencedirect_search(query, count=max_results)
            except ElsevierApiError as exc:
                res = {"entries": [], "error": str(exc)}
            for item in res.get("entries", []):
                doi = (item.get("doi") or "").strip().lower()
                key = doi or item.get("pii") or item.get("title") or ""
                if doi and doi in existing:
                    continue
                if key in seen:
                    continue
                seen.add(key)
                candidates.append(item)
        return {"query": query, "existing_dois_excluded": len(existing), "candidate_count": len(candidates), "candidates": candidates[:max_results]}


def write_json(data: Any, out: str | Path) -> Path:
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
