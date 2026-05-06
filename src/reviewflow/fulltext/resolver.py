from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.parse import quote

import requests

from reviewflow.connectors.zotero_fulltext import find_item_by_doi
from reviewflow.elsevier.client import ElsevierApiError, ElsevierClient, ElsevierConfigError
from reviewflow.fulltext.pdf_semantics import candidate_supplementary_reason
from reviewflow.fulltext.publisher_routes import build_publisher_route, identify_publisher

DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.I)
PDF_URL_RE = re.compile(r"https?://[^\s'\"]+?\.pdf(?:\?[^\s'\"]*)?", re.I)


@dataclass(frozen=True)
class ResolverConfig:
    timeout: float = 30.0
    user_agent: str = "ReviewFlow/0.7 (+local DOI fulltext resolver)"
    unpaywall_email: str | None = None
    crossref_mailto: str | None = None

    @classmethod
    def from_env(cls) -> "ResolverConfig":
        email = os.environ.get("UNPAYWALL_EMAIL") or os.environ.get("REVIEWFLOW_CONTACT_EMAIL") or os.environ.get("CONTACT_EMAIL")
        crossref_mailto = os.environ.get("CROSSREF_MAILTO") or email
        return cls(unpaywall_email=(email or None), crossref_mailto=(crossref_mailto or None))


