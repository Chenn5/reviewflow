from __future__ import annotations

import hashlib
import base64
import html as html_lib
import os
import re
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urljoin, urlparse
from urllib.request import urlopen

from reviewflow.connectors.zotero_fulltext import extract_pdf_text
from reviewflow.fulltext.pdf_semantics import pdf_supplementary_reasons, supplementary_url_reason
from reviewflow.fulltext.publisher_routes import build_publisher_route, normalize_doi


DEFAULT_BROWSER_CDP_PORT = 9224
DEFAULT_LOGIN_PUBLISHERS = ["wiley", "acs", "rsc", "aaas_science", "springer", "nature"]


LOGIN_PATTERNS = [
    re.compile(r"\bsign\s*in\b", re.I),
    re.compile(r"\blog\s*in\b", re.I),
    re.compile(r"institutional\s+login", re.I),
    re.compile(r"shibboleth", re.I),
    re.compile(r"openathens", re.I),
    re.compile(r"\bcarsi\b", re.I),
    re.compile(r"access\s+through\s+your\s+institution", re.I),
    re.compile(r"find\s+your\s+institution", re.I),
    re.compile(r"中国教育和科研计算机网"),
    re.compile(r"统一身份认证"),
]
MANUAL_VERIFICATION_PATTERNS = [
    re.compile(r"cloudflare", re.I),
    re.compile(r"verify\s+you\s+are\s+human", re.I),
    re.compile(r"checking\s+if\s+the\s+site\s+connection\s+is\s+secure", re.I),
    re.compile(r"cf-turnstile", re.I),
    re.compile(r"正在进行安全验证"),
    re.compile(r"请验证您是真人"),
    re.compile(r"验证您不是自动程序"),
]
ACCESS_DENIED_PATTERNS = [
    re.compile(r"access\s+denied", re.I),
    re.compile(r"subscription\s+required", re.I),
    re.compile(r"purchase\s+access", re.I),
    re.compile(r"rent\s+or\s+buy", re.I),
    re.compile(r"no\s+access", re.I),
    re.compile(r"not\s+entitled", re.I),
]


@dataclass(frozen=True)
class PdfValidationResult:
    ok: bool
    path: str
    file_header: str
    file_size: int
    sha256: str | None
    error: str
    warnings: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class BrowserDownloadResult:
    ok: bool
    doi: str
    publisher: str | None
    landing_url: str | None
    final_url: str | None
    downloaded_file: str | None
    text_excerpt_file: str | None
    content_type: str | None
    file_size: int | None
    sha256: str | None
    route: str
    attempted_candidates: list[dict[str, Any]]
    needs_login: bool
    login_prompted: bool
    error: str | None
    warnings: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _header_text(raw: bytes, limit: int = 16) -> str:
    return raw[:limit].decode("utf-8", errors="replace")


def validate_pdf_file(
    path: str | Path,
    *,
    min_size: int = 1024,
    source_url: str = "",
    attachment_title: str = "",
) -> PdfValidationResult:
    p = Path(path).expanduser().resolve()
    warnings: list[str] = []
    try:
        data = p.read_bytes()
    except Exception as exc:
        return PdfValidationResult(False, str(p), "", 0, None, f"read_failed:{exc}", warnings)
    file_size = len(data)
    head = data[:16]
    file_header = _header_text(head, limit=5)
    sha = hashlib.sha256(data).hexdigest() if data else None
    if not head.startswith(b"%PDF-"):
        stripped = data[:64].lstrip().lower()
        kind = "html" if stripped.startswith(b"<html") or b"<html" in stripped[:32] else "xml" if stripped.startswith(b"<?xml") else "attachment" if stripped.startswith(b"<attachment") else "unknown"
        return PdfValidationResult(False, str(p), file_header, file_size, sha, f"not_pdf:{kind}", warnings)
    if file_size < max(1, min_size):
        warnings.append(f"small_pdf_file:{file_size}<min_size:{min_size}")
    supplementary_reasons, supplementary_warnings = pdf_supplementary_reasons(
        p,
        source_url=source_url,
        attachment_title=attachment_title,
        raw_bytes=data,
    )
    warnings.extend(supplementary_warnings)
    if supplementary_reasons:
        return PdfValidationResult(False, str(p), "%PDF-", file_size, sha, f"supplementary_pdf:{';'.join(supplementary_reasons[:4])}", warnings)
    return PdfValidationResult(True, str(p), "%PDF-", file_size, sha, "", warnings)


def _sanitize_filename_component(value: str) -> str:
    v = re.sub(r"[^A-Za-z0-9._-]+", "_", (value or "").strip())
    v = re.sub(r"_+", "_", v)
    return v.strip("_") or "document"


def _decode_body_for_detection(body: bytes, limit: int = 8000) -> str:
    return body[:limit].decode("utf-8", errors="replace")


def _contains_any(patterns: list[re.Pattern[str]], text: str) -> bool:
    return any(p.search(text or "") for p in patterns)


def _page_visible_text(page: Any) -> str:
    if not (getattr(page, "url", "") or "").strip():
        return ""
    try:
        return page.locator("body").inner_text(timeout=3000)
    except Exception:
        try:
            return page.content()
        except Exception:
            return ""


def _safe_filename_from_url(url: str) -> str:
    path = unquote(urlparse(url or "").path)
    name = Path(path).name
    if name and "." in name and len(name) <= 180:
        return _sanitize_filename_component(name)
    return ""


def _unescape_urlish(value: str) -> str:
    v = html_lib.unescape(value or "")
    for src, dst in {
        r"\u003d": "=",
        r"\u0026": "&",
        r"\u002F": "/",
        r"\/": "/",
        "&amp;": "&",
    }.items():
        v = v.replace(src, dst)
    return v


