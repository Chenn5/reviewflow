from __future__ import annotations

import csv
import json
import os
import re
import shutil
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from reviewflow.library_ops.queue import create_plan
from reviewflow.zotero.index import zotero_index_path

from .section_pack import section_slug
from .stage4_workspace import (
    AUDIT_TARGETS,
    OUTPUT_TARGETS,
    PROMPT_TARGETS,
    refresh_stage4_progress,
    register_stage4_manual_supplement_sync,
    reconcile_stage4_evidence_closure,
    summarize_stage4_queues,
)

DEFAULT_STAGE4_ROOT = "runs/stage4_sections"
MAX_WRITE_CHARS_DEFAULT = 600_000
MAX_READ_CHARS_DEFAULT = 80_000
GLOBAL_RE_REGISTRY_FILENAME = "GLOBAL_RE_REGISTRY.csv"
GLOBAL_RE_REGISTRY_HEADERS = ["ref_id", "doi", "title", "zotero_key", "origin_section", "assigned_at", "status"]

OUTPUT_KEY_ALIASES = {
    "A_literature_analysis": "07_section_literature_analysis",
    "a_literature_analysis": "07_section_literature_analysis",
    "literature_analysis": "07_section_literature_analysis",
    "07": "07_section_literature_analysis",
    "07_section_literature_analysis": "07_section_literature_analysis",
    "B_paragraph_outline": "08_paragraph_outline",
    "b_paragraph_outline": "08_paragraph_outline",
    "paragraph_outline": "08_paragraph_outline",
    "08": "08_paragraph_outline",
    "08_paragraph_outline": "08_paragraph_outline",
    "C_section_draft": "09_section_draft",
    "c_section_draft": "09_section_draft",
    "section_draft": "09_section_draft",
    "09": "09_section_draft",
    "09_section_draft": "09_section_draft",
    "C_completion_report": "09_completion_report",
    "c_completion_report": "09_completion_report",
    "completion_report": "09_completion_report",
    "09_completion_report": "09_completion_report",
}

AUDIT_CSV_KEYS = {
    "mcp_call_log",
    "evidence_gap_register",
    "supplement_candidate_register",
    "fulltext_request_register",
    "online_todo_register",
    "evidence_closure_todo_register",
}

AUDIT_MARKDOWN_KEYS = {
    "local_ai_todo",
    "step8_evidence_resolution_report",
    "human_review_checklist",
}

INPUT_TARGETS = {
    "selection_csv": "01_inputs/{prefix}_selection.csv",
    "papers_jsonl": "01_inputs/{prefix}_papers.jsonl",
    "existing_dois": "01_inputs/{prefix}_existing_dois.txt",
    "outline_context": "01_inputs/{prefix}_outline_context.md",
    "mcp_seed_context": "01_inputs/{prefix}_mcp_seed_context.md",
}

SPECIAL_INPUT_TARGETS = {
    "intro_combined_library": "01_inputs/INTRO_combined_library.md",
    "intro_review_library": "01_inputs/INTRO_review_library.csv",
    "intro_exemplar_selection": "01_inputs/INTRO_EXEMPLAR_SELECTION.json",
    "intro_merged_body": "01_inputs/INTRO_merged_body_sections.md",
    "intro_prep_summary": "01_inputs/INTRO_PREP_SUMMARY.json",
    "conclusion_review_library": "01_inputs/CONCLUSION_review_library.csv",
    "conclusion_exemplar_selection": "01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json",
    "conclusion_merged_body": "01_inputs/CONCLUSION_merged_body_sections.md",
    "conclusion_body_source_index": "01_inputs/CONCLUSION_body_source_index.csv",
    "conclusion_body_source_index_jsonl": "01_inputs/CONCLUSION_body_source_index.jsonl",
    "conclusion_prep_summary": "01_inputs/CONCLUSION_PREP_SUMMARY.json",
}

OVERVIEW_TARGETS = {
    "dashboard": "00_overview/STAGE4_DASHBOARD.md",
    "progress_markdown": "00_overview/STAGE4_PROGRESS.md",
    "manifest": "stage4_manifest.json",
    "progress_json": "stage4_progress.json",
}

ZOTERO_WRITEBACK_TARGETS = {
    "zotero_writeback_plan": "06_zotero_writeback/zotero_stage4_writeback_plan.jsonl",
    "zotero_writeback_template": "06_zotero_writeback/zotero_stage4_writeback_plan_template.jsonl",
}


def _shared_env_local() -> Path:
    return Path.home() / ".reviewflow" / ".env.local"


def _shared_env_value(key: str) -> str:
    shared_env = _shared_env_local()
    try:
        text = shared_env.read_text(encoding="utf-8")
    except OSError:
        return ""
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        found, value = line.split("=", 1)
        if found.strip() != key:
            continue
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        return value.strip()
    return ""


def _stage4_root_setting() -> tuple[str, str]:
    raw = (os.environ.get("REVIEWFLOW_STAGE4_ROOT") or "").strip()
    if raw:
        return raw, "process_env:REVIEWFLOW_STAGE4_ROOT"
    raw = _shared_env_value("REVIEWFLOW_STAGE4_ROOT")
    if raw:
        return raw, f"shared_env:{_shared_env_local()}"
    return DEFAULT_STAGE4_ROOT, "default"


def stage4_root() -> Path:
    raw, _source = _stage4_root_setting()
    return Path(raw).expanduser().resolve()


def stage4_status_summary() -> dict[str, Any]:
    root = stage4_root()
    raw_root, root_source = _stage4_root_setting()
    token_configured = bool(os.environ.get("REVIEWFLOW_STAGE4_WRITE_TOKEN"))
    return {
        "stage4_root": str(root),
        "stage4_root_raw": raw_root,
        "stage4_root_source": root_source,
        "stage4_root_exists": root.exists(),
        "write_tools_available": True,
        "write_token_configured": token_configured,
        "write_token_policy": "auth_token required for write tools" if token_configured else "no token configured; protect public MCP endpoint externally",
        "remote_mcp_write_policy": "remote_mcp mode requires all project writes to go through Stage4 MCP tools into REVIEWFLOW_STAGE4_ROOT on the remote project Mac; do not create local shadow copies.",
        "mcp_write_policy": "AI clients may read/write Stage4 project files through these MCP tools into REVIEWFLOW_STAGE4_ROOT. In remote_mcp mode, do not create local project-root copies on the AI client's Mac. In local_mcp mode, still use the whitelist tools instead of arbitrary paths.",
        "supported_execution_routes": ["remote_mcp", "local_mcp", "local_directory"],
        "allowed_output_keys": sorted(OUTPUT_KEY_ALIASES),
        "allowed_audit_csv_keys": sorted(AUDIT_CSV_KEYS),
        "allowed_audit_markdown_keys": sorted(AUDIT_MARKDOWN_KEYS),
        "allowed_paragraph_pattern": "Pxx or integer, stored as 03_outputs/09_paragraphs/Pxx.md",
        "queue_summary_tool": "stage4_get_queue_summary",
        "ai_decision_tools": ["stage4_accept_supplement_for_draft", "stage4_request_fulltext_for_draft", "stage4_mark_fulltext_used", "stage4_mark_supplement_manually_synced"],
    }


def list_stage4_sections() -> list[dict[str, Any]]:
    root = stage4_root()
    rows: list[dict[str, Any]] = []
    if not root.exists():
        return rows
    for child in sorted(p for p in root.iterdir() if p.is_dir()):
        manifest = _read_json_if_exists(child / "stage4_manifest.json")
        progress = _compact_stage4_progress(_safe_refresh_stage4_progress(child, manifest, write=False)) if manifest else {}
        rows.append(
            {
                "section": manifest.get("section") or child.name,
                "section_title": manifest.get("section_title", ""),
                "workspace": str(child),
                "selected_count": manifest.get("selected_count", ""),
                "overall_status": progress.get("overall_status", "unknown" if manifest else "no_manifest"),
                "outputs": progress.get("outputs", {}),
                "updated_at": progress.get("updated_at", ""),
            }
        )
    return rows


def get_stage4_workspace(section: str, *, compact_progress: bool = True) -> dict[str, Any]:
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    progress = _safe_refresh_stage4_progress(sec_dir, manifest, write=False)
    if compact_progress:
        progress = _compact_stage4_progress(progress)
    prefix = _section_prefix_from_manifest_or_code(manifest, section)
    return {
        "section": manifest.get("section") or section,
        "section_title": manifest.get("section_title", ""),
        "workspace": str(sec_dir),
        "stage4_root": str(stage4_root()),
        "manifest": manifest,
        "progress": progress,
        "progress_compacted": compact_progress,
        "queue_summary": _safe_stage4_queue_summary(sec_dir),
        "global_re_registry": {
            "relative_path": GLOBAL_RE_REGISTRY_FILENAME,
            "path": str(_global_re_registry_path(stage4_root())),
            "exists": _global_re_registry_path(stage4_root()).exists(),
            "policy": "Formal supplemental RE ids are library-global; stage4_accept_supplement_for_draft allocates through this registry after scanning all Stage4 sections and Zotero RE tags.",
        },
        "safe_write_policy": {
            "root_limited_to": str(stage4_root()),
            "section_limited_to": str(sec_dir),
            "backups_before_overwrite": True,
            "arbitrary_paths_allowed": False,
            "shell_execution_allowed": False,
            "local_ai_project_copies_allowed": False,
            "project_writes_must_use_remote_mcp_tools": True,
            "project_writes_must_use_mcp_tools_in_mcp_routes": True,
            "local_directory_route_allowed_only_for_real_workspace": True,
            "remote_project_root_env": "REVIEWFLOW_STAGE4_ROOT",
        },
        "file_keys": _file_key_map(section, prefix),
        "write_output_keys": sorted(set(OUTPUT_KEY_ALIASES.values())),
        "write_output_aliases": OUTPUT_KEY_ALIASES,
        "audit_csv_keys": sorted(AUDIT_CSV_KEYS),
        "audit_markdown_keys": sorted(AUDIT_MARKDOWN_KEYS),
        "paragraph_tools": {"read": "stage4_read_paragraph", "write": "stage4_write_paragraph", "pattern": "Pxx"},
    }