def normalize_doi(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return ""
    raw = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", raw, flags=re.I)
    raw = re.sub(r"^doi:\s*", "", raw, flags=re.I)
    m = DOI_RE.search(raw)
    return m.group(0) if m else raw


def guess_publisher(doi: str, publisher_hint: str = "", landing_url: str = "") -> str:
    return identify_publisher(doi, publisher_hint=publisher_hint, landing_url=landing_url)


def _requests_session(cfg: ResolverConfig) -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": cfg.user_agent, "Accept": "application/json, text/plain, */*"})
    return s


def _doi_url(doi: str) -> str:
    return f"https://doi.org/{quote(normalize_doi(doi), safe='') }"


def _landing_url_from_doi(doi: str, cfg: ResolverConfig) -> str:
    url = _doi_url(doi)
    try:
        resp = _requests_session(cfg).get(url, allow_redirects=True, timeout=cfg.timeout, headers={"Accept": "text/html,application/xhtml+xml"})
        if resp.ok and resp.url:
            return resp.url
    except requests.RequestException:
        pass
    return url


def _crossref_metadata(doi: str, cfg: ResolverConfig) -> dict[str, Any]:
    url = f"https://api.crossref.org/works/{quote(normalize_doi(doi), safe='')}"
    headers = {"Accept": "application/json"}
    if cfg.crossref_mailto:
        headers["User-Agent"] = f"{cfg.user_agent}; mailto:{cfg.crossref_mailto}"
    try:
        resp = _requests_session(cfg).get(url, headers=headers, timeout=cfg.timeout)
        resp.raise_for_status()
        payload = resp.json()
        return payload.get("message") or {}
    except Exception:
        return {}


def _unpaywall(doi: str, cfg: ResolverConfig) -> dict[str, Any]:
    if not cfg.unpaywall_email:
        return {"enabled": False, "reason": "missing_unpaywall_email"}
    url = f"https://api.unpaywall.org/v2/{quote(normalize_doi(doi), safe='')}"
    try:
        resp = _requests_session(cfg).get(url, params={"email": cfg.unpaywall_email}, timeout=cfg.timeout)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:
        return {"enabled": True, "error": str(exc)}


def _normalize_crossref_links(msg: dict[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for link in msg.get("link") or []:
        if not isinstance(link, dict):
            continue
        out.append(
            {
                "source": "crossref",
                "kind": "fulltext-link",
                "url": link.get("URL") or link.get("url") or "",
                "content_type": link.get("content-type") or link.get("content_type") or "",
                "content_version": link.get("content-version") or link.get("content_version") or "",
                "intended_application": link.get("intended-application") or link.get("intended_application") or "",
            }
        )
    return [x for x in out if x.get("url")]


def _oa_candidates(unpaywall_payload: dict[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for loc in (unpaywall_payload.get("oa_locations") or []):
        if not isinstance(loc, dict):
            continue
        pdf_url = loc.get("url_for_pdf") or ""
        best_url = pdf_url or loc.get("url") or loc.get("url_for_landing_page") or ""
        out.append(
            {
                "source": "unpaywall",
                "kind": "oa-pdf" if pdf_url else "oa-url",
                "url": best_url,
                "content_type": "application/pdf" if pdf_url else "text/html",
                "host_type": loc.get("host_type") or "",
                "version": loc.get("version") or "",
                "license": loc.get("license") or "",
                "is_best": bool(loc == unpaywall_payload.get("best_oa_location")),
            }
        )
    return [x for x in out if x.get("url")]


def _elsevier_candidates(doi: str) -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    try:
        client = ElsevierClient()
    except ElsevierConfigError:
        return [], None
    try:
        payload = client.article_by_doi(doi, accept="text/xml", max_chars=500000)
    except ElsevierApiError:
        return [], None
    text = payload.get("text") or ""
    pdfs = []
    for url in sorted(set(PDF_URL_RE.findall(text))):
        pdfs.append({"source": "elsevier", "kind": "publisher-pdf", "url": url, "content_type": "application/pdf"})
    if payload.get("url"):
        pdfs.append({"source": "elsevier", "kind": "publisher-pdf", "url": payload["url"], "content_type": "application/pdf"})
        pdfs.append({"source": "elsevier", "kind": "publisher-xml", "url": payload["url"], "content_type": payload.get("content_type") or "text/xml"})
    return pdfs, payload


def _candidate_score(candidate: dict[str, Any], preferred_kind: str = "pdf") -> int:
    """Rank download candidates from best to worst.

    Heuristics intentionally prefer stable, directly downloadable publisher PDFs
    (e.g. Elsevier S3 main.pdf / Springer direct PDFs) over API wrapper/object links,
    supplementary files, accepted manuscripts, or landing pages.
    """
    url = str(candidate.get("url") or "")
    url_l = url.lower()
    source = str(candidate.get("source") or "").lower()
    kind = str(candidate.get("kind") or "").lower()
    ctype = str(candidate.get("content_type") or "").lower()
    host_type = str(candidate.get("host_type") or "").lower()
    score = 0

    is_pdf = ("pdf" in ctype) or kind.endswith("pdf") or url_l.endswith(".pdf") or ".pdf?" in url_l
    is_xml = ("xml" in ctype) or kind.endswith("xml") or ("httpaccept=text/xml" in url_l)
    supp_reason = candidate_supplementary_reason(candidate)
    if supp_reason:
        score -= 1000

    if preferred_kind == "pdf":
        score += 80 if is_pdf else -40
    else:
        if is_pdf:
            score += 30
        if is_xml:
            score += 25

    if source == "elsevier":
        score += 30
        if kind == "publisher-xml":
            score += 40
        if kind == "publisher-pdf":
            score += 45
        if "main.pdf" in url_l:
            score += 120
        if "/main/application/pdf/" in url_l:
            score += 90
        if "api.elsevier.com/content/article/" in url_l and is_pdf:
            score += 100
        if "content/object/eid/" in url_l:
            score -= 90
        if url_l.endswith("-am.pdf") or "-am.pdf?" in url_l or "/am.pdf" in url_l:
            score -= 30
        if "mmc" in url_l or "supp" in url_l or "supplement" in url_l:
            score -= 80

    if source == "crossref":
        score += 20
        if is_pdf:
            score += 35
        if "springer.com/content/pdf/" in url_l:
            score += 60
        if candidate.get("content_version") == "vor":
            score += 10

    if source == "unpaywall":
        score += 10
        if host_type == "publisher":
            score += 10
        elif host_type == "repository":
            score -= 5
        if candidate.get("is_best"):
            score += 8

    if is_pdf and host_type == "publisher":
        score += 8
    if candidate.get("is_best"):
        score += 4

    return score


def sort_download_candidates(candidates: list[dict[str, Any]], preferred_kind: str = "pdf") -> list[dict[str, Any]]:
    return sorted(list(candidates or []), key=lambda c: _candidate_score(c, preferred_kind=preferred_kind), reverse=True)


def choose_downloadable_candidate(candidates: list[dict[str, Any]], preferred_kind: str = "pdf") -> dict[str, Any] | None:
    ordered = sort_download_candidates(candidates, preferred_kind=preferred_kind)
    if not ordered:
        return None
    if preferred_kind == "pdf":
        for cand in ordered:
            if candidate_supplementary_reason(cand):
                continue
            url_l = str(cand.get("url") or "").lower()
            ctype = str(cand.get("content_type") or "").lower()
            kind = str(cand.get("kind") or "").lower()
            if ("pdf" in ctype) or kind.endswith("pdf") or url_l.endswith(".pdf") or ".pdf?" in url_l:
                return cand
        return None
    return ordered[0]


def resolve_fulltext(doi: str, *, title: str = "", publisher_hint: str = "", config: ResolverConfig | None = None) -> dict[str, Any]:
    cfg = config or ResolverConfig.from_env()
    doi_n = normalize_doi(doi)
    if not doi_n:
        raise ValueError("DOI is required for full-text resolution.")

    local_item = None
    local_match_error = ""
    try:
        local_item = find_item_by_doi(doi_n)
    except Exception as exc:
        # Zotero Local API is an optional first-hop cache for the resolver.
        # If Zotero is closed, DOI resolution should still continue through
        # Crossref, Unpaywall, publisher APIs, and browser fallback.
        local_match_error = str(exc)
    local_match = None
    if local_item:
        meta = local_item.get("metadata") or {}
        local_match = {
            "zotero_key": meta.get("zotero_key"),
            "title": meta.get("title"),
            "attachments": local_item.get("attachments") or [],
        }

    landing_url = _landing_url_from_doi(doi_n, cfg)
    publisher = guess_publisher(doi_n, publisher_hint, landing_url=landing_url)
    crossref_msg = _crossref_metadata(doi_n, cfg)
    crossref_links = _normalize_crossref_links(crossref_msg)
    upw = _unpaywall(doi_n, cfg)
    oa = _oa_candidates(upw if isinstance(upw, dict) else {})

    elsevier_candidates: list[dict[str, Any]] = []
    elsevier_payload: dict[str, Any] | None = None
    if publisher == "elsevier":
        elsevier_candidates, elsevier_payload = _elsevier_candidates(doi_n)

    candidates: list[dict[str, Any]] = []
    if publisher == "elsevier":
        # For ScienceDirect / Elsevier, honor the project policy: try the
        # publisher MCP/API/direct candidate before generic OA/Crossref/browser
        # routes. Browser is only a fallback after API/direct failure.
        candidates.extend(elsevier_candidates)
        candidates.extend(oa)
        candidates.extend(crossref_links)
    else:
        candidates.extend(oa)
        candidates.extend(crossref_links)
        candidates.extend(elsevier_candidates)

    browser_seed_urls = [
        str(c.get("url") or "")
        for c in sort_download_candidates(candidates, preferred_kind="pdf")
        if c.get("url")
    ]
    browser_route = build_publisher_route(
        doi_n,
        publisher_hint=publisher_hint or publisher,
        landing_url=landing_url,
        candidate_urls=browser_seed_urls,
    )

    chosen = choose_downloadable_candidate(candidates)
    if local_match and any(att.get("has_local_path") for att in local_match.get("attachments") or []):
        recommended = "zotero_existing_attachment"
    elif chosen and chosen.get("source") == "unpaywall":
        recommended = "oa_direct"
    elif chosen and chosen.get("source") == "crossref":
        recommended = "crossref_fulltext_link"
    elif chosen and chosen.get("source") == "elsevier":
        recommended = "sciencedirect_api"
    elif publisher in {"springer", "wiley", "acs", "rsc", "aaas_science", "nature"}:
        recommended = "institutional_browser"
    else:
        recommended = "landing_page_browser"

    return {
        "doi": doi_n,
        "title": title or (crossref_msg.get("title") or [""])[0],
        "publisher": publisher,
        "landing_url": landing_url,
        "browser_route_available": bool(browser_route.landing_url),
        "browser_landing_url": browser_route.landing_url,
        "publisher_route": browser_route.publisher,
        "browser_candidate_urls": browser_route.candidate_urls,
        "browser_selectors": browser_route.selectors,
        "recommended_route": recommended,
        "local_match": local_match,
        "local_match_error": local_match_error,
        "crossref": {
            "publisher": crossref_msg.get("publisher") or "",
            "type": crossref_msg.get("type") or "",
            "URL": crossref_msg.get("URL") or "",
            "link_count": len(crossref_links),
            "license_count": len(crossref_msg.get("license") or []),
            "links": crossref_links,
        },
        "unpaywall": upw,
        "candidates": candidates,
        "chosen_candidate": chosen,
        "elsevier_payload_available": bool(elsevier_payload),
    }


def _sanitize_filename_component(value: str) -> str:
    v = re.sub(r"[^A-Za-z0-9._-]+", "_", value.strip())
    v = re.sub(r"_+", "_", v)
    return v.strip("_") or "document"


def _pdf_signature_ok(path: Path) -> bool:
    try:
        head = path.read_bytes()[:16]
    except Exception:
        return False
    return head.startswith(b"%PDF-")


def _content_preview(path: Path, limit: int = 120) -> str:
    try:
        raw = path.read_bytes()[:limit]
    except Exception:
        return ""
    try:
        return raw.decode("utf-8", errors="replace")
    except Exception:
        return repr(raw)


def _download_binary(url: str, out_path: Path, cfg: ResolverConfig, *, accept: str | None = None) -> tuple[Path, str]:
    s = _requests_session(cfg)
    headers = {}
    if accept:
        headers["Accept"] = accept
    host = urlparse(url).netloc.lower()
    if "api.elsevier.com" in host:
        try:
            client = ElsevierClient()
            headers.update(client.headers(accept=accept or headers.get("Accept") or "*/*"))
        except ElsevierConfigError:
            pass
    with s.get(url, stream=True, allow_redirects=True, timeout=cfg.timeout, headers=headers or None) as resp:
        resp.raise_for_status()
        final_ctype = resp.headers.get("Content-Type", "")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("wb") as f:
            for chunk in resp.iter_content(chunk_size=1024 * 128):
                if chunk:
                    f.write(chunk)
    return out_path, final_ctype


def download_candidate(candidate: dict[str, Any], out_dir: str | Path, *, doi: str, title: str = "", config: ResolverConfig | None = None) -> dict[str, Any]:
    cfg = config or ResolverConfig.from_env()
    url = candidate.get("url") or ""
    if not url:
        raise ValueError("Download candidate has no URL.")
    out_root = Path(out_dir).expanduser().resolve()
    stem = _sanitize_filename_component(normalize_doi(doi).replace("/", "_"))
    if title:
        stem = f"{stem}__{_sanitize_filename_component(title)[:60]}"
    url_l = str(url).lower()
    expected_pdf = ("pdf" in str(candidate.get("content_type", "")).lower()) or url_l.endswith(".pdf") or ".pdf?" in url_l or str(candidate.get("kind", "")).lower().endswith("pdf")
    expected_xml = ("xml" in str(candidate.get("content_type", "")).lower()) or str(candidate.get("kind", "")).lower().endswith("xml") or ("httpaccept=text/xml" in url_l)
    ext = ".pdf" if expected_pdf else ".xml" if expected_xml else ".bin"
    target = out_root / f"{stem}{ext}"
    accept = None
    if expected_pdf:
        accept = "application/pdf,application/octet-stream;q=0.9,*/*;q=0.1"
    elif expected_xml:
        accept = "text/xml,application/xml;q=0.9,text/plain;q=0.5,*/*;q=0.1"
    path, final_ctype = _download_binary(url, target, cfg, accept=accept)
    if expected_pdf and not _pdf_signature_ok(path):
        preview = _content_preview(path)
        try:
            path.unlink(missing_ok=True)
        except Exception:
            pass
        raise ValueError(f"downloaded_payload_not_pdf: {preview[:80]}")
    return {
        "path": str(path),
        "filename": path.name,
        "url": url,
        "source": candidate.get("source"),
        "kind": candidate.get("kind"),
        "content_type": final_ctype or candidate.get("content_type") or "",
    }