def _extract_pdf_urls_from_html(text: str, base_url: str) -> list[str]:
    out: list[str] = []
    if not text:
        return out
    text = _unescape_urlish(text)
    patterns = [
        r"https?://[^\"'<>\\\s]+",
        r"/(?:doi|content|action)/[^\"'<>\\\s]+",
    ]
    for pattern in patterns:
        for match in re.finditer(pattern, text, flags=re.I):
            raw = _unescape_urlish(match.group(0))
            low = raw.lower()
            if not (
                ".pdf" in low
                or "/doi/pdf/" in low
                or "/doi/epdf/" in low
                or "/doi/pdfdirect/" in low
                or "/content/pdf/" in low
                or "/content/articlepdf/" in low
            ):
                continue
            url = urljoin(base_url, raw)
            if supplementary_url_reason(url):
                continue
            if url not in out:
                out.append(url)
    return out


def _url_mentions_doi(url: str, doi: str) -> bool:
    doi_n = normalize_doi(doi).lower()
    if not doi_n:
        return True
    url_l = unquote(url or "").lower()
    suffix = doi_n.split("/", 1)[1] if "/" in doi_n else doi_n
    compact_suffix = re.sub(r"[^a-z0-9]+", "", suffix)
    compact_url = re.sub(r"[^a-z0-9]+", "", url_l)
    return doi_n in url_l or suffix in url_l or (compact_suffix and compact_suffix in compact_url)


def _filter_pdf_urls_for_doi(urls: list[str], doi: str) -> list[str]:
    return [url for url in urls if _url_mentions_doi(url, doi)]


def _publisher_login_url(publisher: str) -> str:
    p = (publisher or "").strip().lower()
    return {
        "springer": "https://link.springer.com/login",
        "nature": "https://www.nature.com/my-account/login",
        "wiley": "https://onlinelibrary.wiley.com/action/showLogin",
        "acs": "https://pubs.acs.org/action/showLogin",
        "rsc": "https://pubs.rsc.org/en/account/login",
        "aaas_science": "https://www.science.org/action/showLogin",
    }.get(p, "https://doi.org/")


def _debug_browser_app_name(browser_channel: str | None) -> str:
    channel = (browser_channel or os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or "chrome").strip().lower()
    return {
        "chrome": "Google Chrome",
        "chrome-beta": "Google Chrome Beta",
        "chrome-dev": "Google Chrome Dev",
        "chrome-canary": "Google Chrome Canary",
        "msedge": "Microsoft Edge",
        "chromium": "Chromium",
    }.get(channel, "Google Chrome")


def _debug_browser_executable(browser_channel: str | None) -> str | None:
    channel = (browser_channel or os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or "chrome").strip().lower()
    names = {
        "chrome": ["google-chrome", "google-chrome-stable", "chrome"],
        "msedge": ["microsoft-edge", "microsoft-edge-stable"],
        "chromium": ["chromium", "chromium-browser"],
    }.get(channel, ["google-chrome", "chromium", "chromium-browser"])
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    return None


def _truthy_env(value: str | None) -> bool:
    return (value or "").strip().lower() in {"1", "true", "yes", "on"}


def browser_session_enabled() -> bool:
    return _truthy_env(os.environ.get("REVIEWFLOW_BROWSER_SESSION_ENABLED"))


def default_browser_cdp_port() -> int:
    try:
        return int(os.environ.get("REVIEWFLOW_BROWSER_CDP_PORT", str(DEFAULT_BROWSER_CDP_PORT)))
    except ValueError:
        return DEFAULT_BROWSER_CDP_PORT


def default_browser_cdp_url() -> str:
    return (os.environ.get("REVIEWFLOW_BROWSER_CDP_URL") or f"http://127.0.0.1:{default_browser_cdp_port()}").rstrip("/")


def browser_session_config(
    *,
    profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    cdp_port: int | None = None,
    cdp_url: str | None = None,
) -> dict[str, Any]:
    profile = Path(profile_dir or os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or (Path.home() / ".reviewflow/.reviewflow-playwright")).expanduser().resolve()
    port = int(cdp_port if cdp_port is not None else default_browser_cdp_port())
    url = (cdp_url or os.environ.get("REVIEWFLOW_BROWSER_CDP_URL") or f"http://127.0.0.1:{port}").rstrip("/")
    return {
        "enabled": browser_session_enabled(),
        "profile_dir": str(profile),
        "browser_channel": browser_channel if browser_channel is not None else os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or "chrome",
        "cdp_port": port,
        "cdp_url": url,
        "cookie_values_exposed": False,
    }


def browser_cdp_status(cdp_url: str | None = None, *, timeout_seconds: float = 2.0) -> dict[str, Any]:
    url = (cdp_url or default_browser_cdp_url()).rstrip("/")
    try:
        with urlopen(f"{url}/json/version", timeout=timeout_seconds) as resp:
            body = resp.read(5120).decode("utf-8", errors="replace")
        return {"ok": True, "cdp_url": url, "version": body}
    except Exception as exc:
        return {"ok": False, "cdp_url": url, "error": str(exc)}


def _browser_cdp_pages(cdp_url: str, *, timeout_seconds: float = 2.0) -> list[dict[str, str]]:
    try:
        import json

        with urlopen(f"{cdp_url.rstrip('/')}/json/list", timeout=timeout_seconds) as resp:
            raw = json.loads(resp.read().decode("utf-8", errors="replace"))
    except Exception:
        return []
    pages: list[dict[str, str]] = []
    for row in raw or []:
        if not isinstance(row, dict):
            continue
        if row.get("type") != "page":
            continue
        pages.append({
            "title": str(row.get("title") or ""),
            "url": str(row.get("url") or ""),
        })
    return pages


def browser_session_status(
    cdp_url: str | None = None,
    *,
    profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    timeout_seconds: float = 2.0,
) -> dict[str, Any]:
    cfg = browser_session_config(profile_dir=profile_dir, browser_channel=browser_channel, cdp_url=cdp_url)
    status = browser_cdp_status(cfg["cdp_url"], timeout_seconds=timeout_seconds)
    payload = {**cfg, "ok": bool(status.get("ok")), "status": status}
    if status.get("ok"):
        payload["pages"] = _browser_cdp_pages(cfg["cdp_url"], timeout_seconds=timeout_seconds)
    else:
        payload["pages"] = []
    return payload