def read_stage4_file(section: str, file_key: str, *, max_chars: int = MAX_READ_CHARS_DEFAULT) -> dict[str, Any]:
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    path = _resolve_file_key(section, file_key, manifest=manifest)
    _assert_inside_section(path, sec_dir)
    if not path.exists():
        raise FileNotFoundError(f"Stage4 file does not exist for key {file_key!r}: {path.relative_to(sec_dir)}")
    text = path.read_text(encoding="utf-8", errors="ignore")
    truncated = len(text) > max_chars
    if truncated:
        text = text[:max_chars].rstrip() + "\n\n...[truncated by stage4_read_file]"
    return {
        "section": manifest.get("section") or section,
        "file_key": file_key,
        "relative_path": str(path.relative_to(sec_dir)),
        "path": str(path),
        "truncated": truncated,
        "text": text,
    }


def read_stage4_paragraph(section: str, paragraph_id: str, *, max_chars: int = MAX_READ_CHARS_DEFAULT) -> dict[str, Any]:
    pid = _clean_paragraph_id(paragraph_id)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    path = sec_dir / "03_outputs" / "09_paragraphs" / f"{pid}.md"
    _assert_inside_section(path, sec_dir)
    if not path.exists():
        raise FileNotFoundError(f"Stage4 paragraph does not exist: {path.relative_to(sec_dir)}")
    text = path.read_text(encoding="utf-8", errors="ignore")
    truncated = len(text) > max_chars
    if truncated:
        text = text[:max_chars].rstrip() + "\n\n...[truncated by stage4_read_paragraph]"
    return {
        "section": manifest.get("section") or section,
        "paragraph_id": pid,
        "relative_path": f"03_outputs/09_paragraphs/{pid}.md",
        "path": str(path),
        "truncated": truncated,
        "text": text,
    }


def read_stage4_context(section: str, *, max_chars: int = MAX_READ_CHARS_DEFAULT) -> dict[str, Any]:
    ws = get_stage4_workspace(section)
    manifest = ws.get("manifest") or {}
    prefix = _section_prefix_from_manifest_or_code(manifest, section)
    context_keys = [
        "manifest",
        "progress_json",
        "mcp_seed_context",
        "outline_context",
        "existing_dois",
        "A_literature_analysis",
        "B_paragraph_outline",
        "evidence_closure_todo_register",
        "online_todo_register",
        "supplement_candidate_register",
        "fulltext_request_register",
    ]
    if _is_conclusion_manifest_payload(manifest):
        context_keys[3:3] = [
            "conclusion_review_library",
            "conclusion_exemplar_selection",
            "conclusion_merged_body",
            "conclusion_body_source_index",
            "conclusion_prep_summary",
        ]
    elif _is_introduction_manifest_payload(manifest):
        context_keys[3:3] = [
            "intro_review_library",
            "intro_exemplar_selection",
            "intro_combined_library",
            "intro_merged_body",
            "intro_prep_summary",
        ]
    files = {}
    remaining = max_chars
    for key in context_keys:
        if remaining <= 500:
            break
        try:
            item = read_stage4_file(section, key, max_chars=min(remaining, 30_000))
        except FileNotFoundError:
            continue
        files[key] = {k: item[k] for k in ["relative_path", "truncated", "text"]}
        remaining -= len(item.get("text", ""))
    registry = _global_re_registry_path(stage4_root())
    if remaining > 500 and registry.exists():
        text = registry.read_text(encoding="utf-8", errors="ignore")
        truncated = len(text) > min(remaining, 30_000)
        if truncated:
            text = text[: min(remaining, 30_000)].rstrip() + "\n\n...[truncated by stage4_read_context]"
        files["global_re_registry"] = {
            "relative_path": GLOBAL_RE_REGISTRY_FILENAME,
            "truncated": truncated,
            "text": text,
        }
        remaining -= len(text)
    return {
        "workspace": ws,
        "prefix": prefix,
        "files": files,
        "queue_summary": _safe_stage4_queue_summary(_section_dir(section)),
        "note": "In remote_mcp/local_mcp routes, project writes go through Stage4 MCP tools into REVIEWFLOW_STAGE4_ROOT. In local_directory route, writes are allowed only in the real section workspace whitelist and must be followed by reviewflow-step07 stage4-progress. Step 8 resolves evidence/fulltext/TODOs and writes STEP8_EVIDENCE_RESOLUTION_REPORT.md; Step 9 writes C paragraphs. ScienceDirect/Elsevier fulltext must try MCP/API before browser fallback. `evidence_closure_todo_register.csv` is the canonical Step 8 TODO table; local AI, human manual fulltext/literature actions, and watcher results can all close tasks after stage4_refresh_progress.",
    }


def get_stage4_queue_summary(section: str) -> dict[str, Any]:
    sec_dir = _section_dir(section)
    _load_manifest(sec_dir)
    reconcile_stage4_evidence_closure(sec_dir)
    return summarize_stage4_queues(sec_dir)


