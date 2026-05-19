from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path
from typing import Any

from reviewflow.connectors.zotero_fulltext import fetch_item_context, format_zotero_item, search_items
from reviewflow.elsevier.client import ElsevierClient, ElsevierConfigError
from reviewflow.fulltext import resolve_fulltext
from reviewflow.fulltext.browser_downloader import (
    browser_session_open_doi as open_session_doi,
    browser_session_open_logins as open_session_logins,
    browser_session_status,
    default_browser_cdp_port,
    default_browser_cdp_url,
    ensure_browser_session,
    open_debug_browser,
    open_publisher_login,
)
from reviewflow.library_ops.executor import apply_existing_execution, execute_plan
from reviewflow.library_ops.queue import create_plan, list_plans, load_plan, queue_root, executions_dir, plans_dir
from reviewflow.step07.section_pack import section_slug
from reviewflow.step07.stage4_introduction import (
    prepare_stage4_introduction_inputs,
    queue_stage4_introduction_reviews,
    select_stage4_introduction_exemplars,
)
from reviewflow.step07.stage4_conclusion import (
    collect_stage4_conclusion_review_candidates,
    prepare_stage4_conclusion_inputs,
    queue_stage4_conclusion_reviews,
    select_stage4_conclusion_exemplars,
)
from reviewflow.step07.stage4_mcp_io import (
    append_stage4_action_log,
    append_stage4_audit_row,
    append_stage4_zotero_writeback_plan,
    upsert_stage4_audit_row,
    write_stage4_audit_markdown,
    mark_stage4_fulltext_used,
    mark_stage4_supplement_manually_synced,
    request_stage4_fulltext_for_draft,
    accept_stage4_supplement_for_draft,
    get_stage4_workspace,
    get_stage4_queue_summary,
    list_stage4_sections,
    read_stage4_context,
    read_stage4_file,
    read_stage4_paragraph,
    refresh_stage4_section_progress,
    stage4_root,
    stage4_status_summary,
    write_stage4_output,
    write_stage4_paragraph,
)
from reviewflow.zotero.index import (
    batch_fetch as zotero_index_batch_fetch,
    count_by_tag as zotero_index_count_by_tag,
    index_status as zotero_index_status_payload,
    items_by_tag as zotero_index_items_by_tag,
    rebuild_index as zotero_index_rebuild,
    tag_summary as zotero_index_tag_summary,
)


def _elsevier_available() -> bool:
    return bool(os.environ.get("ELSEVIER_API_KEY") or os.environ.get("X_ELS_APIKEY"))


def _queue_root_arg() -> str | None:
    return os.environ.get("REVIEWFLOW_PLAN_QUEUE_DIR") or None


def _default_target_collection() -> str:
    return (os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or "").strip()


def _client_or_none() -> ElsevierClient | None:
    if not _elsevier_available():
        return None
    try:
        return ElsevierClient()
    except ElsevierConfigError:
        return None


def _zotero_result(item: dict[str, Any]) -> dict[str, Any]:
    meta = format_zotero_item(item)
    title = meta.get("title") or meta.get("zotero_key")
    abstract = meta.get("abstract") or ""
    return {
        "id": f"zotero:{meta.get('zotero_key')}",
        "title": title,
        "url": meta.get("url"),
        "text": "\n".join(
            x
            for x in [
                "Source: Local Zotero",
                f"Title: {title}",
                f"Authors: {meta.get('authors')}",
                f"Year: {meta.get('year')}",
                f"Publication: {meta.get('publication')}",
                f"DOI: {meta.get('doi')}",
                f"Tags: {', '.join(meta.get('tags') or [])}",
                f"Collections: {', '.join(meta.get('collections') or [])}",
                f"Abstract: {abstract}",
            ]
            if x and not x.endswith(": ")
        ),
        "metadata": meta,
    }


def _elsevier_result(item: dict[str, Any]) -> dict[str, Any]:
    source = item.get("source") or "elsevier"
    doi = item.get("doi") or ""
    eid = item.get("eid") or ""
    pii = item.get("pii") or ""
    if doi:
        rid = f"{source}:doi:{doi}"
        url = "https://doi.org/" + doi
    elif eid:
        rid = f"{source}:eid:{eid}"
        url = ""
    elif pii:
        rid = f"{source}:pii:{pii}"
        url = ""
    else:
        rid = f"{source}:title:{(item.get('title') or '')[:80]}"
        url = ""
    return {
        "id": rid,
        "title": item.get("title") or rid,
        "url": url,
        "text": "\n".join(
            x
            for x in [
                f"Source: {source}",
                f"Title: {item.get('title')}",
                f"Authors: {item.get('authors')}",
                f"Year: {item.get('year')}",
                f"Publication: {item.get('publication')}",
                f"DOI: {doi}",
                f"EID: {eid}",
                f"PII: {pii}",
                f"Cited by: {item.get('citedby_count')}",
                f"Document type: {item.get('document_type')}",
            ]
            if x and not x.endswith(": ")
        ),
        "metadata": item,
    }