class BrowserFulltextDownloader:
    def __init__(
        self,
        profile_dir: str,
        downloads_dir: str,
        browser_channel: str | None = None,
        headless: bool = False,
        timeout_ms: int = 120000,
    ) -> None:
        self.profile_dir = str(Path(profile_dir or os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or (Path.home() / ".reviewflow/.reviewflow-playwright")).expanduser().resolve())
        self.downloads_dir = str(Path(downloads_dir).expanduser().resolve())
        self.browser_channel = browser_channel if browser_channel is not None else os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or None
        self.headless = bool(headless)
        self.timeout_ms = int(timeout_ms or int(os.environ.get("REVIEWFLOW_BROWSER_DOWNLOAD_TIMEOUT_MS", "120000")))
        Path(self.profile_dir).mkdir(parents=True, exist_ok=True)
        Path(self.downloads_dir).mkdir(parents=True, exist_ok=True)

    def download_by_doi(
        self,
        doi: str,
        title: str | None = None,
        publisher_hint: str | None = None,
        landing_url: str | None = None,
        candidate_urls: list[str] | None = None,
        require_pdf: bool = True,
        interactive_login: bool = True,
    ) -> BrowserDownloadResult:
        doi_n = normalize_doi(doi)
        route = build_publisher_route(
            doi_n,
            publisher_hint=publisher_hint or "",
            landing_url=landing_url,
            candidate_urls=candidate_urls or [],
        )
        attempted: list[dict[str, Any]] = []
        candidates = self._dedupe(list(candidate_urls or []) + route.candidate_urls)
        landing = landing_url or route.landing_url

        try:
            from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
            from playwright.sync_api import sync_playwright
        except Exception as exc:  # pragma: no cover
            return self._result(
                ok=False,
                doi=doi_n,
                publisher=route.publisher,
                landing_url=landing,
                final_url=landing,
                route=f"browser:{route.publisher}",
                attempted_candidates=attempted,
                error=f"playwright_unavailable:{exc}",
            )

        login_seen: BrowserDownloadResult | None = None
        with sync_playwright() as p:
            launch_kwargs: dict[str, Any] = {
                "user_data_dir": self.profile_dir,
                "headless": self.headless,
                "accept_downloads": True,
                "downloads_path": self.downloads_dir,
            }
            if self.browser_channel:
                launch_kwargs["channel"] = self.browser_channel
            context = p.chromium.launch_persistent_context(**launch_kwargs)
            context.set_default_timeout(self.timeout_ms)
            page = context.new_page()
            try:
                for url in candidates:
                    result = self._try_candidate_request(context, doi_n, route.publisher, landing, url, attempted)
                    if result.ok:
                        return result
                    if result.needs_login:
                        login_seen = result

                if login_seen and interactive_login and self._prompt_for_login(page, login_seen.final_url or landing):
                    for url in candidates:
                        result = self._try_candidate_request(context, doi_n, route.publisher, landing, url, attempted)
                        if result.ok:
                            return result

                response = None
                try:
                    response = page.goto(landing, wait_until="domcontentloaded", timeout=self.timeout_ms)
                    try:
                        page.wait_for_load_state("networkidle", timeout=min(self.timeout_ms, 15000))
                    except PlaywrightTimeoutError:
                        pass
                except Exception as exc:
                    attempted.append({"url": landing, "source": "landing", "status": "navigation_error", "error": str(exc)})

                if response is not None:
                    try:
                        response_body = response.body()
                    except Exception as exc:
                        attempted.append({"url": landing, "source": "landing", "status": "response_body_unavailable", "error": str(exc)})
                        try:
                            response_body = page.content().encode("utf-8", errors="replace")
                        except Exception:
                            response_body = b""
                    payload_result = self._save_response_payload(
                        doi=doi_n,
                        publisher=route.publisher,
                        url=landing,
                        final_url=getattr(response, "url", None) or page.url,
                        body=response_body,
                        content_type=(response.headers or {}).get("content-type", ""),
                        status_code=getattr(response, "status", None),
                        attempted_candidates=attempted,
                        landing_url=landing,
                    )
                    if payload_result.ok:
                        return payload_result

                if self._page_needs_login(page):
                    if interactive_login and self._prompt_for_login(page, page.url):
                        for url in candidates:
                            result = self._try_candidate_request(context, doi_n, route.publisher, landing, url, attempted)
                            if result.ok:
                                return result
                    return self._result(
                        ok=False,
                        doi=doi_n,
                        publisher=route.publisher,
                        landing_url=landing,
                        final_url=page.url,
                        route=f"browser:{route.publisher}",
                        attempted_candidates=attempted,
                        needs_login=True,
                        login_prompted=interactive_login and sys.stdin.isatty(),
                        error="login_required",
                        content_type="text/html",
                    )

                discovered = self._discover_pdf_links(page)
                for url in self._dedupe(discovered):
                    result = self._try_candidate_request(context, doi_n, route.publisher, landing, url, attempted)
                    if result.ok:
                        return result

                for selector in route.selectors:
                    try:
                        locator = page.locator(selector).first
                        if locator.count() < 1:
                            continue
                        href = locator.get_attribute("href", timeout=2000) or ""
                        if href:
                            url = urljoin(page.url, href)
                            result = self._try_candidate_request(context, doi_n, route.publisher, landing, url, attempted)
                            if result.ok:
                                return result
                        result = self._click_for_download(page, locator, doi_n, route.publisher, landing, selector, attempted)
                        if result.ok or result.needs_login:
                            return result
                    except Exception as exc:
                        attempted.append({"url": page.url, "source": "selector", "selector": selector, "status": "error", "error": str(exc)})

                for label in route.text_labels:
                    try:
                        locator = page.get_by_text(label, exact=False).first
                        if locator.count() < 1:
                            continue
                        result = self._click_for_download(page, locator, doi_n, route.publisher, landing, f"text:{label}", attempted)
                        if result.ok or result.needs_login:
                            return result
                    except Exception as exc:
                        attempted.append({"url": page.url, "source": "text", "label": label, "status": "error", "error": str(exc)})

                return self._result(
                    ok=False,
                    doi=doi_n,
                    publisher=route.publisher,
                    landing_url=landing,
                    final_url=page.url,
                    route=f"browser:{route.publisher}",
                    attempted_candidates=attempted,
                    error=(login_seen.error if login_seen else "no_pdf_found"),
                    needs_login=bool(login_seen and login_seen.needs_login),
                    content_type=(login_seen.content_type if login_seen else "text/html"),
                )
            finally:
                context.close()

    def _dedupe(self, values: list[str]) -> list[str]:
        out: list[str] = []
        seen: set[str] = set()
        for value in values:
            v = (value or "").strip()
            if not v or v in seen:
                continue
            out.append(v)
            seen.add(v)
        return out

    def _try_candidate_request(self, context: Any, doi: str, publisher: str, landing_url: str, url: str, attempted: list[dict[str, Any]]) -> BrowserDownloadResult:
        row: dict[str, Any] = {"url": url, "source": "browser_context_request", "status": "started"}
        attempted.append(row)
        supp_reason = supplementary_url_reason(url)
        if supp_reason:
            row.update({"status": "skipped_supplementary_candidate", "error": supp_reason})
            return self._result(
                ok=False,
                doi=doi,
                publisher=publisher,
                landing_url=landing_url,
                final_url=url,
                route=f"browser:{publisher}",
                attempted_candidates=attempted,
                error=f"supplementary_candidate:{supp_reason}",
            )
        try:
            response = context.request.get(
                url,
                timeout=self.timeout_ms,
                headers={"Accept": "application/pdf,application/octet-stream;q=0.9,text/html;q=0.2,*/*;q=0.1"},
            )
            body = response.body()
            content_type = (response.headers or {}).get("content-type", "")
            row.update({"status_code": response.status, "content_type": content_type, "final_url": response.url})
            result = self._save_response_payload(
                doi=doi,
                publisher=publisher,
                url=url,
                final_url=response.url,
                body=body,
                content_type=content_type,
                status_code=response.status,
                attempted_candidates=attempted,
                landing_url=landing_url,
            )
            row["status"] = "downloaded" if result.ok else (result.error or "failed")
            return result
        except Exception as exc:
            row.update({"status": "error", "error": str(exc)})
            return self._result(
                ok=False,
                doi=doi,
                publisher=publisher,
                landing_url=landing_url,
                final_url=url,
                route=f"browser:{publisher}",
                attempted_candidates=attempted,
                error=str(exc),
            )

    def _save_response_payload(
        self,
        *,
        doi: str,
        publisher: str | None,
        url: str,
        final_url: str,
        body: bytes,
        content_type: str,
        status_code: int | None = None,
        attempted_candidates: list[dict[str, Any]],
        landing_url: str | None = None,
        route_override: str | None = None,
    ) -> BrowserDownloadResult:
        text = _decode_body_for_detection(body)
        route = route_override or f"browser:{publisher or 'generic'}"
        ctype = content_type or ""
        looks_pdf = body.startswith(b"%PDF-") or "pdf" in ctype.lower() or final_url.lower().endswith(".pdf") or ".pdf?" in final_url.lower()
        if not looks_pdf:
            if status_code == 401:
                return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="login_required", needs_login=True, content_type=ctype or "text/html")
            if status_code == 403:
                if _contains_any(MANUAL_VERIFICATION_PATTERNS, text):
                    return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="manual_verification_required", needs_login=True, content_type=ctype or "text/html")
                return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="access_denied", content_type=ctype or "text/html")
            if _contains_any(MANUAL_VERIFICATION_PATTERNS, text):
                return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="manual_verification_required", needs_login=True, content_type=ctype or "text/html")
            if _contains_any(LOGIN_PATTERNS, text) or re.search(r"/(?:login|signin|saml|shibboleth|openathens|carsi)(?:/|$|\?)", final_url, re.I):
                return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="login_required", needs_login=True, content_type=ctype or "text/html")
            if _contains_any(ACCESS_DENIED_PATTERNS, text):
                return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="subscription_required", content_type=ctype or "text/html")
            return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="no_pdf_found", content_type=ctype or "text/html")

        target = self._target_path(doi, final_url or url)
        target.write_bytes(body)
        validation = validate_pdf_file(target, source_url=final_url or url)
        if not validation.ok:
            try:
                target.unlink(missing_ok=True)
            except Exception:
                pass
            if _contains_any(LOGIN_PATTERNS, text):
                return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="login_required", needs_login=True, content_type=ctype, file_size=validation.file_size, warnings=validation.warnings)
            if _contains_any(ACCESS_DENIED_PATTERNS, text):
                return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error="subscription_required", content_type=ctype, file_size=validation.file_size, warnings=validation.warnings)
            return self._result(False, doi, publisher, landing_url or url, final_url, route, attempted_candidates, error=validation.error or "downloaded_payload_not_pdf", content_type=ctype, file_size=validation.file_size, warnings=validation.warnings)

        text_excerpt = self._write_text_excerpt(target)
        return self._result(
            True,
            doi,
            publisher,
            landing_url or url,
            final_url,
            route,
            attempted_candidates,
            downloaded_file=str(target),
            text_excerpt_file=str(text_excerpt) if text_excerpt else None,
            content_type=ctype or "application/pdf",
            file_size=validation.file_size,
            sha256=validation.sha256,
            warnings=validation.warnings,
        )

    def _target_path(self, doi: str, url: str) -> Path:
        name = _safe_filename_from_url(url)
        if not name or not name.lower().endswith(".pdf"):
            stem = _sanitize_filename_component(normalize_doi(doi).replace("/", "_"))
            name = f"{stem}.pdf"
        target = Path(self.downloads_dir) / name
        if not target.exists():
            return target
        stem = target.stem
        suffix = target.suffix or ".pdf"
        for i in range(2, 1000):
            candidate = target.with_name(f"{stem}_{i}{suffix}")
            if not candidate.exists():
                return candidate
        return target.with_name(f"{stem}_{os.getpid()}{suffix}")

    def _write_text_excerpt(self, pdf_path: Path) -> Path | None:
        try:
            txt = extract_pdf_text(pdf_path, max_chars=80000, max_pages=30)
        except Exception as exc:
            txt = f"[PDF text extraction failed]\n{exc}"
        text_path = pdf_path.with_suffix(".txt")
        text_path.write_text(txt, encoding="utf-8")
        return text_path

    def _discover_pdf_links(self, page: Any) -> list[str]:
        try:
            rows = page.locator("a").evaluate_all(
                """els => els.map(a => ({ href: a.href || '', text: (a.innerText || a.getAttribute('aria-label') || a.title || '').trim() }))"""
            )
        except Exception:
            return []
        out: list[str] = []
        for row in rows or []:
            href = str((row or {}).get("href") or "")
            text = str((row or {}).get("text") or "")
            hay = f"{href} {text}".lower()
            if ".pdf" in hay or "/pdf" in hay or "/epdf" in hay or "/pdfdirect" in hay or text.strip().lower() == "pdf" or "download pdf" in hay or "view pdf" in hay or "/content/articlepdf/" in hay:
                if supplementary_url_reason(f"{href} {text}"):
                    continue
                out.append(urljoin(page.url, href))
        return out

    def _click_for_download(self, page: Any, locator: Any, doi: str, publisher: str, landing_url: str, via: str, attempted: list[dict[str, Any]]) -> BrowserDownloadResult:
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

        row: dict[str, Any] = {"url": page.url, "source": "browser_click", "via": via, "status": "started"}
        attempted.append(row)
        try:
            with page.expect_download(timeout=min(self.timeout_ms, 20000)) as dl_info:
                locator.click(timeout=min(self.timeout_ms, 10000))
            download = dl_info.value
            suggested = _sanitize_filename_component(download.suggested_filename or "")
            target = Path(self.downloads_dir) / (suggested if suggested.lower().endswith(".pdf") else f"{_sanitize_filename_component(normalize_doi(doi).replace('/', '_'))}.pdf")
            target = self._unique_path(target)
            download.save_as(str(target))
            validation = validate_pdf_file(target, source_url=page.url, attachment_title=suggested)
            row.update({"status": "downloaded" if validation.ok else validation.error, "path": str(target), "file_size": validation.file_size, "sha256": validation.sha256})
            if not validation.ok:
                try:
                    target.unlink(missing_ok=True)
                except Exception:
                    pass
                return self._result(False, doi, publisher, landing_url, page.url, f"browser:{publisher}", attempted, error=validation.error, content_type="application/pdf", file_size=validation.file_size, warnings=validation.warnings)
            text_excerpt = self._write_text_excerpt(target)
            return self._result(True, doi, publisher, landing_url, page.url, f"browser:{publisher}", attempted, downloaded_file=str(target), text_excerpt_file=str(text_excerpt) if text_excerpt else None, content_type="application/pdf", file_size=validation.file_size, sha256=validation.sha256, warnings=validation.warnings)
        except PlaywrightTimeoutError:
            row["status"] = "no_download_event"
            if self._page_needs_login(page):
                return self._result(False, doi, publisher, landing_url, page.url, f"browser:{publisher}", attempted, error="login_required", needs_login=True, content_type="text/html")
            return self._result(False, doi, publisher, landing_url, page.url, f"browser:{publisher}", attempted, error="no_pdf_found", content_type="text/html")
        except Exception as exc:
            row.update({"status": "error", "error": str(exc)})
            return self._result(False, doi, publisher, landing_url, page.url, f"browser:{publisher}", attempted, error=str(exc))

    def _unique_path(self, path: Path) -> Path:
        if not path.exists():
            return path
        for i in range(2, 1000):
            candidate = path.with_name(f"{path.stem}_{i}{path.suffix}")
            if not candidate.exists():
                return candidate
        return path.with_name(f"{path.stem}_{os.getpid()}{path.suffix}")

    def _page_needs_login(self, page: Any) -> bool:
        text = _page_visible_text(page)
        url = getattr(page, "url", "") or ""
        return _contains_any(LOGIN_PATTERNS, text) or _contains_any(MANUAL_VERIFICATION_PATTERNS, text) or re.search(r"/(?:login|signin|saml|shibboleth|openathens|carsi)(?:/|$|\?)", url, re.I) is not None

    def _prompt_for_login(self, page: Any, url: str) -> bool:
        try:
            if url:
                page.goto(url, wait_until="domcontentloaded", timeout=self.timeout_ms)
            page.bring_to_front()
        except Exception:
            pass
        message = "请在浏览器中完成机构登录/CARSI 登录，登录成功后回到终端按 Enter，或在 GUI 中点击继续。"
        print(message, file=sys.stderr, flush=True)
        if not sys.stdin or not sys.stdin.isatty():
            return False
        try:
            input()
            return True
        except EOFError:
            return False

    def _result(
        self,
        ok: bool,
        doi: str,
        publisher: str | None,
        landing_url: str | None,
        final_url: str | None,
        route: str,
        attempted_candidates: list[dict[str, Any]],
        *,
        downloaded_file: str | None = None,
        text_excerpt_file: str | None = None,
        content_type: str | None = None,
        file_size: int | None = None,
        sha256: str | None = None,
        needs_login: bool = False,
        login_prompted: bool = False,
        error: str | None = None,
        warnings: list[str] | None = None,
    ) -> BrowserDownloadResult:
        return BrowserDownloadResult(
            ok=ok,
            doi=doi,
            publisher=publisher,
            landing_url=landing_url,
            final_url=final_url,
            downloaded_file=downloaded_file,
            text_excerpt_file=text_excerpt_file,
            content_type=content_type,
            file_size=file_size,
            sha256=sha256,
            route=route,
            attempted_candidates=list(attempted_candidates or []),
            needs_login=needs_login,
            login_prompted=login_prompted,
            error=error,
            warnings=list(warnings or []),
        )


