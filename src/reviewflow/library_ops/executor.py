from __future__ import annotations

import html
import json
import os
import re
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from reviewflow.connectors.zotero_fulltext import extract_pdf_text, find_best_item
from reviewflow.fulltext import normalize_doi, resolve_fulltext
from reviewflow.fulltext.browser_downloader import (
    BrowserDownloadResult,
    BrowserFulltextDownloader,
    browser_session_enabled,
    default_browser_cdp_url,
    download_from_attached_browser,
    validate_pdf_file,
)
from reviewflow.fulltext.pdf_semantics import candidate_supplementary_reason
from reviewflow.fulltext.resolver import sort_download_candidates
from reviewflow.fulltext.resolver import ResolverConfig, download_candidate
from reviewflow.library_ops.queue import archive_plan, claim_plan, executions_dir, failed_dir, load_plan, list_plans, processed_dir
from reviewflow.zotero.local_js_library_ops import build_library_ops_apply_script, build_library_ops_instructions
from reviewflow.zotero.connector_bridge import apply_bundle_via_zotero_connector
from reviewflow.zotero.macos_auto_apply import auto_apply_js_in_zotero


@dataclass(frozen=True)
class ExecutionArtifacts:
    execution_dir: Path
    report_json: Path
    bundle_json: Path | None = None
    apply_js: Path | None = None
    apply_instructions: Path | None = None
    downloaded_file: Path | None = None
    resolved_json: Path | None = None
    extracted_text: Path | None = None
    auto_apply_ok: bool | None = None
    auto_apply_message: str = ""


@dataclass(frozen=True)
class ConsumerResult:
    plan_id: str
    status: str
    plan_path: Path
    archived_plan: Path | None = None
    execution_dir: Path | None = None
    report_json: Path | None = None
    message: str = ""


ALLOWED_AUTO_PLAN_TYPES = {"tag_update", "fulltext_fetch", "fulltext_resolve", "ingest_candidate", "manual_pdf_attach"}


def _utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _execution_dir(plan_id: str, *, root: str | Path | None = None) -> Path:
    p = executions_dir(root) / plan_id
    p.mkdir(parents=True, exist_ok=True)
    return p