def _queue_summary(limit: int = 20, plan_type: str | None = None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in list_plans(root=_queue_root_arg(), plan_type=plan_type)[: max(1, limit)]:
        try:
            plan = load_plan(path)
        except Exception as exc:
            rows.append({"path": str(path), "status": "invalid", "error": str(exc)})
            continue
        exec_dir = executions_dir(_queue_root_arg()) / str(plan.get("plan_id") or path.stem)
        report = exec_dir / "execution_report.json"
        rows.append(
            {
                "plan_id": plan.get("plan_id"),
                "plan_type": plan.get("plan_type"),
                "created_at": plan.get("created_at"),
                "doi": plan.get("doi") or "",
                "title": plan.get("title") or "",
                "item_key": plan.get("item_key") or "",
                "plan_path": str(path),
                "executed": report.exists(),
                "execution_dir": str(exec_dir) if exec_dir.exists() else "",
            }
        )
    return rows


def _bounded_int(value: Any, *, default: int, lower: int, upper: int) -> int:
    try:
        number = int(value or default)
    except (TypeError, ValueError):
        number = default
    return max(lower, min(number, upper))


def _mcp_ok(payload: Any) -> Any:
    if isinstance(payload, dict) and "ok" not in payload:
        return {"ok": True, **payload}
    return payload


def _safe_stage4_sections_for_error(limit: int = 30) -> list[dict[str, Any]]:
    try:
        return list_stage4_sections()[:limit]
    except Exception as exc:
        return [{"error_type": type(exc).__name__, "error": str(exc)}]


def _stage4_error_payload(tool: str, exc: Exception, *, section: str = "") -> dict[str, Any]:
    status = stage4_status_summary()
    root = stage4_root()
    requested = (section or "").strip()
    payload: dict[str, Any] = {
        "ok": False,
        "tool": tool,
        "error_type": type(exc).__name__,
        "error": str(exc),
        "stage4": status,
        "available_sections": _safe_stage4_sections_for_error(),
        "next_steps": [
            "Check status().stage4_workspace.stage4_root and stage4_root_exists.",
            "Call stage4_list_sections() and pass exactly the returned section value, such as section=\"2.1\".",
            "If stage4_root_exists is false, verify the macOS app's 章节初稿根目录 and restart the MCP server; terminal users can set REVIEWFLOW_STAGE4_ROOT directly.",
            "If a section workspace is missing, generate it first with reviewflow-step07 make-stage4-workspace.",
        ],
    }
    if requested:
        payload["requested_section"] = requested
        payload["expected_workspace"] = str((root / section_slug(requested)).resolve())
    return payload


def _stage4_call(tool: str, func, *args: Any, section: str = "", **kwargs: Any) -> Any:
    try:
        return _mcp_ok(func(*args, **kwargs))
    except Exception as exc:
        return _stage4_error_payload(tool, exc, section=section)


def create_server(profile: str = "local"):
    try:
        from fastmcp import FastMCP
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("fastmcp is required. Install with: pip install -r requirements-mcp.txt") from exc

    mcp = FastMCP(
        name="ReviewFlow Research MCP",
        instructions=(
            "ReviewFlow research connector. It can search/fetch the user's local Zotero 7 library, "
            "use a local SQLite metadata index for precise Zotero tag/collection/itemType statistics, "
            "optionally extract local PDF text only when explicitly requested, and query Elsevier Scopus/ScienceDirect APIs when configured. "
            "It also exposes restricted Stage4 section-workspace tools that can read/write only whitelisted files under REVIEWFLOW_STAGE4_ROOT. "
            "Public profile tools only propose local library-ops plans. Local profile tools may execute plans, open the local browser, and trigger Zotero writeback on the user's machine."
        ),
    )

    @mcp.tool()
    async def status() -> dict[str, Any]:
        """Check whether Zotero Local API, Elsevier credentials, and library-ops queue appear available."""
        out: dict[str, Any] = {
            "profile": profile,
            "zotero_local_api": "unknown",
            "elsevier_api_key": bool(_elsevier_available()),
            "elsevier_insttoken": bool(os.environ.get("ELSEVIER_INSTTOKEN") or os.environ.get("X_ELS_INSTTOKEN")),
            "queue_root": str(queue_root(_queue_root_arg())),
            "stage4_workspace": stage4_status_summary(),
            "zotero_index": zotero_index_status_payload(),
            "browser_profile_dir": os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR", ""),
            "default_target_collection": _default_target_collection(),
            "unpaywall_email": bool(os.environ.get("UNPAYWALL_EMAIL") or os.environ.get("REVIEWFLOW_CONTACT_EMAIL") or os.environ.get("CONTACT_EMAIL")),
        }
        try:
            items = search_items("a", limit=1)
            out["zotero_local_api"] = "ok"
            out["zotero_sample_count"] = len(items)
        except Exception as exc:
            out["zotero_local_api"] = f"not_available: {exc}"
        return out

    @mcp.tool()
    async def search(query: str, limit: int = 10, sources: str = "zotero") -> dict[str, Any]:
        """Search research sources. sources can be zotero, scopus, sciencedirect, or all."""
        lim = max(1, min(int(limit or 10), 50))
        srcs = {s.strip().lower() for s in (sources or "zotero").split(",") if s.strip()}
        if "all" in srcs:
            srcs = {"zotero", "scopus", "sciencedirect"}
        results: list[dict[str, Any]] = []
        if "zotero" in srcs:
            try:
                results.extend(_zotero_result(i) for i in search_items(query, limit=lim))
            except Exception as exc:
                results.append({"id": "error:zotero", "title": "Zotero search error", "text": str(exc), "metadata": {"error": str(exc)}})
        client = _client_or_none()
        if client and "scopus" in srcs:
            try:
                res = client.scopus_search(query, count=lim)
                results.extend(_elsevier_result(i) for i in res.get("entries", []))
            except Exception as exc:
                results.append({"id": "error:scopus", "title": "Scopus search error", "text": str(exc), "metadata": {"error": str(exc)}})
        if client and "sciencedirect" in srcs:
            try:
                res = client.sciencedirect_search(query, count=lim)
                results.extend(_elsevier_result(i) for i in res.get("entries", []))
            except Exception as exc:
                results.append({"id": "error:sciencedirect", "title": "ScienceDirect search error", "text": str(exc), "metadata": {"error": str(exc)}})
        if not client and ({"scopus", "sciencedirect"} & srcs):
            results.append({"id": "error:elsevier-not-configured", "title": "Elsevier not configured", "text": "Set ELSEVIER_API_KEY and optionally ELSEVIER_INSTTOKEN on the machine running the MCP server.", "metadata": {}})
        return {"results": results[: lim * max(1, len(srcs))]}

    @mcp.tool()
    async def fetch(id: str, include_pdf_text: bool = False, max_chars: int = 40000) -> dict[str, Any]:
        """Fetch a record by id returned from search. Supports zotero:<key>, scopus:doi:<doi>, sciencedirect:doi:<doi>."""
        rid = (id or "").strip()
        if rid.startswith("zotero:"):
            key = rid.split(":", 1)[1]
            ctx = fetch_item_context(key, include_pdf_text=include_pdf_text, max_chars=max_chars)
            meta = ctx.get("metadata") or {}
            pdf_blocks = []
            for att in ctx.get("attachments", []):
                if att.get("pdf_text"):
                    pdf_blocks.append(f"Attachment {att.get('title')}:\n{att.get('pdf_text')}")
            text = "\n".join(
                x
                for x in [
                    "Source: Local Zotero",
                    f"Title: {meta.get('title')}",
                    f"Authors: {meta.get('authors')}",
                    f"Year: {meta.get('year')}",
                    f"Publication: {meta.get('publication')}",
                    f"DOI: {meta.get('doi')}",
                    f"Abstract: {meta.get('abstract')}",
                    "\nNotes:\n" + "\n".join(ctx.get("notes", [])) if ctx.get("notes") else "",
                    "\nPDF text snippets:\n" + "\n\n".join(pdf_blocks) if pdf_blocks else "",
                ]
                if x and not x.endswith(": ")
            )
            return {"id": rid, "title": meta.get("title") or key, "url": meta.get("url"), "text": text, "metadata": ctx}
        client = _client_or_none()
        if not client:
            raise ValueError("Elsevier is not configured. Set ELSEVIER_API_KEY and optionally ELSEVIER_INSTTOKEN.")
        parts = rid.split(":", 2)
        if len(parts) >= 3 and parts[1] == "doi":
            doi = parts[2]
            if parts[0] == "scopus":
                payload = client.scopus_abstract(doi, identifier_type="doi")
                return {"id": rid, "title": "Scopus abstract metadata", "text": str(payload)[:max_chars], "metadata": payload}
            payload = client.article_by_doi(doi, max_chars=max_chars)
            return {"id": rid, "title": f"ScienceDirect full text for DOI {doi}", "text": payload.get("text", ""), "metadata": payload}
        if len(parts) >= 3 and parts[1] == "eid":
            payload = client.scopus_abstract(parts[2], identifier_type="eid")
            return {"id": rid, "title": "Scopus abstract metadata", "text": str(payload)[:max_chars], "metadata": payload}
        if len(parts) >= 3 and parts[1] == "pii":
            payload = client.article_by_pii(parts[2], max_chars=max_chars)
            return {"id": rid, "title": f"ScienceDirect full text for PII {parts[2]}", "text": payload.get("text", ""), "metadata": payload}
        raise ValueError("Unsupported id format. Use id returned from search.")

    @mcp.tool()
    async def zotero_search(query: str, limit: int = 10) -> dict[str, Any]:
        """Keyword/full-library search in local Zotero. This may match titles, abstracts, notes, tags, and attachments, so it is NOT suitable for exact counts. Use zotero_count_by_tag for tag counts, zotero_items_by_tag for paginated tag lists, and zotero_batch_fetch for multi-item details."""
        return {"results": [_zotero_result(i) for i in search_items(query, limit=max(1, min(limit, 50)))]}

    @mcp.tool()
    async def zotero_fetch(key: str, include_pdf_text: bool = False, max_chars: int = 40000) -> dict[str, Any]:
        """Fetch a single local Zotero item by Zotero item key. Defaults to metadata/notes/attachment metadata only; include_pdf_text=true explicitly extracts local PDF text snippets. For multiple keys, use zotero_batch_fetch."""
        return await fetch(f"zotero:{key}", include_pdf_text=include_pdf_text, max_chars=max_chars)

    @mcp.tool()
    async def zotero_count_by_tag(
        tag: str,
        also_tags: list[str] | None = None,
        collection: str = "",
        include_item_types: list[str] | None = None,
        exclude_item_types: list[str] | None = None,
        dedupe_by: str = "zotero_key",
        include_breakdown: bool = True,
    ) -> dict[str, Any]:
        """Exact count of Zotero literature items carrying one or more exact tags. Uses the local SQLite metadata index, excludes note/attachment by default, supports collection filter, and always returns total."""
        return zotero_index_count_by_tag(
            tag=tag,
            also_tags=also_tags or [],
            collection=collection or "",
            include_item_types=include_item_types,
            exclude_item_types=exclude_item_types,
            dedupe_by=dedupe_by or "zotero_key",
            include_breakdown=include_breakdown,
        )

    @mcp.tool()
    async def zotero_items_by_tag(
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
    ) -> dict[str, Any]:
        """Exact paginated list of Zotero literature items carrying one or more exact tags. Returns total, returned, limit, offset, next_offset and has_more; excludes note/attachment by default."""
        return zotero_index_items_by_tag(
            tag=tag,
            also_tags=also_tags or [],
            collection=collection or "",
            limit=limit,
            offset=offset,
            include_item_types=include_item_types,
            exclude_item_types=exclude_item_types,
            fields=fields,
            sort=sort or "year_desc",
            dedupe_by=dedupe_by or "zotero_key",
        )

    @mcp.tool()
    async def zotero_tag_summary(
        collection: str = "",
        tag_prefixes: list[str] | None = None,
        exclude_item_types: list[str] | None = None,
        include_item_types: list[str] | None = None,
        min_count: int = 1,
        sort: str = "count_desc",
    ) -> dict[str, Any]:
        """Return exact Zotero tag counts from the local metadata index, optionally filtered by collection, tag prefixes, and itemType."""
        return zotero_index_tag_summary(
            collection=collection or "",
            tag_prefixes=tag_prefixes,
            exclude_item_types=exclude_item_types,
            include_item_types=include_item_types,
            min_count=min_count,
            sort=sort or "count_desc",
        )

    @mcp.tool()
    async def zotero_batch_fetch(
        keys: list[str],
        include_notes: bool = False,
        include_attachments: bool = False,
        include_pdf_text: bool = False,
        max_pdf_chars_per_item: int = 0,
        fields: list[str] | None = None,
    ) -> dict[str, Any]:
        """Fetch metadata/details for multiple Zotero keys in one call. Defaults to metadata only. Notes and attachment metadata are optional. PDF text is read only when include_pdf_text=true."""
        return zotero_index_batch_fetch(
            keys=keys or [],
            include_notes=include_notes,
            include_attachments=include_attachments,
            include_pdf_text=include_pdf_text,
            max_pdf_chars_per_item=max_pdf_chars_per_item,
            fields=fields,
        )

    @mcp.tool()
    async def zotero_rebuild_index(
        source: str = "auto",
        collection: str = "",
        include_notes: bool = True,
        include_attachments: bool = True,
        include_pdf_text: bool = False,
        force: bool = False,
    ) -> dict[str, Any]:
        """Rebuild the local SQLite Zotero metadata index from Zotero Web API or Local API. It stores metadata, tags, collections, note metadata/text and attachment metadata; it does not index PDF body text."""
        return zotero_index_rebuild(
            source=source or "auto",
            collection=collection or "",
            include_notes=include_notes,
            include_attachments=include_attachments,
            include_pdf_text=include_pdf_text,
            force=force,
        )

    @mcp.tool()
    async def zotero_index_status() -> dict[str, Any]:
        """Return current local Zotero metadata index status: path, updated_at, source, item/note/attachment/tag/collection counts."""
        return zotero_index_status_payload()

    @mcp.tool()
    async def scopus_search(query: str, limit: int = 25, start: int = 0) -> dict[str, Any]:
        """Search Scopus through Elsevier APIs. Requires ELSEVIER_API_KEY and institutional entitlement."""
        client = _client_or_none()
        if not client:
            raise ValueError("Elsevier is not configured. Set ELSEVIER_API_KEY and optionally ELSEVIER_INSTTOKEN.")
        res = client.scopus_search(query, count=max(1, min(limit, 200)), start=start)
        return {"results": [_elsevier_result(i) for i in res.get("entries", [])], "total_results": res.get("total_results")}

    @mcp.tool()
    async def sciencedirect_search(query: str, limit: int = 25, start: int = 0) -> dict[str, Any]:
        """Search ScienceDirect through Elsevier APIs. Requires ELSEVIER_API_KEY and entitlement."""
        client = _client_or_none()
        if not client:
            raise ValueError("Elsevier is not configured. Set ELSEVIER_API_KEY and optionally ELSEVIER_INSTTOKEN.")
        res = client.sciencedirect_search(query, count=max(1, min(limit, 200)), start=start)
        return {"results": [_elsevier_result(i) for i in res.get("entries", [])], "total_results": res.get("total_results")}

    @mcp.tool()
    async def sciencedirect_fulltext_by_doi(doi: str, max_chars: int = 60000) -> dict[str, Any]:
        """Retrieve ScienceDirect article full text by DOI, subject to institutional entitlements."""
        client = _client_or_none()
        if not client:
            raise ValueError("Elsevier is not configured. Set ELSEVIER_API_KEY and optionally ELSEVIER_INSTTOKEN.")
        payload = client.article_by_doi(doi, max_chars=max_chars)
        return {"id": f"sciencedirect:doi:{doi}", "title": f"ScienceDirect full text for {doi}", "text": payload.get("text", ""), "metadata": payload}

    @mcp.tool()
    async def find_supplemental_papers(query: str, existing_dois_csv: str = "", max_results: int = 30) -> dict[str, Any]:
        """Find supplemental papers from Scopus and ScienceDirect, excluding known DOI strings supplied as comma-separated text."""
        client = _client_or_none()
        if not client:
            raise ValueError("Elsevier is not configured. Set ELSEVIER_API_KEY and optionally ELSEVIER_INSTTOKEN.")
        existing = [x.strip() for x in existing_dois_csv.split(",") if x.strip()]
        return client.supplement_candidates(query, existing_dois=existing, max_results=max_results)

    @mcp.tool()
    async def resolve_fulltext_path(doi: str, title: str = "", publisher_hint: str = "", create_fetch_plan: bool = True) -> dict[str, Any]:
        """Resolve the best local full-text route for a DOI and optionally create a local queue plan."""
        resolution = resolve_fulltext(doi, title=title, publisher_hint=publisher_hint)
        out = {"resolution": resolution}
        if create_fetch_plan:
            plan = create_plan(
                "fulltext_fetch",
                {
                    "item_key": ((resolution.get("local_match") or {}).get("zotero_key") or ""),
                    "doi": resolution.get("doi") or doi,
                    "title": title or resolution.get("title") or "",
                    "publisher_hint": publisher_hint or resolution.get("publisher") or "",
                    "browser_fallback": True,
                    "landing_url": resolution.get("browser_landing_url") or resolution.get("landing_url") or "",
                    "candidate_urls": resolution.get("browser_candidate_urls") or [],
                    "resolution_snapshot": resolution,
                },
                source="mcp",
                profile=profile,
                root=_queue_root_arg(),
            )
            out["plan_id"] = plan.stem
            out["plan_path"] = str(plan)
        return out

    @mcp.tool()
    async def propose_ingest_candidate(title: str, doi: str = "", metadata_json: str = "{}", target_collection: str = "", target_tags_csv: str = "") -> dict[str, Any]:
        """Create a local queue plan to add a new candidate paper to Zotero."""
        try:
            metadata = json.loads(metadata_json or "{}") if metadata_json else {}
        except json.JSONDecodeError:
            metadata = {"raw_metadata": metadata_json}
        path = create_plan(
            "ingest_candidate",
            {
                "title": title,
                "doi": doi,
                "metadata": metadata,
                "target_collection": target_collection or _default_target_collection(),
                "target_tags": [x.strip() for x in target_tags_csv.split(",") if x.strip()],
                "browser_fallback": True,
            },
            source="mcp",
            profile=profile,
            root=_queue_root_arg(),
        )
        return {"status": "proposed", "plan_id": path.stem, "path": str(path)}

    @mcp.tool()
    async def propose_tag_update(item_key: str, add_tags_csv: str = "", note: str = "", target_collection: str = "") -> dict[str, Any]:
        """Create a local queue plan to add tags or notes to a Zotero item."""
        path = create_plan(
            "tag_update",
            {
                "item_key": item_key,
                "add_tags": [x.strip() for x in add_tags_csv.split(",") if x.strip()],
                "target_collection": target_collection or _default_target_collection(),
                "note": note,
            },
            source="mcp",
            profile=profile,
            root=_queue_root_arg(),
        )
        return {"status": "proposed", "plan_id": path.stem, "path": str(path)}

    @mcp.tool()
    async def propose_fulltext_fetch(item_key: str, doi: str, title: str = "", publisher_hint: str = "", target_tags_csv: str = "", target_collection: str = "") -> dict[str, Any]:
        """Create a local queue plan to fetch full text and attach it to an existing or future Zotero item."""
        resolution = resolve_fulltext(doi, title=title, publisher_hint=publisher_hint)
        path = create_plan(
            "fulltext_fetch",
            {
                "item_key": item_key or ((resolution.get("local_match") or {}).get("zotero_key") or ""),
                "doi": resolution.get("doi") or doi,
                "title": title or resolution.get("title") or "",
                "publisher_hint": publisher_hint or resolution.get("publisher") or "",
                "target_collection": target_collection or _default_target_collection(),
                "target_tags": [x.strip() for x in target_tags_csv.split(",") if x.strip()],
                "browser_fallback": True,
                "landing_url": resolution.get("browser_landing_url") or resolution.get("landing_url") or "",
                "candidate_urls": resolution.get("browser_candidate_urls") or [],
                "resolution_snapshot": resolution,
            },
            source="mcp",
            profile=profile,
            root=_queue_root_arg(),
        )
        return {"status": "proposed", "plan_id": path.stem, "path": str(path), "recommended_route": resolution.get("recommended_route")}

    @mcp.tool()
    async def list_library_ops_queue(limit: int = 20, plan_type: str = "") -> dict[str, Any]:
        """List the most recent local library-ops queue plans so remote AI can inspect pending work."""
        return {"results": _queue_summary(limit=max(1, limit), plan_type=plan_type or None)}

    @mcp.tool()
    async def fetch_library_ops_plan(plan_id: str) -> dict[str, Any]:
        """Fetch one queued local library-ops plan by its plan_id."""
        pid = (plan_id or "").strip()
        if not pid:
            raise ValueError("plan_id is required")
        path = plans_dir(_queue_root_arg()) / f"{pid}.json"
        if not path.exists():
            raise FileNotFoundError(f"No plan found: {pid}")
        return load_plan(path)

    @mcp.tool()
    async def get_library_ops_plan(plan_id: str) -> dict[str, Any]:
        """Alias for fetch_library_ops_plan, kept for ChatGPT connector naming."""
        return await fetch_library_ops_plan(plan_id)

    @mcp.tool()
    async def stage4_list_sections() -> dict[str, Any]:
        """List Stage4 section workspaces under the app-synced/REVIEWFLOW_STAGE4_ROOT Stage4 root."""
        return _mcp_ok({"stage4": stage4_status_summary(), "sections": _safe_stage4_sections_for_error(limit=200)})

    @mcp.tool()
    async def stage4_get_workspace(section: str) -> dict[str, Any]:
        """Get manifest, progress, allowed file keys, and safe write policy for one Stage4 section workspace."""
        return _stage4_call("stage4_get_workspace", get_stage4_workspace, section, section=section)

    @mcp.tool()
    async def stage4_prepare_introduction_inputs(
        section: str,
        scopus_query: str = "",
        max_reviews: int = 80,
        body_root: str = "",
        target_collection: str = "",
        fetch_exemplar_fulltext: bool = True,
    ) -> dict[str, Any]:
        """Prepare introduction online-pack inputs: merged full library, Scopus top reviews, exemplar introductions, and merged body."""
        try:
            sec_dir = stage4_root() / section_slug(section)
            result = prepare_stage4_introduction_inputs(
                sec_dir,
                scopus_query=scopus_query,
                max_reviews=max_reviews,
                body_root=body_root or None,
                target_collection=target_collection or "",
                fetch_exemplar_fulltext=fetch_exemplar_fulltext,
            )
            return _mcp_ok(
                {
                    "section": section,
                    "workspace": str(result.workspace),
                    "query": result.query,
                    "review_count": result.review_count,
                    "combined_library_csv": str(result.combined_library_csv),
                    "combined_library_md": str(result.combined_library_md),
                    "combined_library_context_files": [str(p) for p in result.combined_library_context_files],
                    "review_library_csv": str(result.review_library_csv),
                    "merged_body_file": str(result.merged_body_file),
                    "exemplar_files": [str(p) for p in result.exemplar_files],
                    "library_ops_plan_ids": result.library_ops_plan_ids,
                    "summary_file": str(result.summary_file),
                }
            )
        except Exception as exc:
            return _stage4_error_payload("stage4_prepare_introduction_inputs", exc, section=section)

    @mcp.tool()
    async def stage4_prepare_conclusion_inputs(
        section: str,
        body_root: str = "",
        exemplar_dir: str = "",
        prefer_stage5: bool = True,
        fetch_exemplar_fulltext: bool = True,
    ) -> dict[str, Any]:
        """Prepare conclusion/outlook online-pack inputs: merged body draft and exemplar conclusion/outlook files."""
        try:
            sec_dir = stage4_root() / section_slug(section)
            result = prepare_stage4_conclusion_inputs(
                sec_dir,
                body_root=body_root or None,
                exemplar_dir=exemplar_dir or None,
                prefer_stage5=prefer_stage5,
                fetch_exemplar_fulltext=fetch_exemplar_fulltext,
            )
            return _mcp_ok(
                {
                    "section": section,
                    "workspace": str(result.workspace),
                    "body_section_count": result.body_section_count,
                    "merged_body_file": str(result.merged_body_file),
                    "body_source_index_csv": str(result.body_source_index_csv),
                    "body_source_index_jsonl": str(result.body_source_index_jsonl),
                    "exemplar_dir": str(result.exemplar_dir),
                    "exemplar_files": [str(p) for p in result.exemplar_files],
                    "summary_file": str(result.summary_file),
                    "policy": "Conclusion/outlook claims must be grounded in merged body sections; new unsupported facts become local TODOs.",
                }
            )
        except Exception as exc:
            return _stage4_error_payload("stage4_prepare_conclusion_inputs", exc, section=section)

    @mcp.tool()
    async def stage4_collect_conclusion_reviews(
        section: str,
        zotero_query: str = "",
        max_reviews: int = 80,
        collection: str = "",
        index_path: str = "",
    ) -> dict[str, Any]:
        """Collect existing Zotero review candidates for conclusion/outlook exemplars; creates no Zotero ingest plans."""
        try:
            sec_dir = stage4_root() / section_slug(section)
            result = collect_stage4_conclusion_review_candidates(
                sec_dir,
                zotero_query=zotero_query,
                max_reviews=max_reviews,
                collection=collection or "",
                index_path=index_path or None,
            )
            return _mcp_ok(
                {
                    "section": section,
                    "workspace": str(result.workspace),
                    "query": result.query,
                    "review_count": result.review_count,
                    "review_library_csv": str(result.review_library_csv),
                    "review_library_jsonl": str(result.review_library_jsonl),
                    "review_library_md": str(result.review_library_md),
                    "library_ops_plan_ids": [],
                    "summary_file": str(result.summary_file),
                    "zotero_sync_policy": "existing_zotero_items_only_no_new_ingest",
                    "next_app_action": "Select exactly two exemplars with stage4_select_conclusion_exemplars, then run stage4_prepare_conclusion_inputs and validate exemplar files.",
                }
            )
        except Exception as exc:
            return _stage4_error_payload("stage4_collect_conclusion_reviews", exc, section=section)

    @mcp.tool()
    async def stage4_queue_conclusion_reviews(
        section: str,
        scopus_query: str = "",
        max_reviews: int = 80,
        target_collection: str = "",
    ) -> dict[str, Any]:
        """Search conclusion/outlook top reviews and queue Zotero/library-ops sync plans only; watcher performs actual Zotero sync."""
        try:
            sec_dir = stage4_root() / section_slug(section)
            result = queue_stage4_conclusion_reviews(
                sec_dir,
                scopus_query=scopus_query,
                max_reviews=max_reviews,
                target_collection=target_collection or "",
            )
            return _mcp_ok(
                {
                    "section": section,
                    "workspace": str(result.workspace),
                    "query": result.query,
                    "review_count": result.review_count,
                    "review_library_csv": str(result.review_library_csv),
                    "review_library_jsonl": str(result.review_library_jsonl),
                    "review_library_md": str(result.review_library_md),
                    "library_ops_plan_ids": result.library_ops_plan_ids,
                    "summary_file": str(result.summary_file),
                    "zotero_sync_policy": "queued_for_library_ops_watcher_only",
                    "next_app_action": "Let watcher auto-sync queued plans, then run stage4_prepare_conclusion_inputs and validate exemplar files.",
                }
            )
        except Exception as exc:
            return _stage4_error_payload("stage4_queue_conclusion_reviews", exc, section=section)

    @mcp.tool()
    async def stage4_select_conclusion_exemplars(
        section: str,
        selections_json: str = "",
        dois_csv: str = "",
        rationale: str = "",
        selector: str = "AI",
    ) -> dict[str, Any]:
        """Record exactly two AI-selected top-review articles whose conclusion/outlook sections should be extracted as exemplars."""
        try:
            sec_dir = stage4_root() / section_slug(section)
            result = select_stage4_conclusion_exemplars(
                sec_dir,
                selections_json=selections_json,
                dois_csv=dois_csv,
                rationale=rationale,
                selector=selector,
            )
            return _mcp_ok(
                {
                    "section": section,
                    "workspace": str(result.workspace),
                    "selected_count": result.selected_count,
                    "selection_file": str(result.selection_file),
                    "selected_exemplars": [
                        {
                            "ref_id": row.get("ref_id", ""),
                            "doi": row.get("doi", ""),
                            "title": row.get("title", ""),
                            "publication": row.get("publication", ""),
                            "year": row.get("year", ""),
                            "reason": row.get("exemplar_selection_reason", ""),
                            "narrative_function": row.get("exemplar_narrative_function", ""),
                        }
                        for row in result.selected_rows
                    ],
                    "next_app_action": "Run stage4_prepare_conclusion_inputs next; if exemplar files validate, proceed to the online input pack.",
                }
            )
        except Exception as exc:
            return _stage4_error_payload("stage4_select_conclusion_exemplars", exc, section=section)

    @mcp.tool()
    async def stage4_queue_introduction_reviews(
        section: str,
        scopus_query: str = "",
        max_reviews: int = 80,
        target_collection: str = "",
    ) -> dict[str, Any]:
        """Search introduction top reviews and queue Zotero/library-ops sync plans only; watcher performs actual Zotero sync."""
        try:
            sec_dir = stage4_root() / section_slug(section)
            result = queue_stage4_introduction_reviews(
                sec_dir,
                scopus_query=scopus_query,
                max_reviews=max_reviews,
                target_collection=target_collection or "",
            )
            return _mcp_ok(
                {
                    "section": section,
                    "workspace": str(result.workspace),
                    "query": result.query,
                    "review_count": result.review_count,
                    "review_library_csv": str(result.review_library_csv),
                    "review_library_jsonl": str(result.review_library_jsonl),
                    "review_library_md": str(result.review_library_md),
                    "library_ops_plan_ids": result.library_ops_plan_ids,
                    "summary_file": str(result.summary_file),
                    "zotero_sync_policy": "queued_for_library_ops_watcher_only",
                    "next_app_action": "Let watcher auto-sync queued plans, then click 准备引言材料 in the app.",
                }
            )
        except Exception as exc:
            return _stage4_error_payload("stage4_queue_introduction_reviews", exc, section=section)

    @mcp.tool()
    async def stage4_select_introduction_exemplars(
        section: str,
        selections_json: str = "",
        dois_csv: str = "",
        rationale: str = "",
        selector: str = "AI",
    ) -> dict[str, Any]:
        """Record exactly two AI-selected top-review articles whose Introduction sections should be extracted as exemplars."""
        try:
            sec_dir = stage4_root() / section_slug(section)
            result = select_stage4_introduction_exemplars(
                sec_dir,
                selections_json=selections_json,
                dois_csv=dois_csv,
                rationale=rationale,
                selector=selector,
            )
            return _mcp_ok(
                {
                    "section": section,
                    "workspace": str(result.workspace),
                    "selected_count": result.selected_count,
                    "selection_file": str(result.selection_file),
                    "selected_exemplars": [
                        {
                            "ref_id": row.get("ref_id", ""),
                            "doi": row.get("doi", ""),
                            "title": row.get("title", ""),
                            "publication": row.get("publication", ""),
                            "year": row.get("year", ""),
                            "reason": row.get("exemplar_selection_reason", ""),
                            "narrative_function": row.get("exemplar_narrative_function", ""),
                        }
                        for row in result.selected_rows
                    ],
                    "next_app_action": "After watcher sync, click 准备引言材料; the app will extract Introduction text from these two selected exemplars.",
                }
            )
        except Exception as exc:
            return _stage4_error_payload("stage4_select_introduction_exemplars", exc, section=section)

    @mcp.tool()
    async def stage4_get_queue_summary(section: str) -> dict[str, Any]:
        """Return evidence-gap, fulltext-request, supplemental-candidate and Zotero-writeback queue counts for one Stage4 section."""
        return _stage4_call("stage4_get_queue_summary", get_stage4_queue_summary, section, section=section)

    @mcp.tool()
    async def stage4_read_context(section: str, max_chars: int = 80000) -> dict[str, Any]:
        """Read the key Stage4 context for a section: manifest, seed context, outline context, existing DOI list, and current A/B outputs if present."""
        return _stage4_call(
            "stage4_read_context",
            read_stage4_context,
            section,
            section=section,
            max_chars=_bounded_int(max_chars, default=80000, lower=1000, upper=200000),
        )

    @mcp.tool()
    async def stage4_read_file(section: str, file_key: str, max_chars: int = 80000) -> dict[str, Any]:
        """Read a whitelisted file from one Stage4 section workspace by file_key, not arbitrary path."""
        return _stage4_call(
            "stage4_read_file",
            read_stage4_file,
            section,
            file_key,
            section=section,
            max_chars=_bounded_int(max_chars, default=80000, lower=1000, upper=200000),
        )

    @mcp.tool()
    async def stage4_read_paragraph(section: str, paragraph_id: str, max_chars: int = 80000) -> dict[str, Any]:
        """Read one paragraph draft from 03_outputs/09_paragraphs/Pxx.md inside a Stage4 section workspace."""
        return _stage4_call(
            "stage4_read_paragraph",
            read_stage4_paragraph,
            section,
            paragraph_id,
            section=section,
            max_chars=_bounded_int(max_chars, default=80000, lower=1000, upper=200000),
        )

    @mcp.tool()
    async def stage4_write_output(section: str, output_key: str, content: str, append: bool = False, author: str = "AI", auth_token: str = "") -> dict[str, Any]:
        """Write A/B/C Stage4 output to a whitelisted output file. output_key examples: A_literature_analysis, B_paragraph_outline, C_section_draft, C_completion_report. Creates a backup before overwrite."""
        return _stage4_call("stage4_write_output", write_stage4_output, section, output_key, content, section=section, append=append, author=author, auth_token=auth_token)

    @mcp.tool()
    async def stage4_write_paragraph(section: str, paragraph_id: str, content: str, append: bool = False, author: str = "AI", auth_token: str = "") -> dict[str, Any]:
        """Write one paragraph draft to 03_outputs/09_paragraphs/Pxx.md inside a Stage4 section workspace. Creates a backup before overwrite."""
        return _stage4_call("stage4_write_paragraph", write_stage4_paragraph, section, paragraph_id, content, section=section, append=append, author=author, auth_token=auth_token)

    @mcp.tool()
    async def stage4_append_audit_row(section: str, audit_key: str, row_json: str, auth_token: str = "") -> dict[str, Any]:
        """Append one JSON object row to a whitelisted Stage4 audit CSV: mcp_call_log, evidence_gap_register, supplement_candidate_register, fulltext_request_register, or online_todo_register."""
        return _stage4_call("stage4_append_audit_row", append_stage4_audit_row, section, audit_key, row_json, section=section, auth_token=auth_token)

    @mcp.tool()
    async def stage4_upsert_audit_row(section: str, audit_key: str, row_json: str, key_fields_csv: str = "", auth_token: str = "") -> dict[str, Any]:
        """Upsert one JSON row into a whitelisted Stage4 audit CSV. Prefer this in Step 8 when resolving online TODOs, evidence gaps, supplements, or fulltext rows so progress counts are updated instead of duplicated."""
        return _stage4_call("stage4_upsert_audit_row", upsert_stage4_audit_row, section, audit_key, row_json, section=section, key_fields_csv=key_fields_csv, auth_token=auth_token)

    @mcp.tool()
    async def stage4_write_audit_markdown(section: str, audit_key: str, content: str, append: bool = False, author: str = "AI", auth_token: str = "") -> dict[str, Any]:
        """Write a whitelisted Stage4 audit Markdown file through the remote MCP: local_ai_todo, step8_evidence_resolution_report, or human_review_checklist."""
        return _stage4_call("stage4_write_audit_markdown", write_stage4_audit_markdown, section, audit_key, content, section=section, append=append, author=author, auth_token=auth_token)

    @mcp.tool()
    async def stage4_append_action_log(section: str, phase: str, action: str, target: str = "", reason: str = "", output_file_or_plan_id: str = "", human_review: str = "pending", auth_token: str = "") -> dict[str, Any]:
        """Append one row to 05_audit/AI_ACTION_LOG.md for a Stage4 section workspace."""
        return _stage4_call(
            "stage4_append_action_log",
            append_stage4_action_log,
            section,
            section=section,
            phase=phase,
            action=action,
            target=target,
            reason=reason,
            output_file_or_plan_id=output_file_or_plan_id,
            human_review=human_review,
            auth_token=auth_token,
        )

    @mcp.tool()
    async def stage4_append_zotero_writeback_plan(section: str, payload_json: str, auth_token: str = "") -> dict[str, Any]:
        """Append one JSONL Zotero writeback plan to 06_zotero_writeback/zotero_stage4_writeback_plan.jsonl in a Stage4 section workspace."""
        return _stage4_call("stage4_append_zotero_writeback_plan", append_stage4_zotero_writeback_plan, section, payload_json, section=section, auth_token=auth_token)

    @mcp.tool()
    async def stage4_accept_supplement_for_draft(
        section: str,
        paragraph_id: str,
        title: str,
        doi: str = "",
        metadata_json: str = "{}",
        why_needed: str = "",
        support_claim: str = "",
        evidence_access: str = "abstract",
        mcp_query: str = "",
        source: str = "scopus",
        publication_type: str = "",
        study_type: str = "",
        research_article_priority: str = "",
        non_research_justification: str = "",
        relation_to_section: str = "",
        core_relevance: str = "",
        directness: str = "",
        fulltext_requirement: str = "",
        fulltext_reason: str = "",
        must_fetch_before_step9: str = "",
        recommended_local_action: str = "",
        target_collection: str = "",
        tags_csv: str = "",
        ai_section_note: str = "",
        confidence: str = "",
        human_review: str = "not_required_unless_flagged",
        auth_token: str = "",
    ) -> dict[str, Any]:
        """AI-only decision tool: adopt a supplemental paper for this Stage4 draft and queue automatic Zotero sync via library-ops watcher."""
        return _stage4_call(
            "stage4_accept_supplement_for_draft",
            accept_stage4_supplement_for_draft,
            section,
            section=section,
            paragraph_id=paragraph_id,
            title=title,
            doi=doi,
            metadata_json=metadata_json,
            why_needed=why_needed,
            support_claim=support_claim,
            evidence_access=evidence_access,
            mcp_query=mcp_query,
            source=source,
            publication_type=publication_type,
            study_type=study_type,
            research_article_priority=research_article_priority,
            non_research_justification=non_research_justification,
            relation_to_section=relation_to_section,
            core_relevance=core_relevance,
            directness=directness,
            fulltext_requirement=fulltext_requirement,
            fulltext_reason=fulltext_reason,
            must_fetch_before_step9=must_fetch_before_step9,
            recommended_local_action=recommended_local_action,
            target_collection=target_collection,
            tags_csv=tags_csv,
            ai_section_note=ai_section_note,
            confidence=confidence,
            human_review=human_review,
            auth_token=auth_token,
        )

    @mcp.tool()
    async def stage4_request_fulltext_for_draft(
        section: str,
        ref_or_doi: str,
        zotero_key: str = "",
        title: str = "",
        paragraph_id: str = "",
        reason: str = "",
        publisher_hint: str = "",
        route_policy: str = "",
        priority: str = "normal",
        blocking_level: str = "",
        manual_supply_instruction: str = "",
        target_collection: str = "",
        tags_csv: str = "",
        auth_token: str = "",
    ) -> dict[str, Any]:
        """AI decision tool: queue a Step 8 fulltext_fetch plan through the local watcher. ScienceDirect/Elsevier DOI requests honor MCP/API-first before browser fallback."""
        return _stage4_call(
            "stage4_request_fulltext_for_draft",
            request_stage4_fulltext_for_draft,
            section,
            section=section,
            ref_or_doi=ref_or_doi,
            zotero_key=zotero_key,
            title=title,
            paragraph_id=paragraph_id,
            reason=reason,
            publisher_hint=publisher_hint,
            route_policy=route_policy,
            priority=priority,
            blocking_level=blocking_level,
            manual_supply_instruction=manual_supply_instruction,
            target_collection=target_collection,
            tags_csv=tags_csv,
            auth_token=auth_token,
        )

    @mcp.tool()
    async def stage4_mark_fulltext_used(
        section: str,
        request_id: str = "",
        ref_or_doi: str = "",
        zotero_key: str = "",
        paragraph_id: str = "",
        evidence_access: str = "pdf_text",
        resolved_file_or_note: str = "",
        reason: str = "",
        auth_token: str = "",
    ) -> dict[str, Any]:
        """Mark a fulltext/PDF source as actually read and used in the current Stage4 draft."""
        return _stage4_call(
            "stage4_mark_fulltext_used",
            mark_stage4_fulltext_used,
            section,
            section=section,
            request_id=request_id,
            ref_or_doi=ref_or_doi,
            zotero_key=zotero_key,
            paragraph_id=paragraph_id,
            evidence_access=evidence_access,
            resolved_file_or_note=resolved_file_or_note,
            reason=reason,
            auth_token=auth_token,
        )


    @mcp.tool()
    async def stage4_mark_supplement_manually_synced(
        section: str,
        candidate_id: str = "",
        doi: str = "",
        zotero_key: str = "",
        title: str = "",
        paragraph_id: str = "",
        sync_note: str = "",
        human_reviewer: str = "human",
        auth_token: str = "",
    ) -> dict[str, Any]:
        """Record that a supplemental literature item has been manually synced/tagged/noted in remote Zotero; refreshes the Step 8 evidence-closure TODO table."""
        return _stage4_call(
            "stage4_mark_supplement_manually_synced",
            mark_stage4_supplement_manually_synced,
            section,
            section=section,
            candidate_id=candidate_id,
            doi=doi,
            zotero_key=zotero_key,
            title=title,
            paragraph_id=paragraph_id,
            sync_note=sync_note,
            human_reviewer=human_reviewer,
            auth_token=auth_token,
        )

    @mcp.tool()
    async def stage4_refresh_progress(section: str) -> dict[str, Any]:
        """Refresh Stage4 progress and return dashboard plus evidence_closure: remaining Step 8 blockers, manual fulltext needs, and next actions."""
        return _stage4_call("stage4_refresh_progress", refresh_stage4_section_progress, section, section=section)

    if profile == "local":
        @mcp.tool()
        async def execute_library_ops_plan(plan_id: str, prefer_browser: bool = False, auto_apply_zotero: bool = True, browser_cdp_url: str = "") -> dict[str, Any]:
            """Local-only on the MCP host: execute a library-ops plan and generate/apply the Zotero local JS bundle. Defaults to publisher/API direct routes before browser fallback."""
            pid = (plan_id or "").strip()
            if not pid:
                raise ValueError("plan_id is required")
            candidates = [
                plans_dir(_queue_root_arg()) / f"{pid}.json",
                queue_root(_queue_root_arg()) / "in_progress" / f"{pid}.json",
            ]
            path = next((p for p in candidates if p.exists()), None)
            if path is None:
                raise FileNotFoundError(f"No queued plan found: {pid}")
            artifacts = await asyncio.to_thread(
                execute_plan,
                path,
                root=queue_root(_queue_root_arg()),
                prefer_browser=prefer_browser,
                interactive_login=False,
                browser_cdp_url=browser_cdp_url or None,
                auto_apply_zotero=auto_apply_zotero,
            )
            report = {}
            if artifacts.report_json and artifacts.report_json.exists():
                report = json.loads(artifacts.report_json.read_text(encoding="utf-8"))
            return {
                "status": "executed",
                "plan_id": pid,
                "execution_dir": str(artifacts.execution_dir),
                "report_json": str(artifacts.report_json),
                "downloaded_file": str(artifacts.downloaded_file) if artifacts.downloaded_file else "",
                "auto_apply_ok": artifacts.auto_apply_ok,
                "auto_apply_message": artifacts.auto_apply_message,
                "report": report,
            }

        @mcp.tool()
        async def apply_library_ops_execution(plan_id: str, dry_run_js: bool = False) -> dict[str, Any]:
            """Local-only on the MCP host: attach/write back an already executed library-ops bundle to Zotero without re-downloading."""
            return apply_existing_execution(plan_id, root=_queue_root_arg(), dry_run_js=dry_run_js)

        @mcp.tool()
        async def browser_login_status() -> dict[str, Any]:
            """Local-only: report the configured browser profile path without exposing cookies."""
            profile_dir = os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or str(Path.home() / ".reviewflow/.reviewflow-playwright")
            p = Path(profile_dir).expanduser()
            cdp_url = default_browser_cdp_url()
            return {
                "profile_dir": str(p),
                "exists": p.exists(),
                "browser_channel": os.environ.get("REVIEWFLOW_BROWSER_CHANNEL", ""),
                "session": browser_session_status(cdp_url, profile_dir=profile_dir),
                "cookie_values_exposed": False,
            }

        @mcp.tool()
        async def browser_open_login(publisher: str) -> dict[str, Any]:
            """Local-only: open a visible browser for institutional/CARSI login. No credentials are handled by MCP."""
            return await asyncio.to_thread(
                open_publisher_login,
                publisher,
                profile_dir=os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or None,
                browser_channel=os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or None,
                headless=False,
                timeout_ms=int(os.environ.get("REVIEWFLOW_BROWSER_DOWNLOAD_TIMEOUT_MS", "120000")),
                hold_ms=300000,
            )

        @mcp.tool()
        async def browser_open_debug(publisher: str = "", doi: str = "", url: str = "", cdp_port: int = 0) -> dict[str, Any]:
            """Local-only: open a visible debug browser for manual login/human verification, then later attach to it."""
            return await asyncio.to_thread(
                open_debug_browser,
                publisher=publisher or None,
                doi=doi or None,
                url=url or None,
                profile_dir=os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or None,
                browser_channel=os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or None,
                cdp_port=cdp_port or default_browser_cdp_port(),
            )

        @mcp.tool()
        async def browser_session_start(open_logins: bool = True) -> dict[str, Any]:
            """Local-only: start/reuse the standard ReviewFlow browser session and optionally open publisher login tabs."""
            return await asyncio.to_thread(
                ensure_browser_session,
                profile_dir=os.environ.get("REVIEWFLOW_BROWSER_PROFILE_DIR") or None,
                browser_channel=os.environ.get("REVIEWFLOW_BROWSER_CHANNEL") or None,
                cdp_port=default_browser_cdp_port(),
                open_login_publishers=["wiley", "acs", "rsc", "aaas_science", "springer", "nature"] if open_logins else None,
            )

        @mcp.tool()
        async def browser_session_open_logins(publishers_csv: str = "wiley,acs,rsc,aaas_science,springer,nature") -> dict[str, Any]:
            """Local-only: open publisher login tabs in the standard ReviewFlow browser session."""
            publishers = [x.strip() for x in publishers_csv.split(",") if x.strip()]
            return await asyncio.to_thread(open_session_logins, publishers, cdp_url=default_browser_cdp_url())

        @mcp.tool()
        async def browser_session_open_doi(doi: str, publisher_hint: str = "") -> dict[str, Any]:
            """Local-only: open one DOI landing page in the standard ReviewFlow browser session."""
            return await asyncio.to_thread(open_session_doi, doi, publisher_hint=publisher_hint, cdp_url=default_browser_cdp_url())

        @mcp.tool()
        async def browser_download_fulltext_for_plan(plan_id: str, browser_cdp_url: str = "") -> dict[str, Any]:
            """Local-only: execute one queued fulltext plan with browser preference and no blocking login prompt."""
            return await execute_library_ops_plan(plan_id, prefer_browser=True, auto_apply_zotero=True, browser_cdp_url=browser_cdp_url)

    return mcp


def main() -> None:
    parser = argparse.ArgumentParser(description="Run ReviewFlow Research MCP gateway: local Zotero + Elsevier Scopus/ScienceDirect")
    parser.add_argument("--transport", default=os.environ.get("REVIEWFLOW_MCP_TRANSPORT", "sse"), choices=["sse", "stdio", "streamable-http"])
    parser.add_argument("--host", default=os.environ.get("REVIEWFLOW_MCP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("REVIEWFLOW_MCP_PORT", "8020")))
    parser.add_argument("--profile", default=os.environ.get("REVIEWFLOW_MCP_PROFILE", "local"), choices=["local", "public"])
    args = parser.parse_args()
    server = create_server(profile=args.profile)
    if args.transport == "stdio":
        server.run(transport="stdio")
    else:
        server.run(transport=args.transport, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