def open_publisher_login(
    publisher: str,
    *,
    profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    headless: bool = False,
    timeout_ms: int = 120000,
    hold_ms: int = 0,
) -> dict[str, Any]:
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:  # pragma: no cover
        return {"ok": False, "error": f"playwright_unavailable:{exc}"}

    profile = Path(profile_dir or os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or (Path.home() / ".reviewflow/.reviewflow-playwright")).expanduser().resolve()
    profile.mkdir(parents=True, exist_ok=True)
    channel = browser_channel if browser_channel is not None else os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or None
    url = _publisher_login_url(publisher)
    with sync_playwright() as p:
        kwargs: dict[str, Any] = {"user_data_dir": str(profile), "headless": headless, "accept_downloads": True}
        if channel:
            kwargs["channel"] = channel
        context = p.chromium.launch_persistent_context(**kwargs)
        context.set_default_timeout(timeout_ms)
        page = context.new_page()
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            try:
                page.bring_to_front()
            except Exception:
                pass
            print("请在浏览器中完成机构登录/CARSI 登录，登录完成后回到终端按 Enter。", file=sys.stderr, flush=True)
            if sys.stdin and sys.stdin.isatty():
                try:
                    input()
                except EOFError:
                    pass
            elif hold_ms > 0:
                page.wait_for_timeout(hold_ms)
            return {"ok": True, "publisher": publisher, "url": page.url, "profile_dir": str(profile)}
        finally:
            context.close()