def _json_write(path: Path, data: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def _auto_apply_report_timeout_seconds() -> float:
    raw = os.environ.get("REVIEWFLOW_AUTO_APPLY_REPORT_TIMEOUT_MS", "60000")
    try:
        return max(0.0, float(raw) / 1000.0)
    except ValueError:
        return 60.0


def _zotero_auto_apply_lock_path() -> Path:
    raw = os.environ.get("REVIEWFLOW_ZOTERO_AUTO_APPLY_LOCK", "")
    if raw.strip():
        return Path(raw).expanduser()
    return Path(tempfile.gettempdir()) / "reviewflow-zotero-auto-apply.lock"


@contextmanager
def _zotero_auto_apply_lock() -> Iterator[None]:
    lock_path = _zotero_auto_apply_lock_path()
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+", encoding="utf-8") as lock_file:
        locked = False
        try:
            if os.name == "posix":
                import fcntl

                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
                locked = True
            yield
        finally:
            if locked:
                import fcntl

                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def _auto_apply_js_and_wait_for_report(js_path: Path, report_path: Path, bundle_path: Path | None = None) -> tuple[bool, str]:
    # Prefer the ReviewFlow Zotero Connector bridge. Keep the legacy local-js
    # entry point as a compatibility fallback so tests and older app bundles
    # still exercise the same report-confirmation gate.
    with _zotero_auto_apply_lock():
        try:
            report_path.unlink()
        except FileNotFoundError:
            pass
        bridge_message = ""
        if bundle_path:
            bridge_res = apply_bundle_via_zotero_connector(bundle_path)
            if bridge_res.ok:
                report_ok, report_message = _wait_for_apply_report(report_path, timeout_seconds=20.0)
                return report_ok, f"{bridge_res.message} {report_message}"
            bridge_message = bridge_res.message
            try:
                report_path.unlink()
            except FileNotFoundError:
                pass

        auto_res = auto_apply_js_in_zotero(js_path)
        if not auto_res.ok:
            prefix = f"{bridge_message} " if bridge_message else ""
            return False, f"{prefix}{auto_res.message}".strip()
        report_ok, report_message = _wait_for_apply_report(report_path, timeout_seconds=20.0)
        prefix = f"{bridge_message} " if bridge_message else ""
        return report_ok, f"{prefix}{auto_res.message} {report_message}".strip()


def _read_apply_report_status(report_path: Path) -> tuple[bool, str]:
    try:
        payload = json.loads(report_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, f"Zotero apply report exists but could not be read: {exc}"
    summary = payload.get("summary") or {}
    try:
        total = int(summary.get("total") or 0)
        errors = int(summary.get("errors") or 0)
    except Exception:
        total = 0
        errors = 1
    if errors:
        return False, f"Zotero apply report completed with {errors} error(s): {report_path}"
    return True, f"Zotero apply report confirmed ({total} operation(s)): {report_path}"


def _read_json_if_exists(path: Path | None) -> dict[str, Any]:
    if not path or not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return payload if isinstance(payload, dict) else {}


def _wait_for_apply_report(report_path: Path, *, timeout_seconds: float | None = None) -> tuple[bool, str]:
    timeout = _auto_apply_report_timeout_seconds() if timeout_seconds is None else max(0.0, timeout_seconds)
    deadline = time.monotonic() + timeout
    while True:
        if report_path.exists():
            return _read_apply_report_status(report_path)
        if time.monotonic() >= deadline:
            return False, f"Zotero auto-apply was triggered but no apply report appeared within {timeout:.1f}s: {report_path}"
        time.sleep(0.25)


def _write_json_update(path: Path, updates: dict[str, Any]) -> None:
    payload = _read_json_if_exists(path)
    payload.update(updates)
    _json_write(path, payload)


def _status_path_for_plan(plan_id: str, *, root: str | Path | None = None, status: str = "processed") -> Path:
    directory = processed_dir(root) if status == "processed" else failed_dir(root)
    return directory / f"{plan_id}.json.status.json"


def _move_failed_plan_to_processed(plan_id: str, *, root: str | Path | None = None) -> Path | None:
    failed_plan = failed_dir(root) / f"{plan_id}.json"
    if not failed_plan.exists():
        return None
    processed_plan = processed_dir(root) / failed_plan.name
    if processed_plan.exists():
        processed_plan = processed_dir(root) / f"{failed_plan.stem}_{int(time.time())}{failed_plan.suffix}"
    failed_plan.rename(processed_plan)
    old_status = failed_plan.with_suffix(failed_plan.suffix + ".status.json")
    if old_status.exists():
        new_status = processed_plan.with_suffix(processed_plan.suffix + ".status.json")
        old_status.rename(new_status)
    return processed_plan


def _candidate_is_pdf(candidate: dict[str, Any]) -> bool:
    url_l = str(candidate.get("url") or "").lower()
    ctype = str(candidate.get("content_type") or "").lower()
    kind = str(candidate.get("kind") or "").lower()
    return ("pdf" in ctype) or kind.endswith("pdf") or url_l.endswith(".pdf") or ".pdf?" in url_l


def _candidate_is_xml(candidate: dict[str, Any]) -> bool:
    url_l = str(candidate.get("url") or "").lower()
    ctype = str(candidate.get("content_type") or "").lower()
    kind = str(candidate.get("kind") or "").lower()
    return ("xml" in ctype) or kind.endswith("xml") or "httpaccept=text/xml" in url_l


def _science_direct_api_first_required(resolution: dict[str, Any], route: Any, direct_candidates: list[dict[str, Any]]) -> bool:
    route_l = str(route or "").lower()
    publisher_l = str(resolution.get("publisher") or resolution.get("publisher_route") or "").lower()
    recommended_l = str(resolution.get("recommended_route") or "").lower()
    return (
        route_l == "sciencedirect_api"
        or recommended_l == "sciencedirect_api"
        or "elsevier" in publisher_l
        or "sciencedirect" in publisher_l
        or any(str(c.get("source") or "").lower() == "elsevier" for c in direct_candidates)
    )


def _file_header(path: Path | None, limit: int = 16) -> str:
    if not path:
        return ""
    try:
        return path.read_bytes()[:limit].decode("utf-8", errors="replace")
    except Exception:
        return ""


def _next_step_for_failure(reason: str, publisher: str = "") -> str:
    reason = (reason or "").strip()
    publisher_label = publisher or "publisher"
    publisher_l = publisher_label.lower()
    if "elsevier" in publisher_l or "sciencedirect" in publisher_l:
        if "api" not in reason.lower() and "browser" in reason.lower():
            return "ScienceDirect/Elsevier 全文应先复查 MCP/API（sciencedirect_fulltext_by_doi 或 fulltext queue）是否失败；确认失败后再人工补 PDF 到远端 Zotero/附件位置。"
    if reason in {"login_required", "needs_login"}:
        return f"需要在本地浏览器中完成 {publisher_label} 机构登录后重试。"
    if reason == "manual_verification_required":
        return f"需要在可见浏览器中完成人机验证，然后使用同一个浏览器 profile 重试 {publisher_label} 下载。"
    if reason in {"subscription_required", "access_denied"}:
        return "页面可访问但机构账号可能没有全文权限；请人工确认订阅权限或换用 OA/馆际互借来源。"
    if reason == "no_pdf_found":
        return "已找到落地页但没有可识别 PDF 链接；可手动检查页面结构并补充 publisher selector。"
    if "not_pdf" in reason or "downloaded_payload_not_pdf" in reason:
        return "下载到的内容不是 PDF，已拒绝挂 Zotero；请查看 attempted_candidates 和 file_header。"
    if "supplementary_pdf" in reason or "supplementary_candidate" in reason:
        return "下载到的是 Supporting Information / Supplementary Material，不是正文全文，已拒绝挂回 Zotero；请人工补正文 PDF 后重跑 Step 8。"
    if reason == "pdf_not_available_xml_saved":
        return "已保存 XML/文本全文片段，但没有可挂载的 PDF 附件。"
    return "查看 execution_report.json 中的 attempted_candidates 和 resolved.json 后重试；若仍失败，请在远端 Mac 的 Zotero 对应条目手动添加 PDF，或把 PDF 放到远端 MCP 可读位置后重跑 Step 8。"


def _fulltext_plan_requires_pdf(plan: dict[str, Any]) -> bool:
    """Fulltext queue plans are successful only when a PDF is present.

    An existing Zotero attachment is handled separately by the execution report
    route. Ingest plans may still be useful as metadata/tag/note operations even
    when no PDF is available, so they are not treated as hard failures here.
    """
    plan_type = str(plan.get("plan_type") or "")
    if plan_type not in {"fulltext_fetch", "fulltext_resolve"}:
        return False
    return bool(plan.get("require_pdf", True))


def _fulltext_report_failure(plan: dict[str, Any], report: dict[str, Any]) -> str:
    if not _fulltext_plan_requires_pdf(plan):
        return ""
    route = str(report.get("route") or "")
    if route == "zotero_existing_attachment":
        return ""
    if report.get("pdf_valid") is True:
        return ""
    reason = str(report.get("failure_reason") or "").strip() or "no_valid_pdf_downloaded"
    next_step = str(report.get("recommended_next_step") or "").strip()
    message = f"fulltext_fetch_failed:{reason}"
    if next_step:
        message += f"; {next_step}"
    return message


def _crossref_item_metadata(doi: str, title: str = "") -> dict[str, Any]:
    from reviewflow.fulltext.resolver import _crossref_metadata  # local helper reuse
    msg = _crossref_metadata(doi, ResolverConfig.from_env())
    date_parts = (((msg.get("issued") or {}).get("date-parts") or [[None]])[0])
    year = str(date_parts[0]) if date_parts and date_parts[0] else ""
    creators = []
    for author in msg.get("author") or []:
        if not isinstance(author, dict):
            continue
        creators.append({
            "creatorType": "author",
            "firstName": author.get("given") or "",
            "lastName": author.get("family") or author.get("name") or "",
        })
    volume = msg.get("volume") or ""
    issue = msg.get("issue") or ""
    pages = msg.get("page") or ""
    container = ""
    ct = msg.get("container-title") or []
    if isinstance(ct, list) and ct:
        container = ct[0]
    item_type = "journalArticle"
    if (msg.get("type") or "").lower() in {"proceedings-article", "journal-article"}:
        item_type = "journalArticle"
    return {
        "itemType": item_type,
        "fields": {
            "title": title or ((msg.get("title") or [""])[0] if isinstance(msg.get("title"), list) else msg.get("title") or ""),
            "DOI": doi,
            "date": year,
            "publicationTitle": container,
            "volume": volume,
            "issue": issue,
            "pages": pages,
            "url": msg.get("URL") or (f"https://doi.org/{doi}" if doi else ""),
            "abstractNote": _strip_markup(msg.get("abstract") or ""),
        },
        "creators": creators,
        "source": "crossref",
    }


def _scopus_item_metadata(doi: str, title: str = "") -> dict[str, Any]:
    from reviewflow.elsevier.client import ElsevierClient

    payload = ElsevierClient().scopus_abstract(doi, identifier_type="doi")
    response = payload.get("abstracts-retrieval-response") if isinstance(payload, dict) else {}
    if not isinstance(response, dict):
        response = payload if isinstance(payload, dict) else {}
    core = response.get("coredata") if isinstance(response.get("coredata"), dict) else {}
    authors_obj = response.get("authors") if isinstance(response.get("authors"), dict) else {}
    creators = _creators_from_scopus_authors(authors_obj.get("author") or response.get("author") or [])
    cover_date = _first_metadata_value(core.get("prism:coverDate") or core.get("coverDate") or core.get("date"))
    scopus_title = _first_metadata_value(core.get("dc:title") or core.get("title"))
    return {
        "itemType": "journalArticle",
        "fields": {
            "title": title or scopus_title,
            "DOI": normalize_doi(_first_metadata_value(core.get("prism:doi") or core.get("doi")) or doi),
            "date": cover_date[:4] if len(cover_date) >= 4 else cover_date,
            "publicationTitle": _first_metadata_value(core.get("prism:publicationName") or core.get("source-title")),
            "volume": _first_metadata_value(core.get("prism:volume") or core.get("volume")),
            "issue": _first_metadata_value(core.get("prism:issueIdentifier") or core.get("issue")),
            "pages": _first_metadata_value(core.get("prism:pageRange") or core.get("pageRange") or core.get("pages")),
            "url": _first_metadata_value(core.get("prism:url") or core.get("url")) or (f"https://doi.org/{normalize_doi(doi)}" if doi else ""),
            "abstractNote": _strip_markup(_first_metadata_value(core.get("dc:description") or core.get("description") or core.get("abstract"))),
        },
        "creators": creators,
        "source": "scopus_abstract",
    }


def _first_metadata_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return _first_metadata_value(value[0]) if value else ""
    if isinstance(value, dict):
        for key in ("$", "_", "value", "text"):
            if key in value:
                return _first_metadata_value(value.get(key))
        return ""
    return str(value).strip()


def _strip_markup(text: str) -> str:
    value = html.unescape(str(text or ""))
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value


def _creators_from_scopus_authors(raw_authors: Any) -> list[dict[str, str]]:
    if raw_authors is None:
        return []
    authors = raw_authors if isinstance(raw_authors, list) else [raw_authors]
    creators: list[dict[str, str]] = []
    for author in authors:
        if not isinstance(author, dict):
            text = str(author or "").strip()
            if text:
                creators.append({"creatorType": "author", "name": text})
            continue
        preferred = author.get("preferred-name") if isinstance(author.get("preferred-name"), dict) else {}
        surname = str(author.get("ce:surname") or author.get("surname") or preferred.get("ce:surname") or preferred.get("surname") or "").strip()
        given = str(author.get("ce:given-name") or author.get("given-name") or author.get("given") or preferred.get("ce:given-name") or preferred.get("given-name") or "").strip()
        indexed = str(author.get("ce:indexed-name") or author.get("indexed-name") or author.get("name") or "").strip()
        if surname or given:
            creators.append({"creatorType": "author", "firstName": given, "lastName": surname or indexed})
        elif indexed:
            creators.append({"creatorType": "author", "name": indexed})
    return creators


def _coerce_item_metadata(raw_metadata: dict[str, Any]) -> dict[str, Any]:
    metadata = dict(raw_metadata or {})
    if "fields" in metadata and isinstance(metadata.get("fields"), dict):
        return {
            "itemType": metadata.get("itemType") or "journalArticle",
            "fields": dict(metadata.get("fields") or {}),
            "creators": list(metadata.get("creators") or []),
            "source": metadata.get("source") or "",
        }
    creators = metadata.pop("creators", [])
    item_type = metadata.pop("itemType", "journalArticle")
    source = metadata.pop("source", "")
    return {"itemType": item_type or "journalArticle", "fields": metadata, "creators": list(creators or []), "source": source}


def _merge_item_metadata(primary: dict[str, Any], fallback: dict[str, Any]) -> dict[str, Any]:
    """Merge item metadata, preserving non-empty primary values."""
    primary = _coerce_item_metadata(primary)
    fallback = _coerce_item_metadata(fallback)
    fields = dict(fallback.get("fields") or {})
    for key, value in (primary.get("fields") or {}).items():
        if str(value or "").strip():
            fields[key] = value
    creators = list(primary.get("creators") or []) or list(fallback.get("creators") or [])
    return {
        "itemType": primary.get("itemType") or fallback.get("itemType") or "journalArticle",
        "fields": fields,
        "creators": creators,
        "source": primary.get("source") or fallback.get("source") or "",
    }


def _metadata_needs_enrichment(metadata: dict[str, Any]) -> bool:
    fields = metadata.get("fields") or {}
    return not fields.get("title") or not fields.get("publicationTitle") or not fields.get("abstractNote") or not metadata.get("creators")


def _build_provenance_note(plan: dict[str, Any], resolution: dict[str, Any] | None, downloaded_file: Path | None) -> dict[str, Any]:
    marker = f"reviewflow:library_ops:{plan.get('plan_id')}"
    lines = [
        f"<p><b>ReviewFlow library ops</b></p>",
        f"<p>{html.escape(marker)}</p>",
        f"<p><b>Plan type:</b> {html.escape(str(plan.get('plan_type', '')))}</p>",
        f"<p><b>Created at:</b> {html.escape(str(plan.get('created_at', '')))}</p>",
    ]
    if plan.get("doi"):
        lines.append(f"<p><b>DOI:</b> {html.escape(str(plan.get('doi')))}</p>")
    if resolution:
        lines.append(f"<p><b>Recommended route:</b> {html.escape(str(resolution.get('recommended_route', '')))}</p>")
        chosen = resolution.get("chosen_candidate") or {}
        if chosen.get("url"):
            lines.append(f"<p><b>Resolved URL:</b> <a href='{html.escape(str(chosen['url']))}'>{html.escape(str(chosen['url']))}</a></p>")
    if downloaded_file:
        lines.append(f"<p><b>Downloaded file:</b> {html.escape(str(downloaded_file.name))}</p>")
    sha = ""
    if resolution:
        browser_result = resolution.get("browser_result") or {}
        sha = str(browser_result.get("sha256") or resolution.get("sha256") or "")
    if sha:
        lines.append(f"<p><b>SHA-256:</b> {html.escape(sha)}</p>")
    return {
        "marker": marker,
        "html": "\n".join(lines),
    }


def _build_plan_note(plan: dict[str, Any]) -> dict[str, Any] | None:
    note = str(plan.get("note") or "").strip()
    if not note:
        return None
    marker = f"reviewflow:library_ops_note:{plan.get('plan_id')}"
    if note.lstrip().startswith("<"):
        body = note
    else:
        body = "<p>" + html.escape(note).replace("\n", "<br/>") + "</p>"
    return {
        "marker": marker,
        "html": "\n".join([
            "<p><b>ReviewFlow AI章节分类记录</b></p>",
            f"<p>{html.escape(marker)}</p>",
            body,
        ]),
    }


def _target_collection(plan: dict[str, Any]) -> str:
    raw = plan.get("target_collection")
    if raw is None or raw == "":
        raw = os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or ""
    if isinstance(raw, (list, tuple)):
        vals = [str(x).strip() for x in raw if str(x).strip()]
        if len(vals) > 1:
            raise ValueError("ReviewFlow library ops supports one target_collection per paper.")
        return vals[0] if vals else ""
    return str(raw or "").strip()


def _status_write(plan_path: Path, payload: dict[str, Any]) -> Path:
    path = plan_path.with_suffix(plan_path.suffix + ".status.json")
    return _json_write(path, payload)


def _plan_created_at(plan: dict[str, Any]) -> datetime | None:
    raw = str(plan.get("created_at") or "").strip()
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def validate_auto_plan(
    plan: dict[str, Any],
    *,
    require_target_collection: bool = True,
    required_target_collection: str = "",
) -> None:
    plan_type = str(plan.get("plan_type") or "")
    if plan_type not in ALLOWED_AUTO_PLAN_TYPES:
        raise ValueError(f"plan_type_not_allowed:{plan_type}")
    collection = _target_collection(plan)
    if require_target_collection and not collection:
        raise ValueError("target_collection_required")
    required = str(required_target_collection or "").strip()
    if required and collection != required:
        raise ValueError(f"target_collection_mismatch:{collection or '<empty>'} != {required}")


def _ensure_metadata(plan: dict[str, Any]) -> dict[str, Any]:
    raw_metadata = dict(plan.get("metadata") or {})
    metadata = _coerce_item_metadata(raw_metadata)
    fields = metadata.get("fields") or {}
    doi = normalize_doi(plan.get("doi") or fields.get("DOI") or fields.get("doi") or "")
    title = plan.get("title") or fields.get("title") or ""
    if doi and _metadata_needs_enrichment(metadata):
        for fetcher in (_scopus_item_metadata, _crossref_item_metadata):
            try:
                fetched = fetcher(doi, title=title)
            except Exception:
                continue
            metadata = _merge_item_metadata(metadata, fetched)
            if not _metadata_needs_enrichment(metadata):
                break
    if not metadata:
        metadata = {"itemType": "journalArticle", "fields": {"title": title, "DOI": doi}}
    else:
        metadata.setdefault("itemType", "journalArticle")
        fields = metadata.setdefault("fields", {})
        if title and not fields.get("title"):
            fields["title"] = title
        if doi and not fields.get("DOI"):
            fields["DOI"] = doi
    return metadata


def _download_sha256(resolution: dict[str, Any] | None, downloaded_file: Path | None) -> str:
    if resolution:
        browser_result = resolution.get("browser_result") or {}
        if browser_result.get("sha256"):
            return str(browser_result.get("sha256"))
    if not downloaded_file or not downloaded_file.exists():
        return ""
    try:
        import hashlib

        return hashlib.sha256(downloaded_file.read_bytes()).hexdigest()
    except Exception:
        return ""


def resolve_doi_and_stage(
    doi: str,
    *,
    title: str = "",
    publisher_hint: str = "",
    landing_url: str = "",
    candidate_urls: list[str] | None = None,
    download_dir: str | Path,
    browser_profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    browser_timeout_ms: int = 120000,
    headless_browser: bool = False,
    interactive_login: bool = True,
    prefer_browser: bool = False,
    browser_cdp_url: str | None = None,
    allow_browser_fallback: bool = True,
) -> tuple[dict[str, Any], Path | None, Path | None]:
    resolution = resolve_fulltext(doi, title=title, publisher_hint=publisher_hint)
    if landing_url:
        resolution["browser_landing_url"] = landing_url
        resolution["landing_url"] = resolution.get("landing_url") or landing_url
    if candidate_urls:
        merged_urls: list[str] = []
        for url in list(resolution.get("browser_candidate_urls") or []) + list(candidate_urls or []):
            if url and url not in merged_urls:
                merged_urls.append(url)
        resolution["browser_candidate_urls"] = merged_urls
    out_dir = Path(download_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    downloaded: Path | None = None
    text_path: Path | None = None
    route = resolution.get("recommended_route")

    if route == "zotero_existing_attachment":
        return resolution, None, None

    attempts: list[dict[str, Any]] = []
    browser_result: BrowserDownloadResult | None = None
    ordered_candidates = sort_download_candidates(resolution.get("candidates") or [], preferred_kind="pdf")
    pdf_candidates = [c for c in ordered_candidates if _candidate_is_pdf(c)]
    xml_candidates = [c for c in ordered_candidates if _candidate_is_xml(c)]
    direct_candidates = pdf_candidates + [c for c in xml_candidates if c not in pdf_candidates]

    direct_first_required = _science_direct_api_first_required(resolution, route, direct_candidates)
    if direct_candidates and (not prefer_browser or direct_first_required):
        if prefer_browser and direct_first_required:
            resolution["direct_first_overrode_prefer_browser"] = True
            resolution["direct_first_reason"] = "ScienceDirect/Elsevier fulltext must try MCP/API/direct candidates before browser fallback."
        for candidate in direct_candidates:
            supp_reason = candidate_supplementary_reason(candidate)
            row = {
                "url": str(candidate.get("url") or ""),
                "source": str(candidate.get("source") or ""),
                "kind": str(candidate.get("kind") or ""),
                "status": "started",
            }
            attempts.append(row)
            if supp_reason:
                row.update({"status": "skipped_supplementary_candidate", "error": f"supplementary_candidate:{supp_reason}"})
                continue
            try:
                dl = download_candidate(candidate, out_dir, doi=doi, title=title)
                downloaded = Path(dl["path"]).resolve()
                row.update({"status": "downloaded", "path": str(downloaded), "content_type": dl.get("content_type") or ""})
                if downloaded.suffix.lower() == ".pdf":
                    validation = validate_pdf_file(downloaded, source_url=str(candidate.get("url") or ""), attachment_title=str(candidate.get("title") or ""))
                    row["pdf_validation"] = validation.to_dict()
                    if not validation.ok:
                        row.update({"status": validation.error or "invalid_pdf", "error": validation.error or "invalid_pdf"})
                        try:
                            downloaded.unlink(missing_ok=True)
                        except Exception:
                            pass
                        downloaded = None
                        continue
                resolution["chosen_candidate"] = candidate
                break
            except Exception as exc:
                row.update({"status": "failed", "error": str(exc)})

    if downloaded is None and allow_browser_fallback:
        landing_url = resolution.get("browser_landing_url") or resolution.get("landing_url") or f"https://doi.org/{normalize_doi(doi)}"
        browser_candidates = list(resolution.get("browser_candidate_urls") or [])
        failed_direct_urls = [a.get("url") for a in attempts if a.get("url")]
        for url in failed_direct_urls:
            if url not in browser_candidates:
                browser_candidates.append(url)
        if browser_cdp_url is None and browser_session_enabled():
            browser_cdp_url = default_browser_cdp_url()
        if browser_cdp_url:
            browser_result = download_from_attached_browser(
                cdp_url=browser_cdp_url,
                downloads_dir=out_dir,
                doi=doi,
                title=title,
                publisher_hint=publisher_hint or resolution.get("publisher_route") or resolution.get("publisher") or "",
                landing_url=landing_url,
                candidate_urls=browser_candidates,
                timeout_ms=browser_timeout_ms,
            )
        else:
            downloader = BrowserFulltextDownloader(
                profile_dir=str(browser_profile_dir or os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or (Path.home() / ".reviewflow/.reviewflow-playwright")),
                downloads_dir=str(out_dir),
                browser_channel=browser_channel if browser_channel is not None else os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or None,
                headless=headless_browser,
                timeout_ms=browser_timeout_ms,
            )
            browser_result = downloader.download_by_doi(
                doi=doi,
                title=title,
                publisher_hint=publisher_hint or resolution.get("publisher_route") or resolution.get("publisher") or "",
                landing_url=landing_url,
                candidate_urls=browser_candidates,
                require_pdf=True,
                interactive_login=interactive_login,
            )
        resolution["browser_result"] = browser_result.to_dict()
        if browser_result.downloaded_file:
            downloaded = Path(browser_result.downloaded_file).expanduser().resolve()
        if browser_result.text_excerpt_file:
            text_path = Path(browser_result.text_excerpt_file).expanduser().resolve()
    elif downloaded is None and not allow_browser_fallback:
        resolution["failure_reason"] = f"browser_fallback_not_allowed:{resolution.get('recommended_route') or 'unknown'}"

    if attempts:
        resolution["download_attempts"] = attempts

    if downloaded and downloaded.suffix.lower() == ".pdf":
        try:
            txt = extract_pdf_text(downloaded, max_chars=80000, max_pages=30)
        except Exception as exc:
            txt = f"[PDF text extraction failed]\n{exc}"
        text_path = downloaded.with_suffix(".txt")
        text_path.write_text(txt, encoding="utf-8")
    elif downloaded and downloaded.suffix.lower() in {".xml", ".txt", ".html"}:
        try:
            txt = downloaded.read_text(encoding="utf-8", errors="replace")
        except Exception:
            txt = ""
        text_path = downloaded.with_suffix(downloaded.suffix + ".txt")
        text_path.write_text(txt[:80000], encoding="utf-8")

    if downloaded is None and browser_result and browser_result.error:
        resolution["failure_reason"] = browser_result.error
    elif downloaded is None and attempts:
        resolution["failure_reason"] = str(attempts[-1].get("error") or attempts[-1].get("status") or "download_failed")
    elif downloaded and downloaded.suffix.lower() != ".pdf":
        resolution["failure_reason"] = "pdf_not_available_xml_saved"

    return resolution, downloaded, text_path


def _bundle_for_plan(plan: dict[str, Any], resolution: dict[str, Any] | None, downloaded_file: Path | None) -> dict[str, Any]:
    if plan.get("plan_type") == "tag_update":
        item_key = str(plan.get("item_key") or "").strip()
        operations: list[dict[str, Any]] = []
        tags = [x for x in (plan.get("add_tags") or plan.get("target_tags") or []) if x]
        if tags:
            operations.append({"action": "add_tags", "item_key": item_key, "add_tags": tags})
        collection = _target_collection(plan)
        if collection:
            operations.append({"action": "add_to_collection", "item_key": item_key, "target_collection": collection})
        plan_note = _build_plan_note(plan)
        if plan_note:
            operations.append({"action": "upsert_note", "item_key": item_key, "note": plan_note})
        return {
            "schema_version": "reviewflow.library_ops_bundle.v1",
            "created_at": _utcnow(),
            "plan_ref": {"plan_id": plan.get("plan_id"), "plan_type": plan.get("plan_type")},
            "operations": operations,
        }

    doi = normalize_doi(plan.get("doi") or "")
    title = str(plan.get("title") or "").strip()
    metadata = _ensure_metadata(plan)
    existing = None
    if plan.get("item_key"):
        existing = {"metadata": {"zotero_key": plan.get("item_key")}}
    elif doi or title:
        try:
            existing = find_best_item(doi=doi, title=title)
        except Exception:
            existing = None

    item_key = ((existing or {}).get("metadata") or {}).get("zotero_key") or plan.get("item_key") or ""
    title = title or (((existing or {}).get("metadata") or {}).get("title") or metadata.get("fields", {}).get("title") or "")

    operations: list[dict[str, Any]] = []
    ensure = {
        "action": "ensure_item",
        "item_key": item_key,
        "doi": doi,
        "title": title,
        "desired": metadata,
    }
    operations.append(ensure)

    tags = [x for x in (plan.get("target_tags") or plan.get("add_tags") or []) if x]
    if tags:
        operations.append({"action": "add_tags", "item_key": item_key, "doi": doi, "title": title, "add_tags": tags})

    collection = _target_collection(plan)
    if collection:
        operations.append({"action": "add_to_collection", "item_key": item_key, "doi": doi, "title": title, "target_collection": collection})

    provenance = _build_provenance_note(plan, resolution, downloaded_file)
    operations.append({"action": "upsert_note", "item_key": item_key, "doi": doi, "title": title, "note": provenance})
    plan_note = _build_plan_note(plan)
    if plan_note:
        operations.append({"action": "upsert_note", "item_key": item_key, "doi": doi, "title": title, "note": plan_note})

    if downloaded_file and downloaded_file.suffix.lower() == ".pdf":
        operations.append({
            "action": "attach_pdf",
            "item_key": item_key,
            "doi": doi,
            "title": title,
            "file_path": str(downloaded_file),
            "title_override": downloaded_file.name,
            "sha256": _download_sha256(resolution, downloaded_file),
        })

    return {
        "schema_version": "reviewflow.library_ops_bundle.v1",
        "created_at": _utcnow(),
        "plan_ref": {"plan_id": plan.get("plan_id"), "plan_type": plan.get("plan_type")},
        "operations": operations,
    }


def execute_plan(
    plan_path: str | Path,
    *,
    root: str | Path | None = None,
    browser_profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    browser_timeout_ms: int = 120000,
    headless_browser: bool = False,
    interactive_login: bool = True,
    prefer_browser: bool = False,
    browser_cdp_url: str | None = None,
    dry_run_js: bool = False,
    auto_apply_zotero: bool = False,
    allow_browser_fallback: bool = True,
) -> ExecutionArtifacts:
    plan = load_plan(plan_path)
    plan_id = str(plan.get("plan_id") or Path(plan_path).stem)
    exec_dir = _execution_dir(plan_id, root=root)
    download_dir = exec_dir / "downloads"
    resolution: dict[str, Any] | None = None
    downloaded_file: Path | None = None
    text_path: Path | None = None
    resolution_error = ""

    if plan.get("plan_type") in {"fulltext_fetch", "fulltext_resolve", "ingest_candidate"} and plan.get("doi"):
        try:
            plan_candidate_urls = list(plan.get("candidate_urls") or [])
            if plan.get("candidate_url"):
                plan_candidate_urls.append(str(plan.get("candidate_url")))
            plan_allows_browser = bool(plan.get("browser_fallback", True))
            resolution, downloaded_file, text_path = resolve_doi_and_stage(
                plan.get("doi") or "",
                title=plan.get("title") or "",
                publisher_hint=plan.get("publisher_hint") or "",
                landing_url=plan.get("landing_url") or "",
                candidate_urls=plan_candidate_urls,
                download_dir=download_dir,
                browser_profile_dir=browser_profile_dir,
                browser_channel=browser_channel,
                browser_timeout_ms=browser_timeout_ms,
                headless_browser=headless_browser,
                interactive_login=interactive_login,
                prefer_browser=prefer_browser,
                browser_cdp_url=browser_cdp_url,
                allow_browser_fallback=allow_browser_fallback and plan_allows_browser,
            )
        except Exception as exc:
            resolution_error = str(exc)
            resolution = {
                "doi": normalize_doi(plan.get("doi") or ""),
                "title": plan.get("title") or "",
                "publisher": plan.get("publisher_hint") or "",
                "recommended_route": "error",
                "failure_reason": resolution_error,
                "download_attempts": [],
            }
        _json_write(exec_dir / "resolved.json", resolution)

    browser_result = (resolution or {}).get("browser_result") or {}
    direct_attempts = list((resolution or {}).get("download_attempts") or [])
    browser_attempts = list(browser_result.get("attempted_candidates") or [])
    attempted_candidates = direct_attempts + browser_attempts
    pdf_validation = validate_pdf_file(downloaded_file) if downloaded_file and downloaded_file.suffix.lower() == ".pdf" else None
    pdf_valid = bool(pdf_validation and pdf_validation.ok)
    failure_reason = (
        resolution_error
        or str((resolution or {}).get("failure_reason") or "")
        or str(browser_result.get("error") or "")
    )
    if downloaded_file and downloaded_file.suffix.lower() != ".pdf" and not failure_reason:
        failure_reason = "pdf_not_available_xml_saved"
    if pdf_validation and not pdf_validation.ok and not failure_reason:
        failure_reason = pdf_validation.error or "invalid_pdf"
    if not downloaded_file and plan.get("plan_type") in {"fulltext_fetch", "fulltext_resolve", "ingest_candidate"} and plan.get("doi") and not failure_reason and (resolution or {}).get("recommended_route") != "zotero_existing_attachment":
        failure_reason = "no_downloaded_file"
    content_type = str(browser_result.get("content_type") or "")
    if not content_type:
        chosen = (resolution or {}).get("chosen_candidate") or {}
        content_type = str(chosen.get("content_type") or "")
    sha256 = (pdf_validation.sha256 if pdf_validation else None) or str(browser_result.get("sha256") or "") or _download_sha256(resolution, downloaded_file)
    file_header = pdf_validation.file_header if pdf_validation else _file_header(downloaded_file)
    file_size = (pdf_validation.file_size if pdf_validation else None) or (downloaded_file.stat().st_size if downloaded_file and downloaded_file.exists() else None)

    attachable_downloaded_file = downloaded_file
    if pdf_validation and not pdf_validation.ok:
        attachable_downloaded_file = None
    bundle = _bundle_for_plan(plan, resolution, attachable_downloaded_file)
    bundle_path = _json_write(exec_dir / "local_apply_bundle.json", bundle)
    js_path = build_library_ops_apply_script(bundle_path, exec_dir / "local_apply_bundle.js", dry_run=dry_run_js)
    md_path = build_library_ops_instructions(bundle_path, js_path, exec_dir / "RUN_IN_ZOTERO.md")

    auto_apply_ok = None
    auto_apply_message = ""
    if auto_apply_zotero and _fulltext_plan_requires_pdf(plan) and not pdf_valid and str((resolution or {}).get("recommended_route") or "") != "zotero_existing_attachment":
        auto_apply_ok = False
        auto_apply_message = f"Skipped Zotero auto-apply because fulltext_fetch did not produce a valid PDF: {failure_reason or 'no_valid_pdf_downloaded'}"
    elif auto_apply_zotero and js_path.exists():
        auto_apply_ok, auto_apply_message = _auto_apply_js_and_wait_for_report(js_path, exec_dir / "local_apply_report.json", bundle_path)

    report = {
        "schema_version": "reviewflow.library_ops_report.v1",
        "executed_at": _utcnow(),
        "plan_path": str(Path(plan_path).expanduser().resolve()),
        "plan_id": plan_id,
        "plan_type": plan.get("plan_type"),
        "execution_dir": str(exec_dir),
        "downloaded_file": str(downloaded_file) if downloaded_file else "",
        "text_excerpt_path": str(text_path) if text_path else "",
        "browser_used": bool(browser_result),
        "route": str(browser_result.get("route") or (resolution or {}).get("recommended_route") or ""),
        "route_policy": str(plan.get("route_policy") or (resolution or {}).get("route_policy") or ""),
        "prefer_browser_overridden": bool((resolution or {}).get("direct_first_overrode_prefer_browser") or (resolution or {}).get("prefer_browser_overridden")),
        "publisher": str(browser_result.get("publisher") or (resolution or {}).get("publisher_route") or (resolution or {}).get("publisher") or plan.get("publisher_hint") or ""),
        "attempted_candidates": attempted_candidates,
        "needs_login": bool(browser_result.get("needs_login")),
        "login_prompted": bool(browser_result.get("login_prompted")),
        "download_ok": bool(downloaded_file and downloaded_file.exists() and (not downloaded_file.suffix.lower() == ".pdf" or pdf_valid)),
        "pdf_valid": pdf_valid,
        "pdf_validation": pdf_validation.to_dict() if pdf_validation else {},
        "supplementary_pdf_rejected": bool(pdf_validation and str(pdf_validation.error or "").startswith("supplementary_pdf")),
        "file_header": file_header,
        "sha256": sha256 or "",
        "content_type": content_type,
        "file_size": file_size,
        "failure_reason": failure_reason,
        "warnings": list((pdf_validation.warnings if pdf_validation else []) + list(browser_result.get("warnings") or [])),
        "bundle_json": str(bundle_path),
        "apply_js": str(js_path),
        "apply_instructions": str(md_path),
        "recommended_next_step": (
            _next_step_for_failure(failure_reason, str(browser_result.get("publisher") or (resolution or {}).get("publisher") or ""))
            if failure_reason
            else ("Auto-apply sent through ReviewFlow Zotero Connector bridge." if auto_apply_zotero else "Auto-apply disabled; enable ReviewFlow Zotero Connector bridge writeback to attach this bundle.")
        ),
        "auto_apply_ok": auto_apply_ok,
        "auto_apply_message": auto_apply_message,
    }
    report_path = _json_write(exec_dir / "execution_report.json", report)
    return ExecutionArtifacts(
        execution_dir=exec_dir,
        report_json=report_path,
        bundle_json=bundle_path,
        apply_js=js_path,
        apply_instructions=md_path,
        downloaded_file=downloaded_file,
        resolved_json=(exec_dir / "resolved.json") if (exec_dir / "resolved.json").exists() else None,
        extracted_text=text_path,
        auto_apply_ok=auto_apply_ok,
        auto_apply_message=auto_apply_message,
    )


def apply_existing_execution(
    plan_id: str,
    *,
    root: str | Path | None = None,
    dry_run_js: bool = False,
) -> dict[str, Any]:
    """Apply an already-generated local_apply_bundle.js to Zotero.

    This is the repair path for runs where the PDF was downloaded under
    executions/<plan_id>/downloads but the Zotero apply step was skipped or
    failed. It does not re-resolve or re-download the paper.
    """
    pid = str(plan_id or "").strip()
    if not pid:
        raise ValueError("plan_id is required")
    exec_dir = executions_dir(root) / pid
    bundle_path = exec_dir / "local_apply_bundle.json"
    js_path = exec_dir / "local_apply_bundle.js"
    if not js_path.exists():
        if not bundle_path.exists():
            raise FileNotFoundError(f"No local apply bundle found for plan_id={pid}: {bundle_path}")
        js_path = build_library_ops_apply_script(bundle_path, js_path, dry_run=dry_run_js)
    report_path = exec_dir / "local_apply_report.json"
    try:
        report_path.unlink()
    except FileNotFoundError:
        pass
    auto_apply_ok, auto_apply_message = _auto_apply_js_and_wait_for_report(js_path, report_path, bundle_path)

    updates = {
        "auto_apply_ok": auto_apply_ok,
        "auto_apply_message": auto_apply_message,
        "apply_js": str(js_path),
        "apply_report_json": str(report_path),
        "reapplied_at": _utcnow(),
    }
    execution_report = exec_dir / "execution_report.json"
    if execution_report.exists():
        _write_json_update(execution_report, updates)

    if auto_apply_ok:
        moved = _move_failed_plan_to_processed(pid, root=root)
        status_path = moved.with_suffix(moved.suffix + ".status.json") if moved else _status_path_for_plan(pid, root=root, status="processed")
        _write_json_update(status_path, {
            "schema_version": "reviewflow.library_ops_consumer_status.v1",
            "status": "processed",
            "time": _utcnow(),
            "plan_id": pid,
            "execution_dir": str(exec_dir),
            "report_json": str(execution_report),
            **updates,
        })
    else:
        moved = None
        status_path = _status_path_for_plan(pid, root=root, status="failed")
        _write_json_update(status_path, {
            "schema_version": "reviewflow.library_ops_consumer_status.v1",
            "status": "failed",
            "time": _utcnow(),
            "plan_id": pid,
            "execution_dir": str(exec_dir),
            "report_json": str(execution_report),
            "error": f"auto_apply_failed:{auto_apply_message}",
            **updates,
        })

    apply_report = _read_json_if_exists(report_path)
    return {
        "status": "applied" if auto_apply_ok else "failed",
        "plan_id": pid,
        "execution_dir": str(exec_dir),
        "bundle_json": str(bundle_path),
        "apply_js": str(js_path),
        "apply_report_json": str(report_path),
        "auto_apply_ok": auto_apply_ok,
        "auto_apply_message": auto_apply_message,
        "moved_archived_plan": str(moved) if moved else "",
        "status_json": str(status_path),
        "apply_report": apply_report,
    }


def attach_manual_pdf_to_zotero(
    *,
    pdf_path: str | Path,
    root: str | Path | None = None,
    doi: str = "",
    title: str = "",
    item_key: str = "",
    target_collection: str = "",
    target_tags: list[str] | None = None,
    dry_run_js: bool = False,
    auto_apply_zotero: bool = True,
) -> dict[str, Any]:
    """Validate and attach a user-supplied main-article PDF through Zotero JS."""
    pdf = Path(pdf_path).expanduser().resolve()
    plan_id = f"manual_pdf_attach_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')}_{os.getpid()}"
    exec_dir = _execution_dir(plan_id, root=root)
    validation = validate_pdf_file(pdf, attachment_title=pdf.name)
    plan = {
        "schema_version": "reviewflow.library_ops_plan.v1",
        "plan_id": plan_id,
        "plan_type": "manual_pdf_attach",
        "created_at": _utcnow(),
        "source": "manual_pdf_supply",
        "profile": "local",
        "item_key": item_key,
        "doi": normalize_doi(doi or ""),
        "title": title,
        "target_collection": target_collection,
        "target_tags": list(target_tags or []),
        "metadata": {"itemType": "journalArticle", "fields": {"title": title, "DOI": normalize_doi(doi or "")}},
        "manual_pdf_path": str(pdf),
    }
    _json_write(exec_dir / "manual_pdf_attach_plan.json", plan)

    bundle_path: Path | None = None
    js_path: Path | None = None
    md_path: Path | None = None
    auto_apply_ok: bool | None = None
    auto_apply_message = ""

    if validation.ok:
        resolution = {
            "recommended_route": "manual_pdf_supply",
            "route_policy": "manual_pdf_supply_then_ai_reads_pdf_text",
            "sha256": validation.sha256 or "",
        }
        bundle = _bundle_for_plan(plan, resolution, pdf)
        bundle_path = _json_write(exec_dir / "local_apply_bundle.json", bundle)
        js_path = build_library_ops_apply_script(bundle_path, exec_dir / "local_apply_bundle.js", dry_run=dry_run_js)
        md_path = build_library_ops_instructions(bundle_path, js_path, exec_dir / "RUN_IN_ZOTERO.md")
        if auto_apply_zotero:
            auto_apply_ok, auto_apply_message = _auto_apply_js_and_wait_for_report(js_path, exec_dir / "local_apply_report.json", bundle_path)
    else:
        auto_apply_ok = False if auto_apply_zotero else None
        auto_apply_message = f"Skipped Zotero attach because the supplied PDF failed validation: {validation.error}"

    failed = not validation.ok or (auto_apply_zotero and auto_apply_ok is False)
    report = {
        "schema_version": "reviewflow.library_ops_report.v1",
        "executed_at": _utcnow(),
        "plan_id": plan_id,
        "plan_type": "manual_pdf_attach",
        "execution_dir": str(exec_dir),
        "manual_pdf_path": str(pdf),
        "downloaded_file": str(pdf) if validation.ok else "",
        "route": "manual_pdf_supply",
        "download_ok": validation.ok,
        "pdf_valid": validation.ok,
        "pdf_validation": validation.to_dict(),
        "supplementary_pdf_rejected": str(validation.error or "").startswith("supplementary_pdf"),
        "file_header": validation.file_header,
        "sha256": validation.sha256 or "",
        "file_size": validation.file_size,
        "failure_reason": validation.error if not validation.ok else ("" if not failed else f"auto_apply_failed:{auto_apply_message}"),
        "warnings": validation.warnings,
        "bundle_json": str(bundle_path) if bundle_path else "",
        "apply_js": str(js_path) if js_path else "",
        "apply_instructions": str(md_path) if md_path else "",
        "recommended_next_step": (
            "PDF 已挂回 Zotero；下一步让本地 AI 通过 zotero_fetch(include_pdf_text=true) 读取正文，确认后调用 stage4_mark_fulltext_used。"
            if validation.ok and not failed
            else _next_step_for_failure(validation.error or "manual_pdf_attach_failed")
        ),
        "auto_apply_ok": auto_apply_ok,
        "auto_apply_message": auto_apply_message,
    }
    report_path = _json_write(exec_dir / "execution_report.json", report)
    status_dir_status = "failed" if failed else "processed"
    status_path = _status_path_for_plan(plan_id, root=root, status=status_dir_status)
    _write_json_update(status_path, {
        "schema_version": "reviewflow.library_ops_consumer_status.v1",
        "status": status_dir_status,
        "time": _utcnow(),
        "plan_id": plan_id,
        "execution_dir": str(exec_dir),
        "report_json": str(report_path),
        "pdf_valid": validation.ok,
        "auto_apply_ok": auto_apply_ok,
        "auto_apply_message": auto_apply_message,
        "failure_reason": report["failure_reason"],
        "recommended_next_step": report["recommended_next_step"],
    })
    payload = dict(report)
    payload["status"] = status_dir_status
    payload["report_json"] = str(report_path)
    payload["status_json"] = str(status_path)
    return payload


def execute_pending(
    *,
    root: str | Path | None = None,
    plan_type: str | None = None,
    limit: int = 10,
    browser_profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    browser_timeout_ms: int = 120000,
    headless_browser: bool = False,
    interactive_login: bool = True,
    prefer_browser: bool = False,
    browser_cdp_url: str | None = None,
    auto_apply_zotero: bool = False,
) -> list[ExecutionArtifacts]:
    out: list[ExecutionArtifacts] = []
    for plan in list_plans(root=root, plan_type=plan_type)[: max(1, limit)]:
        try:
            out.append(execute_plan(plan, root=root, browser_profile_dir=browser_profile_dir, browser_channel=browser_channel, browser_timeout_ms=browser_timeout_ms, headless_browser=headless_browser, interactive_login=interactive_login, prefer_browser=prefer_browser, browser_cdp_url=browser_cdp_url, auto_apply_zotero=auto_apply_zotero))
        except Exception as exc:
            exec_dir = _execution_dir(plan.stem, root=root)
            _json_write(exec_dir / "execution_error.json", {"plan": str(plan), "error": str(exc), "time": _utcnow()})
    return out


def consume_pending_once(
    *,
    root: str | Path | None = None,
    plan_type: str | None = None,
    limit: int = 10,
    browser_profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    browser_timeout_ms: int = 120000,
    headless_browser: bool = False,
    interactive_login: bool = True,
    prefer_browser: bool = False,
    browser_cdp_url: str | None = None,
    auto_apply_zotero: bool = False,
    dry_run_js: bool = False,
    allow_browser_fallback: bool = False,
    require_target_collection: bool = True,
    required_target_collection: str = "",
    created_after: datetime | None = None,
) -> list[ConsumerResult]:
    """Claim, validate, execute, and archive pending plans exactly once."""
    results: list[ConsumerResult] = []
    handled = 0
    for queued in list_plans(root=root, plan_type=plan_type):
        if handled >= max(1, limit):
            break
        if created_after is not None:
            try:
                queued_plan = load_plan(queued)
            except Exception:
                queued_plan = {}
            created_at = _plan_created_at(queued_plan)
            if created_at is None or created_at < created_after:
                continue
        claimed = claim_plan(queued, root=root)
        if claimed is None:
            continue
        handled += 1
        plan_id = claimed.stem
        artifacts: ExecutionArtifacts | None = None
        try:
            plan = load_plan(claimed)
            plan_id = str(plan.get("plan_id") or claimed.stem)
            validate_auto_plan(
                plan,
                require_target_collection=require_target_collection,
                required_target_collection=required_target_collection,
            )
            artifacts = execute_plan(
                claimed,
                root=root,
                browser_profile_dir=browser_profile_dir,
                browser_channel=browser_channel,
                browser_timeout_ms=browser_timeout_ms,
                headless_browser=headless_browser,
                interactive_login=interactive_login,
                prefer_browser=prefer_browser,
                browser_cdp_url=browser_cdp_url,
                dry_run_js=dry_run_js,
                auto_apply_zotero=auto_apply_zotero,
                allow_browser_fallback=allow_browser_fallback,
            )
            report_payload = _read_json_if_exists(artifacts.report_json)
            fulltext_failure = _fulltext_report_failure(plan, report_payload)
            if fulltext_failure:
                raise RuntimeError(fulltext_failure)
            if auto_apply_zotero and artifacts.auto_apply_ok is False:
                raise RuntimeError(f"auto_apply_failed:{artifacts.auto_apply_message}")
            archived = archive_plan(claimed, "processed", root=root)
            _status_write(archived, {
                "schema_version": "reviewflow.library_ops_consumer_status.v1",
                "status": "processed",
                "time": _utcnow(),
                "plan_id": plan_id,
                "execution_dir": str(artifacts.execution_dir),
                "report_json": str(artifacts.report_json),
                "auto_apply_ok": artifacts.auto_apply_ok,
                "auto_apply_message": artifacts.auto_apply_message,
            })
            results.append(ConsumerResult(
                plan_id=plan_id,
                status="processed",
                plan_path=claimed,
                archived_plan=archived,
                execution_dir=artifacts.execution_dir,
                report_json=artifacts.report_json,
                message=artifacts.auto_apply_message,
            ))
        except Exception as exc:
            report_payload = _read_json_if_exists(artifacts.report_json) if isinstance(artifacts, ExecutionArtifacts) else {}
            try:
                archived = archive_plan(claimed, "failed", root=root)
            except Exception:
                archived = claimed
            exec_dir = artifacts.execution_dir if isinstance(artifacts, ExecutionArtifacts) else _execution_dir(plan_id, root=root)
            report_json = artifacts.report_json if isinstance(artifacts, ExecutionArtifacts) else exec_dir / "execution_error.json"
            status_payload = {
                "schema_version": "reviewflow.library_ops_consumer_status.v1",
                "status": "failed",
                "time": _utcnow(),
                "plan_id": plan_id,
                "error": str(exc),
                "execution_dir": str(exec_dir),
                "report_json": str(report_json),
            }
            for key in ("failure_reason", "recommended_next_step", "downloaded_file", "text_excerpt_path", "route", "pdf_valid", "auto_apply_ok", "auto_apply_message"):
                if key in report_payload:
                    status_payload[key] = report_payload.get(key)
            _status_write(archived, status_payload)
            if not report_json.exists():
                _json_write(report_json, {"plan": str(archived), "error": str(exc), "time": _utcnow()})
            results.append(ConsumerResult(
                plan_id=plan_id,
                status="failed",
                plan_path=claimed,
                archived_plan=archived,
                execution_dir=exec_dir,
                report_json=report_json,
                message=str(exc),
            ))
    return results


def watch_pending(
    *,
    root: str | Path | None = None,
    plan_type: str | None = None,
    limit: int = 10,
    interval_seconds: float = 5.0,
    max_iterations: int | None = None,
    browser_profile_dir: str | Path | None = None,
    browser_channel: str | None = None,
    browser_timeout_ms: int = 120000,
    headless_browser: bool = False,
    interactive_login: bool = True,
    prefer_browser: bool = False,
    browser_cdp_url: str | None = None,
    auto_apply_zotero: bool = False,
    dry_run_js: bool = False,
    allow_browser_fallback: bool = False,
    require_target_collection: bool = True,
    required_target_collection: str = "",
    ignore_existing: bool = False,
    on_results: Callable[[list[ConsumerResult]], None] | None = None,
) -> list[ConsumerResult]:
    """Poll the queue and consume plans until stopped or max_iterations is reached."""
    all_results: list[ConsumerResult] = []
    iteration = 0
    created_after = datetime.now(timezone.utc) if ignore_existing else None
    while True:
        iteration += 1
        results = consume_pending_once(
            root=root,
            plan_type=plan_type,
            limit=limit,
            browser_profile_dir=browser_profile_dir,
            browser_channel=browser_channel,
            browser_timeout_ms=browser_timeout_ms,
            headless_browser=headless_browser,
            interactive_login=interactive_login,
            prefer_browser=prefer_browser,
            browser_cdp_url=browser_cdp_url,
            auto_apply_zotero=auto_apply_zotero,
            dry_run_js=dry_run_js,
            allow_browser_fallback=allow_browser_fallback,
            require_target_collection=require_target_collection,
            required_target_collection=required_target_collection,
            created_after=created_after,
        )
        if results:
            all_results.extend(results)
            if on_results is not None:
                on_results(results)
        if max_iterations is not None and iteration >= max_iterations:
            return all_results
        time.sleep(max(0.2, float(interval_seconds)))
