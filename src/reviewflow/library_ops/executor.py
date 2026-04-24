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
from reviewflow.fulltext import download_via_browser, normalize_doi, resolve_fulltext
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


def _candidate_is_pdf(candidate: dict[str, Any]) -> bool:
    url_l = str(candidate.get("url") or "").lower()
    ctype = str(candidate.get("content_type") or "").lower()
    kind = str(candidate.get("kind") or "").lower()
    return ("pdf" in ctype) or kind.endswith("pdf") or url_l.endswith(".pdf") or ".pdf?" in url_l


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
    return {
        "marker": marker,
        "html": "\n".join(lines),
    }


def _build_plan_note(plan: dict[str, Any]) -> dict[str, Any] | None:
    note = str(plan.get("note") or "").strip()
    if not note:
        return None
    marker = f"reviewflow:library_ops:{plan.get('plan_id')}"
    if note.lstrip().startswith("<"):
        body = note
    else:
        body = "<p>" + html.escape(note).replace("\n", "<br/>") + "</p>"
    return {
        "marker": marker,
        "html": "\n".join([
            "<p><b>ReviewFlow library ops</b></p>",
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


def resolve_doi_and_stage(
    doi: str,
    *,
    title: str = "",
    publisher_hint: str = "",
    download_dir: str | Path,
    browser_profile_dir: str | Path | None = None,
    prefer_browser: bool = False,
    allow_browser_fallback: bool = True,
) -> tuple[dict[str, Any], Path | None, Path | None]:
    resolution = resolve_fulltext(doi, title=title, publisher_hint=publisher_hint)
    out_dir = Path(download_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    downloaded: Path | None = None
    text_path: Path | None = None
    route = resolution.get("recommended_route")

    if route == "zotero_existing_attachment":
        return resolution, None, None

    attempts: list[dict[str, str]] = []
    ordered_candidates = [
        c for c in sort_download_candidates(resolution.get("candidates") or [], preferred_kind="pdf")
        if _candidate_is_pdf(c)
    ]

    if ordered_candidates and not prefer_browser:
        last_error: Exception | None = None
        for candidate in ordered_candidates:
            try:
                dl = download_candidate(candidate, out_dir, doi=doi, title=title)
                downloaded = Path(dl["path"]).resolve()
                resolution["chosen_candidate"] = candidate
                break
            except Exception as exc:
                last_error = exc
                attempts.append({
                    "url": str(candidate.get("url") or ""),
                    "source": str(candidate.get("source") or ""),
                    "kind": str(candidate.get("kind") or ""),
                    "error": str(exc),
                })
        if downloaded is None and route not in {"institutional_browser", "landing_page_browser"} and last_error is not None:
            raise last_error

    if downloaded is None:
        if not allow_browser_fallback:
            raise RuntimeError(f"browser_fallback_not_allowed:{resolution.get('recommended_route') or 'unknown'}")
        landing_url = resolution.get("landing_url") or f"https://doi.org/{normalize_doi(doi)}"
        info = download_via_browser(
            landing_url,
            out_dir,
            doi=doi,
            browser_profile_dir=browser_profile_dir or os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR"),
            browser_channel=os.environ.get("REVIEWFLOW_BROWSER_CHANNEL", "chrome"),
            headless=False,
        )
        p = info.get("path")
        downloaded = Path(p).resolve() if p else None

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

    if downloaded_file and downloaded_file.suffix.lower() == ".pdf":
        operations.append({
            "action": "attach_pdf",
            "item_key": item_key,
            "doi": doi,
            "title": title,
            "file_path": str(downloaded_file),
            "title_override": downloaded_file.name,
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
    prefer_browser: bool = False,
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

    if plan.get("plan_type") in {"fulltext_fetch", "fulltext_resolve", "ingest_candidate"} and plan.get("doi"):
        resolution, downloaded_file, text_path = resolve_doi_and_stage(
            plan.get("doi") or "",
            title=plan.get("title") or "",
            publisher_hint=plan.get("publisher_hint") or "",
            download_dir=download_dir,
            browser_profile_dir=browser_profile_dir,
            prefer_browser=prefer_browser,
            allow_browser_fallback=allow_browser_fallback,
        )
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

    report = {
        "schema_version": "reviewflow.library_ops_report.v1",
        "executed_at": _utcnow(),
        "plan_path": str(Path(plan_path).expanduser().resolve()),
        "plan_id": plan_id,
        "plan_type": plan.get("plan_type"),
        "execution_dir": str(exec_dir),
        "downloaded_file": str(downloaded_file) if downloaded_file else "",
        "text_excerpt_path": str(text_path) if text_path else "",
        "bundle_json": str(bundle_path),
        "apply_js": str(js_path),
        "apply_instructions": str(md_path),
        "recommended_next_step": ("Auto-apply triggered inside Zotero 7." if auto_apply_zotero else "Open Zotero 7 -> Tools -> Developer -> Run JavaScript, and execute local_apply_bundle.js"),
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
    prefer_browser: bool = False,
    auto_apply_zotero: bool = False,
) -> list[ExecutionArtifacts]:
    out: list[ExecutionArtifacts] = []
    for plan in list_plans(root=root, plan_type=plan_type)[: max(1, limit)]:
        try:
            out.append(execute_plan(plan, root=root, browser_profile_dir=browser_profile_dir, prefer_browser=prefer_browser, auto_apply_zotero=auto_apply_zotero))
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
    prefer_browser: bool = False,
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
                prefer_browser=prefer_browser,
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
    prefer_browser: bool = False,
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
            prefer_browser=prefer_browser,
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