def open_debug_browser(
    *,
    publisher: str | None = None,
    doi: str | None = None,
    url: str | None = None,
    profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    cdp_port: int | None = None,
    wait_seconds: float = 5.0,
) -> dict[str, Any]:
    """Open a local Chrome/Edge window that ReviewFlow can attach to later.

    This is the user-driven path for manual institution login and human
    verification. It starts a normal visible browser with a localhost CDP port;
    later commands connect to that browser without reading or logging cookies.
    """
    profile = Path(profile_dir or os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or (Path.home() / ".reviewflow/.reviewflow-playwright")).expanduser().resolve()
    profile.mkdir(parents=True, exist_ok=True)
    port = int(cdp_port if cdp_port is not None else default_browser_cdp_port())
    cdp_url = f"http://127.0.0.1:{port}"

    target_url = (url or "").strip()
    if not target_url and doi:
        route = build_publisher_route(
            normalize_doi(doi),
            publisher_hint=publisher or "",
            landing_url=None,
            candidate_urls=[],
        )
        target_url = route.landing_url
    if not target_url and publisher:
        target_url = _publisher_login_url(publisher)

    args = [
        f"--remote-debugging-port={port}",
        f"--user-data-dir={str(profile)}",
        "--no-first-run",
        "--no-default-browser-check",
    ]
    if target_url:
        args.append(target_url)

    if sys.platform == "darwin":
        app_name = _debug_browser_app_name(browser_channel)
        cmd = ["/usr/bin/open", "-na", app_name, "--args", *args]
        launch = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if launch.returncode != 0:
            return {
                "ok": False,
                "error": "browser_launch_failed",
                "stderr": launch.stderr.strip(),
                "stdout": launch.stdout.strip(),
                "command": cmd,
                "profile_dir": str(profile),
                "cdp_url": cdp_url,
            }
    else:
        executable = _debug_browser_executable(browser_channel)
        if not executable:
            return {
                "ok": False,
                "error": "browser_executable_not_found",
                "profile_dir": str(profile),
                "cdp_url": cdp_url,
            }
        subprocess.Popen([executable, *args], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    deadline = time.monotonic() + max(0.0, float(wait_seconds))
    status = browser_cdp_status(cdp_url, timeout_seconds=0.5)
    while not status.get("ok") and time.monotonic() < deadline:
        time.sleep(0.25)
        status = browser_cdp_status(cdp_url, timeout_seconds=0.5)
    return {
        "ok": bool(status.get("ok")),
        "publisher": publisher,
        "doi": normalize_doi(doi or "") if doi else "",
        "url": target_url,
        "profile_dir": str(profile),
        "cdp_url": cdp_url,
        "status": status,
        "next_step": "在这个浏览器中完成机构登录/人机验证后，运行 browser-attach-download。",
    }


def browser_session_open_tabs(
    urls: list[str],
    *,
    cdp_url: str | None = None,
    timeout_ms: int = 120000,
) -> dict[str, Any]:
    target = (cdp_url or default_browser_cdp_url()).rstrip("/")
    opened: list[dict[str, str]] = []
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:  # pragma: no cover
        return {"ok": False, "cdp_url": target, "error": f"playwright_unavailable:{exc}", "opened": opened}
    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp(target, timeout=timeout_ms)
        except Exception as exc:
            return {"ok": False, "cdp_url": target, "error": f"cdp_connect_failed:{exc}", "opened": opened}
        try:
            context = browser.contexts[0] if browser.contexts else browser.new_context()
            context.set_default_timeout(timeout_ms)
            for url in urls:
                u = (url or "").strip()
                if not u:
                    continue
                page = context.new_page()
                try:
                    page.goto(u, wait_until="domcontentloaded", timeout=timeout_ms)
                except Exception:
                    pass
                try:
                    page.bring_to_front()
                except Exception:
                    pass
                opened.append({"url": getattr(page, "url", "") or u, "title": ""})
            return {"ok": True, "cdp_url": target, "opened": opened, "cookie_values_exposed": False}
        finally:
            pass


def browser_session_open_logins(
    publishers: list[str] | None = None,
    *,
    cdp_url: str | None = None,
    timeout_ms: int = 120000,
) -> dict[str, Any]:
    pubs = [p.strip() for p in (publishers or DEFAULT_LOGIN_PUBLISHERS) if p and p.strip()]
    urls = [_publisher_login_url(p) for p in pubs]
    payload = browser_session_open_tabs(urls, cdp_url=cdp_url, timeout_ms=timeout_ms)
    payload["publishers"] = pubs
    return payload


def browser_session_open_doi(
    doi: str,
    *,
    publisher_hint: str | None = None,
    landing_url: str | None = None,
    cdp_url: str | None = None,
    timeout_ms: int = 120000,
) -> dict[str, Any]:
    route = build_publisher_route(normalize_doi(doi), publisher_hint=publisher_hint or "", landing_url=landing_url)
    payload = browser_session_open_tabs([landing_url or route.landing_url], cdp_url=cdp_url, timeout_ms=timeout_ms)
    payload["doi"] = normalize_doi(doi)
    payload["publisher"] = route.publisher
    payload["landing_url"] = landing_url or route.landing_url
    return payload


def ensure_browser_session(
    *,
    profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    cdp_port: int | None = None,
    start_url: str | None = None,
    publisher: str | None = None,
    doi: str | None = None,
    open_login_publishers: list[str] | None = None,
    wait_seconds: float = 8.0,
    timeout_ms: int = 120000,
) -> dict[str, Any]:
    cfg = browser_session_config(profile_dir=profile_dir, browser_channel=browser_channel, cdp_port=cdp_port)
    status = browser_session_status(cfg["cdp_url"], profile_dir=cfg["profile_dir"], browser_channel=cfg["browser_channel"])
    launched = False
    launch_payload: dict[str, Any] | None = None
    if not status.get("ok"):
        launch_payload = open_debug_browser(
            publisher=publisher,
            doi=doi,
            url=start_url,
            profile_dir=cfg["profile_dir"],
            browser_channel=cfg["browser_channel"],
            cdp_port=cfg["cdp_port"],
            wait_seconds=wait_seconds,
        )
        launched = bool(launch_payload.get("ok"))
    elif start_url:
        browser_session_open_tabs([start_url], cdp_url=cfg["cdp_url"], timeout_ms=timeout_ms)
    elif doi:
        browser_session_open_doi(doi, publisher_hint=publisher or "", cdp_url=cfg["cdp_url"], timeout_ms=timeout_ms)

    login_payload = None
    if open_login_publishers:
        login_payload = browser_session_open_logins(open_login_publishers, cdp_url=cfg["cdp_url"], timeout_ms=timeout_ms)
    final_status = browser_session_status(cfg["cdp_url"], profile_dir=cfg["profile_dir"], browser_channel=cfg["browser_channel"])
    return {
        **cfg,
        "ok": bool(final_status.get("ok")),
        "launched": launched,
        "launch": launch_payload,
        "login_tabs": login_payload,
        "status": final_status,
        "next_step": "在这个 ReviewFlow 浏览器窗口中登录各出版社/机构账号；后续 execute --prefer-browser 会复用该 session。",
    }


def download_from_attached_browser(
    *,
    cdp_url: str,
    downloads_dir: str | Path,
    doi: str,
    title: str | None = None,
    publisher_hint: str | None = None,
    landing_url: str | None = None,
    candidate_urls: list[str] | None = None,
    timeout_ms: int = 120000,
) -> BrowserDownloadResult:
    """Download through an already-open Chrome launched with remote debugging.

    This path is for sites such as ACS that may require a human to solve
    Cloudflare or institutional-login challenges in a visible browser. It does
    not extract cookies. Instead it connects to the user's running Chrome via
    localhost CDP and runs fetch() in the logged-in page context.
    """
    try:
        from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
        from playwright.sync_api import sync_playwright
    except Exception as exc:  # pragma: no cover
        return BrowserDownloadResult(
            ok=False,
            doi=normalize_doi(doi),
            publisher=publisher_hint,
            landing_url=landing_url,
            final_url=None,
            downloaded_file=None,
            text_excerpt_file=None,
            content_type=None,
            file_size=None,
            sha256=None,
            route="browser-cdp",
            attempted_candidates=[],
            needs_login=False,
            login_prompted=False,
            error=f"playwright_unavailable:{exc}",
            warnings=[],
        )

    doi_n = normalize_doi(doi)
    route = build_publisher_route(
        doi_n,
        publisher_hint=publisher_hint or "",
        landing_url=landing_url,
        candidate_urls=candidate_urls or [],
    )
    saver = BrowserFulltextDownloader(
        profile_dir=str(Path.home() / ".reviewflow/cdp-placeholder"),
        downloads_dir=str(downloads_dir),
        browser_channel=None,
        headless=False,
        timeout_ms=timeout_ms,
    )
    attempted: list[dict[str, Any]] = []
    landing = landing_url or route.landing_url
    candidates = saver._dedupe(list(candidate_urls or []) + route.candidate_urls)

    with sync_playwright() as p:
        try:
            browser = p.chromium.connect_over_cdp(cdp_url, timeout=timeout_ms)
        except Exception as exc:
            return saver._result(False, doi_n, route.publisher, landing, None, "browser-cdp", attempted, error=f"cdp_connect_failed:{exc}")
        try:
            context = browser.contexts[0] if browser.contexts else browser.new_context()
            context.set_default_timeout(timeout_ms)
            pages = list(context.pages)
            page = _choose_attached_page(pages, doi_n, landing)
            if page is None:
                page = context.new_page()
                try:
                    page.goto(landing, wait_until="domcontentloaded", timeout=timeout_ms)
                    try:
                        page.wait_for_load_state("networkidle", timeout=min(timeout_ms, 15000))
                    except PlaywrightTimeoutError:
                        pass
                except Exception as exc:
                    attempted.append({"url": landing, "source": "cdp_landing", "status": "navigation_error", "error": str(exc)})
            else:
                try:
                    page.bring_to_front()
                except Exception:
                    pass

            page_text = _page_visible_text(page)
            if _contains_any(MANUAL_VERIFICATION_PATTERNS, page_text):
                return saver._result(False, doi_n, route.publisher, landing, getattr(page, "url", None), "browser-cdp", attempted, error="manual_verification_required", needs_login=True, content_type="text/html")
            if re.search(r"/(?:login|signin|saml|shibboleth|openathens|carsi)(?:/|$|\?)", getattr(page, "url", "") or "", re.I):
                return saver._result(False, doi_n, route.publisher, landing, getattr(page, "url", None), "browser-cdp", attempted, error="login_required", needs_login=True, content_type="text/html")

            page_candidates = _filter_pdf_urls_for_doi(_discover_pdf_links_on_attached_page(page), doi_n)
            all_candidates = saver._dedupe(candidates + page_candidates)
            queued_candidates = list(all_candidates)
            seen_candidates = set(queued_candidates)
            last_needs_login: BrowserDownloadResult | None = None
            index = 0
            while index < len(queued_candidates):
                url = queued_candidates[index]
                index += 1
                supp_reason = supplementary_url_reason(url)
                if supp_reason:
                    attempted.append({
                        "url": url,
                        "source": "cdp_candidate_filter",
                        "status": "skipped_supplementary_candidate",
                        "error": f"supplementary_candidate:{supp_reason}",
                    })
                    continue
                row: dict[str, Any] = {"url": url, "source": "cdp_context_request", "status": "started"}
                attempted.append(row)
                try:
                    response = context.request.get(
                        url,
                        timeout=timeout_ms,
                        headers={"Accept": "application/pdf,application/octet-stream;q=0.9,text/html;q=0.2,*/*;q=0.1"},
                    )
                    body = response.body()
                    row.update({
                        "status_code": response.status,
                        "content_type": (response.headers or {}).get("content-type", ""),
                        "final_url": response.url,
                    })
                    result = saver._save_response_payload(
                        doi=doi_n,
                        publisher=route.publisher,
                        url=url,
                        final_url=response.url,
                        body=body,
                        content_type=(response.headers or {}).get("content-type", ""),
                        status_code=response.status,
                        attempted_candidates=attempted,
                        landing_url=landing,
                        route_override=f"browser-cdp:{route.publisher}",
                    )
                    row["status"] = "downloaded" if result.ok else (result.error or "failed")
                    if result.ok:
                        return result
                    extra_urls = _filter_pdf_urls_for_doi(
                        _extract_pdf_urls_from_html(_decode_body_for_detection(body, limit=240000), response.url),
                        doi_n,
                    )
                    for extra_url in extra_urls:
                        if extra_url not in seen_candidates:
                            queued_candidates.append(extra_url)
                            seen_candidates.add(extra_url)
                    if result.needs_login:
                        last_needs_login = result
                except Exception as exc:
                    row.update({"status": "error", "error": str(exc)})

                row = {"url": url, "source": "cdp_page_fetch", "status": "started"}
                attempted.append(row)
                try:
                    fetched = _page_fetch_bytes(page, url, timeout_ms=timeout_ms)
                    body = base64.b64decode(fetched.get("body_base64") or b"")
                    row.update({
                        "status_code": fetched.get("status"),
                        "content_type": fetched.get("content_type") or "",
                        "final_url": fetched.get("url") or url,
                    })
                    result = saver._save_response_payload(
                        doi=doi_n,
                        publisher=route.publisher,
                        url=url,
                        final_url=fetched.get("url") or url,
                        body=body,
                        content_type=fetched.get("content_type") or "",
                        status_code=int(fetched.get("status") or 0) or None,
                        attempted_candidates=attempted,
                        landing_url=landing,
                        route_override=f"browser-cdp:{route.publisher}",
                    )
                    row["status"] = "downloaded" if result.ok else (result.error or "failed")
                    if result.ok:
                        return result
                    extra_urls = _filter_pdf_urls_for_doi(
                        _extract_pdf_urls_from_html(_decode_body_for_detection(body, limit=240000), fetched.get("url") or url),
                        doi_n,
                    )
                    for extra_url in extra_urls:
                        if extra_url not in seen_candidates:
                            queued_candidates.append(extra_url)
                            seen_candidates.add(extra_url)
                    if result.needs_login:
                        last_needs_login = result
                except Exception as exc:
                    row.update({"status": "error", "error": str(exc)})

            if not all_candidates:
                attempted.append({"url": getattr(page, "url", None), "source": "cdp_page", "status": "no_pdf_links"})
            if last_needs_login is not None:
                return last_needs_login
            return saver._result(False, doi_n, route.publisher, landing, getattr(page, "url", None), "browser-cdp", attempted, error="no_pdf_found")
        finally:
            # Do not call browser.close() here. For a CDP-attached browser that
            # would close the user's visible Chrome/Edge session; process exit
            # is enough to drop the control connection.
            pass


def _choose_attached_page(pages: list[Any], doi: str, landing_url: str) -> Any | None:
    suffix = doi.split("/", 1)[1].lower() if "/" in doi else doi.lower()
    scored: list[tuple[int, Any]] = []
    for page in pages:
        url = (getattr(page, "url", "") or "").lower()
        score = 0
        if suffix and suffix in url:
            score += 10
        if doi.lower() in url:
            score += 10
        if score:
            scored.append((score, page))
    if scored:
        return sorted(scored, key=lambda x: x[0], reverse=True)[0][1]
    return None


def _discover_pdf_links_on_attached_page(page: Any) -> list[str]:
    try:
        rows = page.locator("a").evaluate_all(
            """els => els.map(a => ({ href: a.href || '', text: (a.innerText || a.getAttribute('aria-label') || a.title || '').trim() }))"""
        )
    except Exception:
        return []
    out: list[str] = []
    for row in rows or []:
        href = str((row or {}).get("href") or "")
        text = str((row or {}).get("text") or "")
        hay = f"{href} {text}".lower()
        if href and (".pdf" in hay or "/pdf" in hay or "/epdf" in hay or "/pdfdirect" in hay or text.strip().lower() == "pdf" or "download pdf" in hay or "view pdf" in hay or "/content/articlepdf/" in hay):
            if supplementary_url_reason(f"{href} {text}"):
                continue
            out.append(href)
    return out


def _page_fetch_bytes(page: Any, url: str, *, timeout_ms: int) -> dict[str, Any]:
    return page.evaluate(
        """async ({ url, timeoutMs }) => {
            const controller = new AbortController();
            const timer = setTimeout(() => controller.abort(), timeoutMs);
            try {
                const response = await fetch(url, {
                    credentials: 'include',
                    redirect: 'follow',
                    signal: controller.signal,
                    headers: { 'Accept': 'application/pdf,application/octet-stream;q=0.9,text/html;q=0.2,*/*;q=0.1' }
                });
                const buffer = await response.arrayBuffer();
                const bytes = new Uint8Array(buffer);
                let binary = '';
                const chunkSize = 0x8000;
                for (let i = 0; i < bytes.length; i += chunkSize) {
                    binary += String.fromCharCode.apply(null, bytes.subarray(i, i + chunkSize));
                }
                return {
                    status: response.status,
                    ok: response.ok,
                    url: response.url,
                    content_type: response.headers.get('content-type') || '',
                    body_base64: btoa(binary)
                };
            } finally {
                clearTimeout(timer);
            }
        }""",
        {"url": url, "timeoutMs": timeout_ms},
    )
