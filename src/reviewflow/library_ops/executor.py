from __future__ import annotations

import html
import json
import os
import time
from collections.abc import Callable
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
from reviewflow.fulltext.resolver import sort_download_candidates
from reviewflow.fulltext.resolver import ResolverConfig, download_candidate
from reviewflow.library_ops.queue import archive_plan, claim_plan, executions_dir, load_plan, list_plans
from reviewflow.zotero.local_js_library_ops import build_library_ops_apply_script, build_library_ops_instructions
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


ALLOWED_AUTO_PLAN_TYPES = {"tag_update", "fulltext_fetch", "fulltext_resolve", "ingest_candidate"}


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
    raw = os.environ.get("REVIEWFLOW_AUTO_APPLY_REPORT_TIMEOUT_MS", "12000")
    try:
        return max(0.0, float(raw) / 1000.0)
    except ValueError:
        return 12.0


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


def _wait_for_apply_report(report_path: Path, *, timeout_seconds: float | None = None) -> tuple[bool, str]:
    timeout = _auto_apply_report_timeout_seconds() if timeout_seconds is None else max(0.0, timeout_seconds)
    deadline = time.monotonic() + timeout
    while True:
        if report_path.exists():
            return _read_apply_report_status(report_path)
        if time.monotonic() >= deadline:
            return False, f"Zotero auto-apply was triggered but no apply report appeared within {timeout:.1f}s: {report_path}"
        time.sleep(0.25)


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
    if reason == "pdf_not_available_xml_saved":
        return "已保存 XML/文本全文片段，但没有可挂载的 PDF 附件。"
    return "查看 execution_report.json 中的 attempted_candidates 和 resolved.json 后重试；若仍失败，请在远端 Mac 的 Zotero 对应条目手动添加 PDF，或把 PDF 放到远端 MCP 可读位置后重跑 Step 8。"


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
            "abstractNote": msg.get("abstract") or "",
        },
        "creators": creators,
        "source": "crossref",
    }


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
    metadata = dict(plan.get("metadata") or {})
    doi = normalize_doi(plan.get("doi") or metadata.get("doi") or metadata.get("DOI") or "")
    title = plan.get("title") or metadata.get("title") or ""
    if doi and not metadata:
        metadata = _crossref_item_metadata(doi, title=title)
    elif doi and "fields" not in metadata:
        cr = _crossref_item_metadata(doi, title=title)
        merged = cr.get("fields", {})
        merged.update(metadata)
        metadata = {"itemType": metadata.get("itemType") or cr.get("itemType") or "journalArticle", "fields": merged, "creators": metadata.get("creators") or cr.get("creators") or []}
    elif metadata and "fields" not in metadata:
        metadata = {"itemType": metadata.get("itemType") or "journalArticle", "fields": metadata, "creators": metadata.get("creators") or []}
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
            row = {
                "url": str(candidate.get("url") or ""),
                "source": str(candidate.get("source") or ""),
                "kind": str(candidate.get("kind") or ""),
                "status": "started",
            }
            attempts.append(row)
            try:
                dl = download_candidate(candidate, out_dir, doi=doi, title=title)
                downloaded = Path(dl["path"]).resolve()
                row.update({"status": "downloaded", "path": str(downloaded), "content_type": dl.get("content_type") or ""})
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

    bundle = _bundle_for_plan(plan, resolution, downloaded_file)
    bundle_path = _json_write(exec_dir / "local_apply_bundle.json", bundle)
    js_path = build_library_ops_apply_script(bundle_path, exec_dir / "local_apply_bundle.js", dry_run=dry_run_js)
    md_path = build_library_ops_instructions(bundle_path, js_path, exec_dir / "RUN_IN_ZOTERO.md")

    auto_apply_ok = None
    auto_apply_message = ""
    if auto_apply_zotero and js_path.exists():
        auto_res = auto_apply_js_in_zotero(js_path)
        auto_apply_ok = auto_res.ok
        auto_apply_message = auto_res.message
        if auto_res.ok:
            report_ok, report_message = _wait_for_apply_report(exec_dir / "local_apply_report.json")
            auto_apply_ok = report_ok
            auto_apply_message = f"{auto_apply_message} {report_message}"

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
    if not downloaded_file and plan.get("plan_type") in {"fulltext_fetch", "fulltext_resolve", "ingest_candidate"} and plan.get("doi") and not failure_reason and (resolution or {}).get("recommended_route") != "zotero_existing_attachment":
        failure_reason = "no_downloaded_file"
    content_type = str(browser_result.get("content_type") or "")
    if not content_type:
        chosen = (resolution or {}).get("chosen_candidate") or {}
        content_type = str(chosen.get("content_type") or "")
    sha256 = (pdf_validation.sha256 if pdf_validation else None) or str(browser_result.get("sha256") or "") or _download_sha256(resolution, downloaded_file)
    file_header = pdf_validation.file_header if pdf_validation else _file_header(downloaded_file)
    file_size = (pdf_validation.file_size if pdf_validation else None) or (downloaded_file.stat().st_size if downloaded_file and downloaded_file.exists() else None)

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
        "download_ok": bool(downloaded_file and downloaded_file.exists()),
        "pdf_valid": pdf_valid,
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
            else ("Auto-apply triggered inside Zotero 7." if auto_apply_zotero else "Open Zotero 7 -> Tools -> Developer -> Run JavaScript, and execute local_apply_bundle.js")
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
            try:
                archived = archive_plan(claimed, "failed", root=root)
            except Exception:
                archived = claimed
            _status_write(archived, {
                "schema_version": "reviewflow.library_ops_consumer_status.v1",
                "status": "failed",
                "time": _utcnow(),
                "plan_id": plan_id,
                "error": str(exc),
            })
            exec_dir = _execution_dir(plan_id, root=root)
            _json_write(exec_dir / "execution_error.json", {"plan": str(archived), "error": str(exc), "time": _utcnow()})
            results.append(ConsumerResult(
                plan_id=plan_id,
                status="failed",
                plan_path=claimed,
                archived_plan=archived,
                execution_dir=exec_dir,
                report_json=exec_dir / "execution_error.json",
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