def accept_stage4_supplement_for_draft(
    section: str,
    *,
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
    """AI adopts a supplemental paper and queues automatic Zotero sync.

    The accepted paper is immediately marked as usable for the current draft,
    recorded in the local audit register, and converted into a library-ops
    ingest_candidate plan. If the local watcher is running with
    --auto-apply-zotero, the plan is applied to Zotero without a separate manual
    confirmation step.
    """
    _check_write_token(auth_token)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    actual_section = str(manifest.get("section") or section)
    section_title = str(manifest.get("section_title") or "")
    title = (title or "").strip()
    doi = _normalize_doi_for_stage4(doi)
    if not title and not doi:
        raise ValueError("Either title or doi is required to adopt a supplemental paper.")
    pid = _clean_paragraph_id(paragraph_id) if paragraph_id else ""
    metadata = _parse_json_dict(metadata_json)
    normalized_ref_id = str(
        metadata.get("normalized_ref_id")
        or metadata.get("ref_id")
        or metadata.get("reference_id")
        or ""
    ).strip().upper()
    if normalized_ref_id and not re.fullmatch(r"RE\d{3,5}", normalized_ref_id):
        normalized_ref_id = ""
    zotero_key = _zotero_key_from_metadata(metadata)
    ref_allocation = _allocate_stage4_global_ref_id(
        sec_dir,
        doi=doi,
        title=title,
        zotero_key=zotero_key,
        requested_ref_id=normalized_ref_id,
    )
    normalized_ref_id = ref_allocation["ref_id"]
    replaces_online_supp = str(metadata.get("online_supp_token") or metadata.get("replaces_online_supp") or (f"[ONLINE_SUPP:{doi}]" if doi else "")).strip()
    collection = (target_collection or manifest.get("target_collection") or os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or "").strip()
    tags = _stage4_target_tags(actual_section, [
        "AI补充",
        "AI章节分类记录",
        normalized_ref_id,
        *[x.strip() for x in (tags_csv or "").split(",") if x.strip()],
    ], relation_to_section=relation_to_section, core_relevance=core_relevance, directness=directness, fulltext_requirement=fulltext_requirement, must_fetch_before_step9=must_fetch_before_step9)
    note = ai_section_note.strip() or _build_ai_section_note(
        section=actual_section,
        section_title=section_title,
        paragraph_id=pid,
        title=title,
        doi=doi,
        support_claim=support_claim,
        why_needed=why_needed,
        evidence_access=evidence_access,
        confidence=confidence,
        human_review=human_review,
    )
    plan_path = create_plan(
        "ingest_candidate",
        {
            "title": title,
            "doi": doi,
            "metadata": metadata,
            "target_collection": collection,
            "target_tags": tags,
            "note": note,
            "browser_fallback": True,
            "stage4": {
                "section": actual_section,
                "section_title": section_title,
                "paragraph_id": pid,
                "normalized_ref_id": normalized_ref_id,
                "replaces_online_supp": replaces_online_supp,
                "support_claim": support_claim,
                "why_needed": why_needed,
                "evidence_access": evidence_access,
                "publication_type": publication_type,
                "study_type": study_type,
                "research_article_priority": research_article_priority,
                "non_research_justification": non_research_justification,
                "ai_decision": "adopted_for_current_draft",
                "used_in_current_draft": True,
                "workspace": str(sec_dir),
            },
        },
        root=_library_ops_root_arg(),
        source="stage4_ai_adoption",
        profile=os.environ.get("REVIEWFLOW_MCP_PROFILE", "stage4"),
    )
    plan_id = plan_path.stem
    row = {
        "candidate_id": f"SUPP:{doi or plan_id}",
        "normalized_ref_id": normalized_ref_id,
        "replaces_online_supp": replaces_online_supp,
        "paragraph_id": pid,
        "title": title,
        "doi": doi,
        "source": source,
        "publication_type": publication_type,
        "study_type": study_type,
        "research_article_priority": research_article_priority,
        "non_research_justification": non_research_justification,
        "why_needed": why_needed,
        "support_claim": support_claim,
        "mcp_query": mcp_query,
        "decision": "adopted_by_ai",
        "status": "used_in_current_draft",
        "publication_type": publication_type,
        "study_type": study_type,
        "research_article_priority": research_article_priority,
        "non_research_justification": non_research_justification,
        "relation_to_section": relation_to_section,
        "core_relevance": core_relevance,
        "directness": directness,
        "fulltext_requirement": fulltext_requirement,
        "fulltext_reason": fulltext_reason,
        "must_fetch_before_step9": must_fetch_before_step9,
        "recommended_local_action": recommended_local_action,
        "evidence_access": evidence_access,
        "used_in_current_draft": "yes",
        "zotero_plan_id": plan_id,
        "library_ops_plan_id": plan_id,
        "zotero_sync_status": "queued_for_watcher",
        "sync_policy": "auto_sync_by_library_ops_watcher",
        "tags_to_apply": "; ".join(tags),
        "zotero_reference_tag": normalized_ref_id,
        "zotero_reference_tag_applied": "queued",
        "ai_section_note": note,
        "ai_decision": "adopted_for_current_draft",
        "ai_decided_at": datetime.now().isoformat(timespec="seconds"),
        "human_review": human_review,
    }
    audit_path = sec_dir / AUDIT_TARGETS["supplement_candidate_register"]
    _upsert_csv_row(audit_path, row, key_fields=["doi", "candidate_id", "library_ops_plan_id"])
    zpayload = {
        "action": "ingest_candidate",
        "status": "queued_for_watcher",
        "sync_policy": "auto_sync_by_library_ops_watcher",
        "library_ops_plan_id": plan_id,
        "library_ops_plan_path": str(plan_path),
        "doi": doi,
        "title": title,
        "normalized_ref_id": normalized_ref_id,
        "replaces_online_supp": replaces_online_supp,
        "target_collection": collection,
        "tags": tags,
        "global_re_registry": ref_allocation.get("registry_path", ""),
        "note_title": "AI章节分类记录",
        "note": note,
        "paragraph_id": pid,
        "support_claim": support_claim,
        "zotero_reference_tag": normalized_ref_id,
        "relation_to_section": relation_to_section,
        "core_relevance": core_relevance,
        "directness": directness,
        "fulltext_requirement": fulltext_requirement,
        "must_fetch_before_step9": must_fetch_before_step9,
        "used_in_current_draft": True,
        "human_review": human_review,
        "reason": why_needed or support_claim or "AI adopted supplemental paper for current section draft.",
    }
    append_stage4_zotero_writeback_plan(actual_section, zpayload, auth_token=auth_token)
    _append_action_log(sec_dir, phase="supplement_adoption", action="ai_adopted_supplement_and_queued_zotero_sync", target=doi or title, reason=why_needed or support_claim, output_file_or_plan_id=plan_id, human_review=human_review)
    progress = refresh_stage4_progress(sec_dir)
    return {
        "status": "adopted_queued_for_zotero_watcher",
        "section": actual_section,
        "paragraph_id": pid,
        "title": title,
        "doi": doi,
        "normalized_ref_id": normalized_ref_id,
        "replaces_online_supp": replaces_online_supp,
        "library_ops_plan_id": plan_id,
        "library_ops_plan_path": str(plan_path),
        "target_collection": collection,
        "tags": tags,
        "zotero_reference_tag": normalized_ref_id,
        "global_re_registry": ref_allocation,
        "note": note,
        "supplement_register": AUDIT_TARGETS["supplement_candidate_register"],
        "zotero_writeback_file": ZOTERO_WRITEBACK_TARGETS["zotero_writeback_plan"],
        "watcher_instruction": "If reviewflow-library-ops watch --auto-apply-zotero is running, this plan will be applied to Zotero automatically.",
        "progress": progress,
    }


def request_stage4_fulltext_for_draft(
    section: str,
    *,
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
    """AI queues a fulltext_fetch plan when full text is required.

    A queued request is not evidence yet. The AI may cite fulltext-only details
    only after it actually reads PDF/fulltext content and calls
    mark_stage4_fulltext_used.
    """
    _check_write_token(auth_token)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    actual_section = str(manifest.get("section") or section)
    doi = _normalize_doi_for_stage4(ref_or_doi)
    if not doi:
        raise ValueError("stage4_request_fulltext_for_draft requires a DOI in ref_or_doi. If you only have RE id or ZoteroKey, first fetch the Zotero item to obtain its DOI.")
    collection = (target_collection or manifest.get("target_collection") or os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or "").strip()
    pid = _clean_paragraph_id(paragraph_id) if paragraph_id else ""
    effective_route_policy = (route_policy or _fulltext_route_policy_for_request(doi=doi, publisher_hint=publisher_hint)).strip()
    effective_priority = (priority or "normal").strip()
    effective_blocking = (
        blocking_level
        or ("blocks_step9" if effective_priority.lower() in {"blocking", "blocks_step9"} else "recommended_before_step9")
    ).strip()
    normalized_ref_id = _find_stage4_global_ref_id(sec_dir, doi=doi, title=title, zotero_key=zotero_key)
    manual_instruction = (
        manual_supply_instruction
        or _manual_fulltext_supply_instruction(doi=doi, title=title, route_policy=effective_route_policy)
    ).strip()
    tags = _stage4_target_tags(actual_section, [
        "AI全文请求",
        normalized_ref_id,
        *[x.strip() for x in (tags_csv or "").split(",") if x.strip()],
    ], fulltext_requirement=effective_priority, must_fetch_before_step9=effective_blocking)
    plan_path = create_plan(
        "fulltext_fetch",
        {
            "item_key": zotero_key,
            "doi": doi,
            "title": title,
            "publisher_hint": publisher_hint,
            "target_collection": collection,
            "target_tags": tags,
            "browser_fallback": True,
            "route_policy": effective_route_policy,
            "priority": effective_priority,
            "blocking_level": effective_blocking,
            "manual_supply_instruction": manual_instruction,
            "stage4": {
                "section": actual_section,
                "section_title": manifest.get("section_title", ""),
                "paragraph_id": pid,
                "normalized_ref_id": normalized_ref_id,
                "reason": reason,
                "ai_decision": "fulltext_needed_before_or_during_draft",
                "workspace": str(sec_dir),
                "route_policy": effective_route_policy,
                "priority": effective_priority,
                "blocking_level": effective_blocking,
                "manual_supply_instruction": manual_instruction,
            },
        },
        root=_library_ops_root_arg(),
        source="stage4_ai_fulltext_request",
        profile=os.environ.get("REVIEWFLOW_MCP_PROFILE", "stage4"),
    )
    plan_id = plan_path.stem
    request_id = f"FT:{doi or ref_or_doi or plan_id}"
    row = {
        "request_id": request_id,
        "normalized_ref_id": normalized_ref_id,
        "ref_or_doi": ref_or_doi,
        "zotero_key": zotero_key,
        "title": title,
        "paragraph_id": pid,
        "reason": reason,
        "requested_tool": "stage4_request_fulltext_for_draft",
        "publisher_hint": publisher_hint,
        "route_policy": effective_route_policy,
        "priority": effective_priority,
        "blocking_level": effective_blocking,
        "plan_id": plan_id,
        "library_ops_plan_id": plan_id,
        "status": "queued_for_watcher",
        "evidence_access": "queued_not_read",
        "used_in_current_draft": "no",
        "resolved_file_or_note": "",
        "sync_policy": "auto_fetch_by_library_ops_watcher",
        "zotero_reference_tag": normalized_ref_id,
        "failure_reason": "",
        "manual_supply_instruction": manual_instruction,
    }
    _upsert_csv_row(sec_dir / AUDIT_TARGETS["fulltext_request_register"], row, key_fields=["request_id", "plan_id", "ref_or_doi"])
    _append_action_log(sec_dir, phase="fulltext_request", action="ai_queued_fulltext_fetch", target=ref_or_doi or title, reason=reason, output_file_or_plan_id=plan_id, human_review="not_required_unless_failed")
    progress = refresh_stage4_progress(sec_dir)
    return {
        "status": "fulltext_queued_for_watcher",
        "section": actual_section,
        "request_id": request_id,
        "plan_id": plan_id,
        "plan_path": str(plan_path),
        "used_in_current_draft": False,
        "route_policy": effective_route_policy,
        "priority": effective_priority,
        "blocking_level": effective_blocking,
        "normalized_ref_id": normalized_ref_id,
        "zotero_reference_tag": normalized_ref_id,
        "manual_supply_instruction": manual_instruction,
        "warning": "Do not cite fulltext-only details until the AI has actually read the PDF/fulltext and calls stage4_mark_fulltext_used. ScienceDirect/Elsevier requests must try MCP/API/direct/queue before browser fallback; non-Elsevier requests should try DOI resolver, Unpaywall/OA and Crossref candidates before browser fallback.",
        "progress": progress,
    }


def mark_stage4_fulltext_used(
    section: str,
    *,
    request_id: str = "",
    ref_or_doi: str = "",
    zotero_key: str = "",
    paragraph_id: str = "",
    evidence_access: str = "pdf_text",
    resolved_file_or_note: str = "",
    reason: str = "",
    auth_token: str = "",
) -> dict[str, Any]:
    """Mark a fulltext/PDF source as actually read and used in the current draft."""
    _check_write_token(auth_token)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    actual_section = str(manifest.get("section") or section)
    rid = request_id or f"FT:{_normalize_doi_for_stage4(ref_or_doi) or ref_or_doi or zotero_key}"
    row = {
        "request_id": rid,
        "ref_or_doi": ref_or_doi,
        "zotero_key": zotero_key,
        "paragraph_id": _clean_paragraph_id(paragraph_id) if paragraph_id else "",
        "reason": reason,
        "requested_tool": "stage4_mark_fulltext_used",
        "plan_id": "",
        "status": "used_in_current_draft",
        "evidence_access": evidence_access,
        "used_in_current_draft": "yes",
        "resolved_file_or_note": resolved_file_or_note,
        "used_marked_at": datetime.now().isoformat(timespec="seconds"),
    }
    _upsert_csv_row(sec_dir / AUDIT_TARGETS["fulltext_request_register"], row, key_fields=["request_id", "ref_or_doi", "zotero_key"])
    _append_action_log(sec_dir, phase="fulltext_used", action="ai_marked_fulltext_used", target=ref_or_doi or zotero_key, reason=reason, output_file_or_plan_id=resolved_file_or_note, human_review="not_required_unless_flagged")
    progress = refresh_stage4_progress(sec_dir)
    return {"status": "marked_used_in_current_draft", "section": actual_section, "request_id": rid, "progress": progress}




def mark_stage4_supplement_manually_synced(
    section: str,
    *,
    candidate_id: str = "",
    doi: str = "",
    zotero_key: str = "",
    title: str = "",
    paragraph_id: str = "",
    sync_note: str = "",
    human_reviewer: str = "human",
    auth_token: str = "",
) -> dict[str, Any]:
    """Record that a supplemental paper was manually synced in remote Zotero.

    This is the manual/human closure path for the Zotero-sync part of Step 8.
    It writes only through the remote MCP/project root, refreshes progress, and
    lets the evidence-closure TODO table reconcile the completed task.
    """
    _check_write_token(auth_token)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    payload = register_stage4_manual_supplement_sync(
        sec_dir,
        candidate_id=candidate_id,
        doi=doi,
        zotero_key=zotero_key,
        title=title,
        paragraph_id=paragraph_id,
        sync_note=sync_note,
        human_reviewer=human_reviewer,
    )
    return {
        "status": "manual_zotero_synced_recorded",
        "section": manifest.get("section") or section,
        "candidate_id": payload.get("candidate_id"),
        "progress": payload.get("progress"),
    }


def write_stage4_output(
    section: str,
    output_key: str,
    content: str,
    *,
    append: bool = False,
    author: str = "AI",
    replace_placeholder: bool = True,
    auth_token: str = "",
    max_chars: int = MAX_WRITE_CHARS_DEFAULT,
) -> dict[str, Any]:
    _check_write_token(auth_token)
    if len(content or "") > max_chars:
        raise ValueError(f"content is too large for one write ({len(content)} chars > {max_chars}). Split it or raise MAX_WRITE_CHARS_DEFAULT.")
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    canonical = _canonical_output_key(output_key)
    rel = OUTPUT_TARGETS[canonical]
    path = sec_dir / rel
    _assert_inside_section(path, sec_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = _backup_if_needed(path)
    if append and path.exists():
        old = path.read_text(encoding="utf-8", errors="ignore")
        text = old.rstrip() + "\n\n" + (content or "").strip() + "\n"
    else:
        text = content or ""
        if replace_placeholder:
            text = text.strip() + "\n"
    path.write_text(text, encoding="utf-8")
    _append_action_log(sec_dir, phase=canonical, action="write_output", target=rel, reason=f"Written through Stage4 MCP by {author}", output_file_or_plan_id=str(path.relative_to(sec_dir)), human_review="pending")
    progress = refresh_stage4_progress(sec_dir)
    return {
        "status": "written",
        "section": manifest.get("section") or section,
        "output_key": canonical,
        "relative_path": rel,
        "path": str(path),
        "backup_path": str(backup) if backup else "",
        "progress": progress,
    }


def write_stage4_paragraph(
    section: str,
    paragraph_id: str,
    content: str,
    *,
    append: bool = False,
    author: str = "AI",
    auth_token: str = "",
    max_chars: int = MAX_WRITE_CHARS_DEFAULT,
) -> dict[str, Any]:
    _check_write_token(auth_token)
    if len(content or "") > max_chars:
        raise ValueError(f"content is too large for one paragraph write ({len(content)} chars > {max_chars}).")
    pid = _clean_paragraph_id(paragraph_id)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    path = sec_dir / "03_outputs" / "09_paragraphs" / f"{pid}.md"
    _assert_inside_section(path, sec_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = _backup_if_needed(path)
    if append and path.exists():
        old = path.read_text(encoding="utf-8", errors="ignore")
        text = old.rstrip() + "\n\n" + (content or "").strip() + "\n"
    else:
        text = (content or "").strip() + "\n"
    path.write_text(text, encoding="utf-8")
    _append_action_log(sec_dir, phase="09_paragraph", action="write_paragraph", target=f"03_outputs/09_paragraphs/{pid}.md", reason=f"Written through Stage4 MCP by {author}", output_file_or_plan_id=f"03_outputs/09_paragraphs/{pid}.md", human_review="pending")
    progress = refresh_stage4_progress(sec_dir)
    return {
        "status": "written",
        "section": manifest.get("section") or section,
        "paragraph_id": pid,
        "relative_path": f"03_outputs/09_paragraphs/{pid}.md",
        "path": str(path),
        "backup_path": str(backup) if backup else "",
        "progress": progress,
    }


def append_stage4_audit_row(
    section: str,
    audit_key: str,
    row: dict[str, Any] | str,
    *,
    auth_token: str = "",
) -> dict[str, Any]:
    _check_write_token(auth_token)
    canonical = _canonical_audit_key(audit_key)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    path = sec_dir / AUDIT_TARGETS[canonical]
    _assert_inside_section(path, sec_dir)
    if isinstance(row, str):
        try:
            row_obj = json.loads(row)
        except json.JSONDecodeError as exc:
            raise ValueError("row must be a dict or valid JSON object string") from exc
    else:
        row_obj = row
    if not isinstance(row_obj, dict):
        raise ValueError("row must be a dict/JSON object")
    row_obj = {str(k): _stringify_cell(v) for k, v in row_obj.items()}
    if "time" in _read_csv_headers(path) and not row_obj.get("time"):
        row_obj["time"] = datetime.now().isoformat(timespec="seconds")
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = _backup_if_needed(path)
    headers, rows = _read_csv_rows(path)
    if not headers:
        headers = list(row_obj.keys())
    for key in row_obj:
        if key not in headers:
            headers.append(key)
    rows.append(row_obj)
    _write_csv_rows(path, headers, rows)
    progress = refresh_stage4_progress(sec_dir)
    return {
        "status": "appended",
        "section": manifest.get("section") or section,
        "audit_key": canonical,
        "relative_path": AUDIT_TARGETS[canonical],
        "path": str(path),
        "backup_path": str(backup) if backup else "",
        "row_count": len(rows),
        "progress": progress,
    }



def upsert_stage4_audit_row(
    section: str,
    audit_key: str,
    row: dict[str, Any] | str,
    *,
    key_fields_csv: str = "",
    auth_token: str = "",
) -> dict[str, Any]:
    """Upsert one JSON object row into a whitelisted Stage4 audit CSV.

    This is the preferred Step 8 tool for resolving online TODOs, evidence gaps,
    supplemental candidates, and fulltext requests because it updates the
    existing register row instead of appending conflicting duplicates.
    """
    _check_write_token(auth_token)
    canonical = _canonical_audit_key(audit_key)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    path = sec_dir / AUDIT_TARGETS[canonical]
    _assert_inside_section(path, sec_dir)
    row_obj = _parse_json_object_row(row)
    default_keys = {
        "mcp_call_log": ["time", "tool", "target"],
        "evidence_gap_register": ["gap_id", "paragraph_id", "core_claim"],
        "supplement_candidate_register": ["candidate_id", "doi", "library_ops_plan_id", "title"],
        "fulltext_request_register": ["request_id", "ref_or_doi", "zotero_key", "plan_id"],
        "online_todo_register": ["todo_id", "target_ref_or_doi", "paragraph_id", "title"],
    }
    key_fields = [x.strip() for x in (key_fields_csv or "").split(",") if x.strip()] or default_keys.get(canonical, [])
    if not key_fields:
        raise ValueError("key_fields_csv is required for this audit register")
    _upsert_csv_row(path, row_obj, key_fields=key_fields)
    _append_action_log(
        sec_dir,
        phase="audit_upsert",
        action=f"upsert_{canonical}",
        target=AUDIT_TARGETS[canonical],
        reason=str(row_obj.get("reason") or row_obj.get("status") or row_obj.get("decision") or "Stage4 audit row upsert"),
        output_file_or_plan_id=str(row_obj.get("plan_id") or row_obj.get("library_ops_plan_id") or row_obj.get("todo_id") or row_obj.get("request_id") or ""),
        human_review=str(row_obj.get("human_review") or "pending"),
    )
    progress = refresh_stage4_progress(sec_dir)
    headers, rows = _read_csv_rows(path)
    return {
        "status": "upserted",
        "section": manifest.get("section") or section,
        "audit_key": canonical,
        "relative_path": AUDIT_TARGETS[canonical],
        "path": str(path),
        "key_fields": key_fields,
        "row_count": len(rows),
        "progress": progress,
    }


def write_stage4_audit_markdown(
    section: str,
    audit_key: str,
    content: str,
    *,
    append: bool = False,
    author: str = "AI",
    auth_token: str = "",
    max_chars: int = MAX_WRITE_CHARS_DEFAULT,
) -> dict[str, Any]:
    """Write a whitelisted Stage4 audit Markdown file through the remote MCP.

    Allowed keys include local_ai_todo, step8_evidence_resolution_report, and
    human_review_checklist. This prevents the local AI client from writing
    untracked local project copies outside REVIEWFLOW_STAGE4_ROOT.
    """
    _check_write_token(auth_token)
    if len(content or "") > max_chars:
        raise ValueError(f"content is too large for one audit markdown write ({len(content)} chars > {max_chars}).")
    canonical = _canonical_audit_markdown_key(audit_key)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    rel = AUDIT_TARGETS[canonical]
    path = sec_dir / rel
    _assert_inside_section(path, sec_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    backup = _backup_if_needed(path)
    new_text = (content or "").strip() + "\n"
    if append and path.exists():
        old = path.read_text(encoding="utf-8", errors="ignore")
        new_text = old.rstrip() + "\n\n" + new_text
    path.write_text(new_text, encoding="utf-8")
    _append_action_log(
        sec_dir,
        phase="audit_markdown",
        action=f"write_{canonical}",
        target=rel,
        reason=f"Written through Stage4 MCP by {author}",
        output_file_or_plan_id=rel,
        human_review="pending",
    )
    progress = refresh_stage4_progress(sec_dir)
    return {
        "status": "written",
        "section": manifest.get("section") or section,
        "audit_key": canonical,
        "relative_path": rel,
        "path": str(path),
        "backup_path": str(backup) if backup else "",
        "progress": progress,
    }

def append_stage4_action_log(
    section: str,
    *,
    phase: str,
    action: str,
    target: str = "",
    reason: str = "",
    output_file_or_plan_id: str = "",
    human_review: str = "pending",
    auth_token: str = "",
) -> dict[str, Any]:
    _check_write_token(auth_token)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    path = sec_dir / AUDIT_TARGETS["ai_action_log"]
    _assert_inside_section(path, sec_dir)
    backup = _backup_if_needed(path)
    _append_action_log(sec_dir, phase=phase, action=action, target=target, reason=reason, output_file_or_plan_id=output_file_or_plan_id, human_review=human_review)
    return {
        "status": "appended",
        "section": manifest.get("section") or section,
        "relative_path": AUDIT_TARGETS["ai_action_log"],
        "path": str(path),
        "backup_path": str(backup) if backup else "",
    }


def append_stage4_zotero_writeback_plan(section: str, payload: dict[str, Any] | str, *, auth_token: str = "") -> dict[str, Any]:
    _check_write_token(auth_token)
    sec_dir = _section_dir(section)
    manifest = _load_manifest(sec_dir)
    if isinstance(payload, str):
        try:
            obj = json.loads(payload)
        except json.JSONDecodeError as exc:
            raise ValueError("payload must be a dict or valid JSON object string") from exc
    else:
        obj = payload
    if not isinstance(obj, dict):
        raise ValueError("payload must be a dict/JSON object")
    obj.setdefault("section", manifest.get("section") or section)
    obj.setdefault("section_title", manifest.get("section_title", ""))
    obj.setdefault("created_at", datetime.now().isoformat(timespec="seconds"))
    obj.setdefault("source", "stage4_mcp")
    path = sec_dir / ZOTERO_WRITEBACK_TARGETS["zotero_writeback_plan"]
    _assert_inside_section(path, sec_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    _append_action_log(sec_dir, phase="zotero_writeback", action="append_writeback_plan", target=str(path.relative_to(sec_dir)), reason=str(obj.get("reason") or obj.get("note_title") or "Zotero writeback plan"), output_file_or_plan_id=str(path.relative_to(sec_dir)), human_review="pending")
    return {
        "status": "appended",
        "section": manifest.get("section") or section,
        "relative_path": str(path.relative_to(sec_dir)),
        "path": str(path),
    }


def refresh_stage4_section_progress(section: str) -> dict[str, Any]:
    sec_dir = _section_dir(section)
    _load_manifest(sec_dir)
    return refresh_stage4_progress(sec_dir)


def _safe_refresh_stage4_progress(sec_dir: Path, manifest: dict[str, Any], *, write: bool) -> dict[str, Any]:
    try:
        return refresh_stage4_progress(sec_dir, write=write)
    except Exception as exc:
        return _fallback_stage4_progress(sec_dir, manifest, exc)


def _fallback_stage4_progress(sec_dir: Path, manifest: dict[str, Any], exc: Exception) -> dict[str, Any]:
    outputs = {name: _simple_file_status(sec_dir / rel) for name, rel in OUTPUT_TARGETS.items()}
    ordered = [outputs[k] for k in OUTPUT_TARGETS]
    if not sec_dir.exists():
        overall = "not_created"
    elif all(s == "done" for s in ordered):
        overall = "done"
    elif any(s in {"done", "in_progress"} for s in ordered):
        overall = "in_progress"
    else:
        overall = "not_started"
    return {
        "workflow_step": "stage4_07_08_09_section_draft",
        "section": manifest.get("section") or sec_dir.name,
        "section_title": manifest.get("section_title", ""),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "overall_status": overall,
        "outputs": outputs,
        "audit": {name: _simple_file_status(sec_dir / rel) for name, rel in AUDIT_TARGETS.items()},
        "queues": _safe_stage4_queue_summary(sec_dir),
        "dashboard": {},
        "evidence_closure": {},
        "workspace": str(sec_dir),
        "progress_error": {"type": type(exc).__name__, "message": str(exc)},
    }


def _safe_stage4_queue_summary(sec_dir: Path) -> dict[str, Any]:
    try:
        reconcile_stage4_evidence_closure(sec_dir)
        return summarize_stage4_queues(sec_dir)
    except Exception as exc:
        return {"error": {"type": type(exc).__name__, "message": str(exc)}}


def _simple_file_status(path: Path) -> str:
    if not path.exists():
        return "missing"
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
    except Exception:
        return "in_progress"
    if not text:
        return "missing"
    if "等待 AI 输出" in text and len(text) < 500:
        return "not_started"
    if "等待 AI 输出" in text:
        return "in_progress"
    return "done"


def _compact_stage4_progress(progress: dict[str, Any]) -> dict[str, Any]:
    """Keep MCP workspace responses small enough for remote connector gateways."""
    if not isinstance(progress, dict):
        return progress
    out = {
        "workflow_step": progress.get("workflow_step", ""),
        "section": progress.get("section", ""),
        "section_title": progress.get("section_title", ""),
        "updated_at": progress.get("updated_at", ""),
        "overall_status": progress.get("overall_status", ""),
        "outputs": progress.get("outputs", {}),
        "audit": progress.get("audit", {}),
        "queues": progress.get("queues", {}),
        "evidence_closure": progress.get("evidence_closure", {}),
        "workspace": progress.get("workspace", ""),
    }
    if progress.get("progress_error"):
        out["progress_error"] = progress.get("progress_error")
    dashboard = progress.get("dashboard") or {}
    if isinstance(dashboard, dict):
        out["dashboard"] = {
            "schema_version": dashboard.get("schema_version", ""),
            "updated_at": dashboard.get("updated_at", ""),
            "output_completion_percent": dashboard.get("output_completion_percent", 0),
            "attention_level": dashboard.get("attention_level", ""),
            "pending_total": dashboard.get("pending_total", 0),
            "phase_cards": _limit_list(dashboard.get("phase_cards"), 8),
            "risk_flags": _limit_list(dashboard.get("risk_flags"), 12),
            "next_actions": _limit_list(dashboard.get("next_actions"), 8),
            "source_files": dashboard.get("source_files", {}),
        }
    else:
        out["dashboard"] = {}
    return out


def _limit_list(value: Any, limit: int) -> list[Any]:
    if not isinstance(value, list):
        return []
    return value[:limit]


def _section_dir(section: str) -> Path:
    if not (section or "").strip():
        raise ValueError("section is required, e.g. '2.1'")
    root = stage4_root()
    sec_dir = (root / section_slug(section)).resolve()
    _assert_inside_root(sec_dir, root)
    return sec_dir


def _assert_inside_root(path: Path, root: Path) -> None:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError(f"Path escapes REVIEWFLOW_STAGE4_ROOT: {path}") from exc


def _assert_inside_section(path: Path, sec_dir: Path) -> None:
    try:
        path.resolve().relative_to(sec_dir.resolve())
    except ValueError as exc:
        raise ValueError(f"Path escapes Stage4 section workspace: {path}") from exc


def _load_manifest(sec_dir: Path) -> dict[str, Any]:
    _assert_inside_root(sec_dir, stage4_root())
    manifest_file = sec_dir / "stage4_manifest.json"
    if not manifest_file.exists():
        raise FileNotFoundError(f"Stage4 workspace manifest not found: {manifest_file}. Generate the section workspace first.")
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid stage4_manifest.json: {manifest_file}") from exc
    return manifest


def _read_json_if_exists(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _section_prefix_from_manifest_or_code(manifest: dict[str, Any], section: str) -> str:
    actual = str(manifest.get("section") or section)
    return f"SECTION_{section_slug(actual)}"


def _is_introduction_manifest_payload(manifest: dict[str, Any]) -> bool:
    section_type = str(manifest.get("special_section_type") or manifest.get("section_type") or "").strip().lower()
    section = str(manifest.get("section") or "").strip().lower()
    title = str(manifest.get("section_title") or "").strip().lower()
    return section_type == "introduction" or section in {"intro", "introduction"} or title in {"introduction", "引言"}


def _is_conclusion_manifest_payload(manifest: dict[str, Any]) -> bool:
    section_type = str(manifest.get("special_section_type") or manifest.get("section_type") or "").strip().lower()
    section = str(manifest.get("section") or "").strip().lower()
    title = str(manifest.get("section_title") or "").strip().lower()
    return (
        section_type == "conclusion_outlook"
        or section in {"conclusion", "outlook", "conclusion_outlook"}
        or ("conclusion" in title and "outlook" in title)
        or ("结论" in title and "展望" in title)
    )


def _file_key_map(section: str, prefix: str) -> dict[str, str]:
    out: dict[str, str] = {}
    out.update(OVERVIEW_TARGETS)
    out.update(OUTPUT_TARGETS)
    out.update({k: v.format(prefix=prefix) for k, v in INPUT_TARGETS.items()})
    out.update(SPECIAL_INPUT_TARGETS)
    out.update({f"prompt_{k}": v.format(prefix=prefix) for k, v in PROMPT_TARGETS.items()})
    out.update(AUDIT_TARGETS)
    out.update(ZOTERO_WRITEBACK_TARGETS)
    # Friendly aliases for output keys used in prompts.
    out["A_literature_analysis"] = OUTPUT_TARGETS["07_section_literature_analysis"]
    out["B_paragraph_outline"] = OUTPUT_TARGETS["08_paragraph_outline"]
    out["C_section_draft"] = OUTPUT_TARGETS["09_section_draft"]
    out["C_completion_report"] = OUTPUT_TARGETS["09_completion_report"]
    return out


def _resolve_file_key(section: str, file_key: str, *, manifest: dict[str, Any]) -> Path:
    sec_dir = _section_dir(section)
    prefix = _section_prefix_from_manifest_or_code(manifest, section)
    mapping = _file_key_map(section, prefix)
    key = (file_key or "").strip()
    key = OUTPUT_KEY_ALIASES.get(key, key)
    if key not in mapping:
        allowed = ", ".join(sorted(mapping))
        raise ValueError(f"Unsupported Stage4 file_key {file_key!r}. Allowed keys: {allowed}")
    return sec_dir / mapping[key]


def _canonical_output_key(output_key: str) -> str:
    key = (output_key or "").strip()
    if key not in OUTPUT_KEY_ALIASES:
        allowed = ", ".join(sorted(OUTPUT_KEY_ALIASES))
        raise ValueError(f"Unsupported output_key {output_key!r}. Allowed aliases: {allowed}")
    return OUTPUT_KEY_ALIASES[key]


def _canonical_audit_key(audit_key: str) -> str:
    key = (audit_key or "").strip()
    aliases = {
        "mcp_calls": "mcp_call_log",
        "mcp_call": "mcp_call_log",
        "evidence_gap": "evidence_gap_register",
        "evidence_gaps": "evidence_gap_register",
        "supplement_candidates": "supplement_candidate_register",
        "supplement_candidate": "supplement_candidate_register",
        "supplements": "supplement_candidate_register",
        "fulltext_requests": "fulltext_request_register",
        "fulltext_request": "fulltext_request_register",
        "fulltext": "fulltext_request_register",
        "online_todos": "online_todo_register",
        "online_todo": "online_todo_register",
        "local_todos": "online_todo_register",
    }
    key = aliases.get(key, key)
    if key not in AUDIT_CSV_KEYS:
        allowed = ", ".join(sorted(AUDIT_CSV_KEYS))
        raise ValueError(f"Unsupported audit_key {audit_key!r}. Allowed keys: {allowed}")
    return key



def _canonical_audit_markdown_key(audit_key: str) -> str:
    key = (audit_key or "").strip()
    aliases = {
        "local_ai_todo_md": "local_ai_todo",
        "local_todo": "local_ai_todo",
        "local_todos_md": "local_ai_todo",
        "step8_report": "step8_evidence_resolution_report",
        "evidence_resolution_report": "step8_evidence_resolution_report",
        "step8_evidence_report": "step8_evidence_resolution_report",
        "human_review": "human_review_checklist",
        "review_checklist": "human_review_checklist",
    }
    key = aliases.get(key, key)
    if key not in AUDIT_MARKDOWN_KEYS:
        allowed = ", ".join(sorted(AUDIT_MARKDOWN_KEYS))
        raise ValueError(f"Unsupported audit markdown key {audit_key!r}. Allowed keys: {allowed}")
    return key

def _clean_paragraph_id(paragraph_id: str) -> str:
    pid = (paragraph_id or "").strip().upper()
    if re.fullmatch(r"\d{1,3}", pid):
        pid = f"P{int(pid):02d}"
    if not re.fullmatch(r"P\d{1,3}[A-Z]?", pid):
        raise ValueError("paragraph_id must look like P01, P02, P03, or a number such as 1")
    if re.fullmatch(r"P\d", pid):
        pid = f"P0{pid[1:]}"
    return pid


def _check_write_token(auth_token: str) -> None:
    expected = os.environ.get("REVIEWFLOW_STAGE4_WRITE_TOKEN", "")
    if expected and auth_token != expected:
        raise PermissionError("Invalid or missing REVIEWFLOW_STAGE4_WRITE_TOKEN auth_token for Stage4 write tool.")


def _backup_if_needed(path: Path) -> Path | None:
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8", errors="ignore")
    if not text.strip():
        return None
    ts = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    sec_dir = _find_section_dir_for_path(path)
    rel = path.relative_to(sec_dir)
    backup = sec_dir / "04_versions" / rel.parent / f"{path.stem}.{ts}{path.suffix}"
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup)
    return backup


def _find_section_dir_for_path(path: Path) -> Path:
    root = stage4_root()
    resolved = path.resolve()
    for parent in [resolved.parent, *resolved.parents]:
        if parent.parent == root and (parent / "stage4_manifest.json").exists():
            return parent
    # Fallback: immediate child of root from relative path.
    rel = resolved.relative_to(root)
    return root / rel.parts[0]


def _read_csv_headers(path: Path) -> list[str]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        try:
            return [str(x) for x in next(reader)]
        except StopIteration:
            return []


def _read_csv_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.exists() or path.stat().st_size == 0:
        return [], []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return headers, rows


def _write_csv_rows(path: Path, headers: list[str], rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow({h: _stringify_cell(row.get(h, "")) for h in headers})


def _stringify_cell(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)



def _parse_json_object_row(row: dict[str, Any] | str) -> dict[str, Any]:
    if isinstance(row, str):
        try:
            row_obj = json.loads(row)
        except json.JSONDecodeError as exc:
            raise ValueError("row must be a dict or valid JSON object string") from exc
    else:
        row_obj = row
    if not isinstance(row_obj, dict):
        raise ValueError("row must be a dict/JSON object")
    return row_obj

def _parse_json_dict(raw: str) -> dict[str, Any]:
    try:
        obj = json.loads(raw or "{}") if raw else {}
    except json.JSONDecodeError:
        obj = {"raw_metadata": raw}
    return obj if isinstance(obj, dict) else {"raw_metadata": obj}


def _unique_strings(values: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for value in values:
        text = str(value or "").strip()
        if not text:
            continue
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(text)
    return out



def _canonical_stage4_ref_id(value: Any) -> str:
    text = str(value or "").strip().upper()
    match = re.fullmatch(r"\[?(RE\d{3,5})\]?", text)
    return match.group(1) if match else ""


def _stage4_ref_number(ref_id: str) -> int:
    canonical = _canonical_stage4_ref_id(ref_id)
    if not canonical:
        return 0
    try:
        return int(canonical[2:])
    except ValueError:
        return 0


def _normalize_stage4_title_key(value: Any) -> str:
    text = str(value or "").casefold()
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", text)


def _normalize_stage4_zotero_key(value: Any) -> str:
    return str(value or "").strip().upper()


def _zotero_key_from_metadata(metadata: dict[str, Any]) -> str:
    for key in ["zotero_key", "ZoteroKey", "item_key", "key", "zoteroItemKey"]:
        value = str(metadata.get(key) or "").strip()
        if value:
            return value
    return ""


def _global_re_registry_path(root: Path | None = None) -> Path:
    return (root or stage4_root()) / GLOBAL_RE_REGISTRY_FILENAME


@contextmanager
def _global_re_registry_lock(root: Path):
    lock_path = root / f".{GLOBAL_RE_REGISTRY_FILENAME}.lock"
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


def _stage4_global_scan_dirs(root: Path) -> list[Path]:
    active_rels = ["01_inputs", "03_outputs", "05_audit", "06_zotero_writeback"]
    dirs: list[Path] = []
    if not root.exists():
        return dirs
    for child in sorted(p for p in root.iterdir() if p.is_dir()):
        for rel in active_rels:
            path = child / rel
            if path.exists():
                dirs.append(path)
    return dirs


def _extract_stage4_refs(text: str) -> list[str]:
    return [_canonical_stage4_ref_id(match.group(0)) for match in re.finditer(r"\[?\bRE\d{3,5}\b\]?", text, flags=re.I)]


def _stage4_row_value(row: dict[str, Any], names: list[str]) -> str:
    lowered = {str(k).casefold(): v for k, v in row.items()}
    for name in names:
        if name in row and str(row.get(name) or "").strip():
            return str(row.get(name) or "").strip()
        value = lowered.get(name.casefold())
        if str(value or "").strip():
            return str(value).strip()
    return ""


def _stage4_ref_from_row(row: dict[str, Any]) -> str:
    for name in ["normalized_ref_id", "ref_id", "reference_id", "编号"]:
        value = _stage4_row_value(row, [name])
        ref_id = _canonical_stage4_ref_id(value)
        if ref_id:
            return ref_id
    return ""


def _stage4_doi_from_row(row: dict[str, Any]) -> str:
    for name in ["doi", "DOI", "ref_or_doi", "target_ref_or_doi"]:
        doi = _normalize_doi_for_stage4(_stage4_row_value(row, [name]))
        if doi:
            return doi
    return ""


def _stage4_title_from_row(row: dict[str, Any]) -> str:
    return _stage4_row_value(row, ["title", "Title", "标题", "paper_title", "name"])


def _stage4_zotero_key_from_row(row: dict[str, Any]) -> str:
    return _stage4_row_value(row, ["zotero_key", "ZoteroKey", "item_key", "key"])


def _stage4_ref_record(
    *,
    ref_id: str,
    doi: str = "",
    title: str = "",
    zotero_key: str = "",
    origin_section: str = "",
    source: str = "",
    status: str = "discovered",
) -> dict[str, str]:
    return {
        "ref_id": _canonical_stage4_ref_id(ref_id),
        "doi": _normalize_doi_for_stage4(doi),
        "title": str(title or "").strip(),
        "zotero_key": str(zotero_key or "").strip(),
        "origin_section": str(origin_section or "").strip(),
        "assigned_at": "",
        "status": status,
        "_source": source,
    }


def _stage4_record_identity_matches(record: dict[str, Any], *, doi: str = "", title: str = "", zotero_key: str = "") -> bool:
    wanted_doi = _normalize_doi_for_stage4(doi)
    record_doi = _normalize_doi_for_stage4(str(record.get("doi") or ""))
    if wanted_doi and record_doi and wanted_doi.casefold() == record_doi.casefold():
        return True
    wanted_key = _normalize_stage4_zotero_key(zotero_key)
    record_key = _normalize_stage4_zotero_key(record.get("zotero_key") or "")
    if wanted_key and record_key and wanted_key == record_key:
        return True
    wanted_title = _normalize_stage4_title_key(title)
    record_title = _normalize_stage4_title_key(record.get("title") or "")
    return bool(wanted_title and record_title and wanted_title == record_title)


def _stage4_record_has_identity(record: dict[str, Any]) -> bool:
    return bool(
        _normalize_doi_for_stage4(str(record.get("doi") or ""))
        or _normalize_stage4_zotero_key(record.get("zotero_key") or "")
        or _normalize_stage4_title_key(record.get("title") or "")
    )


def _stage4_record_identity_compatible_for_ref_id(
    record: dict[str, Any],
    *,
    doi: str = "",
    title: str = "",
    zotero_key: str = "",
) -> bool:
    wanted_doi = _normalize_doi_for_stage4(doi)
    record_doi = _normalize_doi_for_stage4(str(record.get("doi") or ""))
    if wanted_doi and record_doi:
        return wanted_doi.casefold() == record_doi.casefold()

    wanted_key = _normalize_stage4_zotero_key(zotero_key)
    record_key = _normalize_stage4_zotero_key(record.get("zotero_key") or "")
    if wanted_key and record_key:
        return wanted_key == record_key

    wanted_title = _normalize_stage4_title_key(title)
    record_title = _normalize_stage4_title_key(record.get("title") or "")
    if wanted_title and record_title:
        return wanted_title == record_title

    return False


def _collect_stage4_csv_records(path: Path, root: Path) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    try:
        _headers, rows = _read_csv_rows(path)
    except Exception:
        return records
    for row in rows:
        ref_id = _stage4_ref_from_row(row)
        if not ref_id:
            continue
        records.append(
            _stage4_ref_record(
                ref_id=ref_id,
                doi=_stage4_doi_from_row(row),
                title=_stage4_title_from_row(row),
                zotero_key=_stage4_zotero_key_from_row(row),
                origin_section=_stage4_section_for_scanned_path(path, root),
                source=str(path.relative_to(root)),
            )
        )
    return records


def _collect_stage4_json_records(path: Path, root: Path) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    try:
        if path.suffix.lower() == ".jsonl":
            objects = []
            for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
                if not line.strip().startswith("{"):
                    continue
                try:
                    objects.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        else:
            parsed = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
            objects = parsed if isinstance(parsed, list) else [parsed]
    except Exception:
        return records
    for obj in objects:
        if not isinstance(obj, dict):
            continue
        flat = dict(obj)
        stage4 = obj.get("stage4")
        if isinstance(stage4, dict):
            flat.update({k: v for k, v in stage4.items() if k not in flat or not flat.get(k)})
        target = obj.get("target")
        if isinstance(target, dict):
            flat.update({k: v for k, v in target.items() if k not in flat or not flat.get(k)})
        metadata = obj.get("metadata")
        if isinstance(metadata, dict):
            flat.update({k: v for k, v in metadata.items() if k not in flat or not flat.get(k)})
        ref_id = _stage4_ref_from_row(flat)
        if not ref_id:
            continue
        records.append(
            _stage4_ref_record(
                ref_id=ref_id,
                doi=_stage4_doi_from_row(flat),
                title=_stage4_title_from_row(flat),
                zotero_key=_stage4_zotero_key_from_row(flat),
                origin_section=str(flat.get("section") or _stage4_section_for_scanned_path(path, root)),
                source=str(path.relative_to(root)),
            )
        )
    return records


def _stage4_section_for_scanned_path(path: Path, root: Path) -> str:
    try:
        rel = path.relative_to(root)
    except ValueError:
        return ""
    return rel.parts[0] if rel.parts else ""


def _collect_zotero_ref_records(root: Path) -> tuple[list[dict[str, str]], list[str]]:
    records: list[dict[str, str]] = []
    warnings: list[str] = []
    index_path = zotero_index_path()
    if not index_path.exists():
        warnings.append(f"zotero_index_missing:{index_path}")
        return records, warnings
    try:
        conn = sqlite3.connect(str(index_path))
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute(
                """
                SELECT i.key, i.title, i.doi, i.item_type, it.tag
                FROM item_tags it
                LEFT JOIN items i ON i.key = it.item_key
                WHERE it.tag LIKE 'RE%' OR it.tag LIKE '[RE%'
                """
            ).fetchall()
        finally:
            conn.close()
    except Exception as exc:
        warnings.append(f"zotero_index_scan_failed:{exc}")
        return records, warnings
    for row in rows:
        ref_id = _canonical_stage4_ref_id(row["tag"])
        if not ref_id:
            continue
        if str(row["item_type"] or "") in {"note", "attachment"}:
            continue
        records.append(
            _stage4_ref_record(
                ref_id=ref_id,
                doi=str(row["doi"] or ""),
                title=str(row["title"] or ""),
                zotero_key=str(row["key"] or ""),
                origin_section="zotero",
                source=f"zotero_index:{index_path}",
                status="zotero_tag",
            )
        )
    return records, warnings


def _collect_stage4_global_ref_state(root: Path) -> dict[str, Any]:
    records: list[dict[str, str]] = []
    occupied_refs: set[str] = set()
    max_ref_num = 0
    suffixes = {".md", ".csv", ".json", ".jsonl", ".txt"}
    registry = _global_re_registry_path(root)
    scan_files: list[Path] = []
    if registry.exists():
        scan_files.append(registry)
    for base in _stage4_global_scan_dirs(root):
        for path in base.rglob("*"):
            if path.is_file() and path.suffix.lower() in suffixes:
                scan_files.append(path)
    for path in scan_files:
        try:
            data = path.read_text(encoding="utf-8", errors="ignore")[:2_000_000]
        except Exception:
            data = ""
        for ref_id in _extract_stage4_refs(data):
            if ref_id:
                occupied_refs.add(ref_id)
                max_ref_num = max(max_ref_num, _stage4_ref_number(ref_id))
        if path.suffix.lower() == ".csv":
            records.extend(_collect_stage4_csv_records(path, root))
        elif path.suffix.lower() in {".json", ".jsonl"}:
            records.extend(_collect_stage4_json_records(path, root))
    zotero_records, warnings = _collect_zotero_ref_records(root)
    for record in zotero_records:
        ref_id = record["ref_id"]
        occupied_refs.add(ref_id)
        max_ref_num = max(max_ref_num, _stage4_ref_number(ref_id))
    records.extend(zotero_records)
    return {
        "records": records,
        "occupied_refs": occupied_refs,
        "max_ref_num": max_ref_num,
        "warnings": warnings,
    }


def _matching_stage4_ref_record(state: dict[str, Any], *, doi: str = "", title: str = "", zotero_key: str = "") -> dict[str, str] | None:
    for record in state.get("records") or []:
        ref_id = _canonical_stage4_ref_id(record.get("ref_id"))
        if ref_id and _stage4_record_identity_matches(record, doi=doi, title=title, zotero_key=zotero_key):
            return record
    return None


def _ref_id_conflicts_with_stage4_identity(
    state: dict[str, Any],
    ref_id: str,
    *,
    doi: str = "",
    title: str = "",
    zotero_key: str = "",
    include_identityless_occupied: bool = True,
) -> dict[str, str] | None:
    canonical = _canonical_stage4_ref_id(ref_id)
    if not canonical:
        return None
    matching_identity_seen = False
    identityless_record: dict[str, str] | None = None
    for record in state.get("records") or []:
        if _canonical_stage4_ref_id(record.get("ref_id")) != canonical:
            continue
        if _stage4_record_identity_compatible_for_ref_id(record, doi=doi, title=title, zotero_key=zotero_key):
            matching_identity_seen = True
            continue
        if _stage4_record_has_identity(record):
            return record
        if identityless_record is None:
            identityless_record = record
    if include_identityless_occupied and not matching_identity_seen:
        if identityless_record is not None:
            return identityless_record
        if canonical in (state.get("occupied_refs") or set()):
            return _stage4_ref_record(ref_id=canonical, source="stage4_text_or_zotero_tag_without_identity")
    return None


def _upsert_global_re_registry_row(root: Path, row: dict[str, Any]) -> None:
    path = _global_re_registry_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    headers, rows = _read_csv_rows(path)
    headers = headers or list(GLOBAL_RE_REGISTRY_HEADERS)
    for header in GLOBAL_RE_REGISTRY_HEADERS:
        if header not in headers:
            headers.append(header)
    clean_row = {h: _stringify_cell(row.get(h, "")) for h in headers}
    match_idx: int | None = None
    for i, existing in enumerate(rows):
        if _stage4_record_identity_matches(existing, doi=clean_row.get("doi", ""), title=clean_row.get("title", ""), zotero_key=clean_row.get("zotero_key", "")):
            match_idx = i
            break
        if clean_row.get("ref_id") and _canonical_stage4_ref_id(existing.get("ref_id")) == clean_row.get("ref_id"):
            match_idx = i
            break
    if match_idx is None:
        rows.append(clean_row)
    else:
        merged = dict(rows[match_idx])
        for key, value in clean_row.items():
            if key in {"assigned_at", "origin_section"} and merged.get(key):
                continue
            if value or not merged.get(key):
                merged[key] = value
        rows[match_idx] = merged
    _write_csv_rows(path, headers, rows)


def _find_stage4_global_ref_id(sec_dir: Path, *, doi: str = "", title: str = "", zotero_key: str = "") -> str:
    root = stage4_root()
    _assert_inside_root(sec_dir, root)
    state = _collect_stage4_global_ref_state(root)
    match = _matching_stage4_ref_record(state, doi=doi, title=title, zotero_key=zotero_key)
    return _canonical_stage4_ref_id(match.get("ref_id")) if match else ""


def _allocate_stage4_global_ref_id(
    sec_dir: Path,
    *,
    doi: str = "",
    title: str = "",
    zotero_key: str = "",
    requested_ref_id: str = "",
) -> dict[str, Any]:
    root = stage4_root()
    _assert_inside_root(sec_dir, root)
    registry = _global_re_registry_path(root)
    with _global_re_registry_lock(root):
        state = _collect_stage4_global_ref_state(root)
        requested = _canonical_stage4_ref_id(requested_ref_id)
        match = _matching_stage4_ref_record(state, doi=doi, title=title, zotero_key=zotero_key)
        status = "reused_existing_ref"
        source = ""
        if match:
            ref_id = _canonical_stage4_ref_id(match.get("ref_id"))
            source = str(match.get("_source") or "")
            conflict = _ref_id_conflicts_with_stage4_identity(
                state,
                ref_id,
                doi=doi,
                title=title,
                zotero_key=zotero_key,
                include_identityless_occupied=False,
            )
            if conflict:
                raise ValueError(
                    "Matched normalized_ref_id conflicts with an existing global RE id binding: "
                    f"{ref_id} is already used by "
                    f"{conflict.get('doi') or conflict.get('title') or conflict.get('zotero_key') or conflict.get('_source') or 'another record'}."
                )
        else:
            if requested:
                conflict = _ref_id_conflicts_with_stage4_identity(
                    state,
                    requested,
                    doi=doi,
                    title=title,
                    zotero_key=zotero_key,
                )
                if conflict:
                    raise ValueError(
                        "Requested normalized_ref_id conflicts with an existing global RE id: "
                        f"{requested} is already used by {conflict.get('doi') or conflict.get('title') or conflict.get('zotero_key') or conflict.get('_source') or 'another record'}."
                    )
                ref_id = requested
                status = "accepted_requested_ref"
            else:
                ref_id = f"RE{int(state.get('max_ref_num') or 0) + 1:03d}"
                status = "assigned_new_global_ref"
        row = {
            "ref_id": ref_id,
            "doi": _normalize_doi_for_stage4(doi),
            "title": str(title or "").strip(),
            "zotero_key": str(zotero_key or "").strip(),
            "origin_section": str((match or {}).get("origin_section") or _section_slug_from_dir(sec_dir)),
            "assigned_at": datetime.now().isoformat(timespec="seconds"),
            "status": "active",
        }
        _upsert_global_re_registry_row(root, row)
        return {
            "ref_id": ref_id,
            "status": status,
            "source": source,
            "registry_path": str(registry),
            "max_ref_before": int(state.get("max_ref_num") or 0),
            "warnings": state.get("warnings") or [],
        }


def _section_slug_from_dir(sec_dir: Path) -> str:
    try:
        manifest = _read_json_if_exists(sec_dir / "stage4_manifest.json")
        if manifest.get("section"):
            return str(manifest.get("section"))
    except Exception:
        pass
    return sec_dir.name


def _next_stage4_normalized_ref_id(sec_dir: Path) -> str:
    """Allocate the next global [REXXX] id for an adopted Stage4 supplement.

    This does not edit the upstream Step 06 classification table. It scans all
    Stage4 section workspaces and Zotero RE tags before assigning a new formal
    citation id, so separate sections cannot reuse the same RE number.
    """
    return _allocate_stage4_global_ref_id(sec_dir)["ref_id"]

def _normalize_doi_for_stage4(value: str) -> str:
    text = str(value or "").strip()
    text = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", text, flags=re.I)
    text = re.sub(r"^doi:\s*", "", text, flags=re.I).strip()
    return text if re.match(r"^10\.\d{4,9}/\S+$", text, flags=re.I) else ""


def _stage4_target_tags(
    section: str,
    tags: list[str],
    *,
    relation_to_section: str = "",
    core_relevance: str = "",
    directness: str = "",
    fulltext_requirement: str = "",
    must_fetch_before_step9: str = "",
) -> list[str]:
    """Normalize Stage4 Zotero tags and preserve the Step06 #/## convention."""
    actual = str(section or "").strip()
    direct_tag = f"#{actual}" if actual else ""
    indirect_tag = f"##{actual}" if actual else ""
    placeholder_tags = {
        "section",
        "#section",
        "##section",
        "stage4:section",
        "stage4:#section",
        "stage4:##section",
        "section:section",
        "section:#section",
        "section:##section",
    }
    out: list[str] = []
    for raw in tags:
        tag = str(raw or "").strip()
        if not tag or tag.lower() in placeholder_tags:
            continue
        ref_tag = _canonical_stage4_ref_id(tag)
        if ref_tag:
            tag = ref_tag
        if tag in {"{section}", "#{section}", "##{section}", "stage4:{section}", "section:{section}"}:
            continue
        if actual and tag in {actual, f"section:{actual}"}:
            continue
        out.append(tag)
    if actual and direct_tag not in out and indirect_tag not in out:
        out.append(_stage4_relation_tag(actual, relation_to_section=relation_to_section, core_relevance=core_relevance, directness=directness, fulltext_requirement=fulltext_requirement, must_fetch_before_step9=must_fetch_before_step9))
    if actual:
        out.append(f"stage4:{actual}")
    return _unique_strings(out)


def _stage4_relation_tag(
    section: str,
    *,
    relation_to_section: str = "",
    core_relevance: str = "",
    directness: str = "",
    fulltext_requirement: str = "",
    must_fetch_before_step9: str = "",
) -> str:
    direct_tokens = ["core_direct", "direct", "core", "primary", "直接", "核心", "required", "blocks_step9", "must_fetch", "blocking"]
    indirect_tokens = ["supporting", "context", "indirect", "secondary", "background", "comparison", "recommended", "optional", "间接", "背景", "对比", "次要"]
    values = [relation_to_section, core_relevance, directness, fulltext_requirement, must_fetch_before_step9]
    if any(_stage4_field_has_relation_token(value, direct_tokens) for value in values):
        return f"#{section}"
    if any(_stage4_field_has_relation_token(value, indirect_tokens) for value in values):
        return f"##{section}"
    return f"#{section}"


def _stage4_field_has_relation_token(value: str, tokens: list[str]) -> bool:
    text = str(value or "").strip().lower()
    if not text:
        return False
    word_list = [part for part in re.split(r"[^a-z0-9\u4e00-\u9fff]+", text) if part]
    words = set(word_list)
    normalized_text = " ".join(word_list)
    for token in tokens:
        token_l = token.lower()
        if re.search(r"[\u4e00-\u9fff]", token_l):
            if token_l in text:
                return True
            continue
        if "_" in token_l:
            if token_l in text:
                return True
            normalized = token_l.replace("_", " ")
            if normalized in normalized_text:
                return True
            continue
        if token_l in words:
            return True
    return False



def _fulltext_route_policy_for_request(*, doi: str, publisher_hint: str = "") -> str:
    hint = (publisher_hint or "").lower()
    doi_l = (doi or "").lower()
    if "elsevier" in hint or "sciencedirect" in hint or doi_l.startswith("10.1016/"):
        return "sciencedirect_mcp_api_first_then_resolver_queue_then_browser"
    return "zotero_first_then_publisher_api_direct_oa_crossref_queue_then_browser"


def _manual_fulltext_supply_instruction(*, doi: str, title: str = "", route_policy: str = "") -> str:
    article = doi or title or "this paper"
    if "sciencedirect" in (route_policy or "").lower():
        return (
            f"If Zotero and ScienceDirect MCP/API fail for {article}, manually add the PDF to the matching current-project Zotero item "
            "or place it in a current MCP/local-directory-readable attachment/fulltext location. Then rerun the local evidence Step 8, read the PDF text, "
            "call stage4_mark_fulltext_used or record the equivalent read state, and refresh Stage4 progress. In remote_mcp mode, do not rely on a local AI-client Mac copy."
        )
    return (
        f"If Zotero/direct/API/OA/Crossref/browser fallback cannot fetch {article}, manually add the PDF to the matching current-project Zotero item "
        "or place it in a current MCP/local-directory-readable attachment/fulltext location. Then rerun Step 8, read the PDF text, "
        "call stage4_mark_fulltext_used or record the equivalent read state, and refresh Stage4 progress. In remote_mcp mode, do not rely on a local AI-client Mac copy."
    )

def _library_ops_root_arg() -> str | None:
    return os.environ.get("REVIEWFLOW_PLAN_QUEUE_DIR") or None


def _build_ai_section_note(*, section: str, section_title: str, paragraph_id: str, title: str, doi: str, support_claim: str, why_needed: str, evidence_access: str, confidence: str, human_review: str) -> str:
    lines = [
        "AI章节分类记录",
        f"Section: {section} {section_title}".strip(),
        f"Paragraph: {paragraph_id or 'not specified'}",
        f"Title: {title}",
        f"DOI: {doi or 'not available'}",
        "AI decision: adopted_for_current_draft",
        f"Evidence access: {evidence_access or 'not specified'}",
        f"Supporting claim: {support_claim or 'not specified'}",
        f"Why needed: {why_needed or 'not specified'}",
        f"Confidence: {confidence or 'not specified'}",
        f"Human review: {human_review or 'not_required_unless_flagged'}",
    ]
    return "\n".join(lines).strip()


def _upsert_csv_row(path: Path, row_obj: dict[str, Any], *, key_fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _backup_if_needed(path)
    row_obj = {str(k): _stringify_cell(v) for k, v in row_obj.items()}
    headers, rows = _read_csv_rows(path)
    if not headers:
        headers = list(row_obj.keys())
    for key in row_obj:
        if key not in headers:
            headers.append(key)
    match_idx: int | None = None
    for i, row in enumerate(rows):
        for key in key_fields:
            val = str(row_obj.get(key, "")).strip()
            if val and str(row.get(key, "")).strip().lower() == val.lower():
                match_idx = i
                break
        if match_idx is not None:
            break
    if match_idx is None:
        rows.append(row_obj)
    else:
        merged = dict(rows[match_idx])
        for key, val in row_obj.items():
            if val != "":
                merged[key] = val
            elif key not in merged:
                merged[key] = ""
        rows[match_idx] = merged
    _write_csv_rows(path, headers, rows)


def _append_action_log(sec_dir: Path, *, phase: str, action: str, target: str = "", reason: str = "", output_file_or_plan_id: str = "", human_review: str = "pending") -> None:
    path = sec_dir / AUDIT_TARGETS["ai_action_log"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(
            "# AI action log\n\n| time | phase | action | target | reason | output_file_or_plan_id | human_review |\n|---|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    row = [
        datetime.now().isoformat(timespec="seconds"),
        phase,
        action,
        target,
        reason,
        output_file_or_plan_id,
        human_review,
    ]
    escaped = [str(x).replace("\n", " ").replace("|", "/") for x in row]
    with path.open("a", encoding="utf-8") as f:
        f.write("| " + " | ".join(escaped) + " |\n")
