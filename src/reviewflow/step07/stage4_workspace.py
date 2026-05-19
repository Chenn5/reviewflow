from __future__ import annotations

import csv
import json
import os
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from reviewflow.step10.common import clean_text, parse_outline, split_sections
from reviewflow.step07.section_pack import (
    _candidate_rows_for_section,
    _merge_library_and_classification,
    section_prefix,
    section_slug,
)

STAGE4_WORKFLOW_STEP = "stage4_07_08_09_section_draft"
PLACEHOLDER_MARKER = "等待 AI 输出"

OUTPUT_TARGETS = {
    # Filenames keep 07/08/09 for compatibility with existing prompt templates and tests,
    # but UI/docs should present them as subphases inside one section-writing workspace.
    "07_section_literature_analysis": "03_outputs/07_section_literature_analysis.md",
    "08_paragraph_outline": "03_outputs/08_paragraph_outline.md",
    "09_section_draft": "03_outputs/09_section_draft.md",
    "09_completion_report": "03_outputs/09_section_completion_report.md",
}

OUTPUT_DISPLAY_NAMES = {
    "07_section_literature_analysis": "A 文献分析",
    "08_paragraph_outline": "B 段落大纲",
    "09_section_draft": "C section 初稿",
    "09_completion_report": "C 完成报告",
}

AUDIT_TARGETS = {
    "ai_action_log": "05_audit/AI_ACTION_LOG.md",
    "mcp_call_log": "05_audit/mcp_call_log.csv",
    "evidence_gap_register": "05_audit/evidence_gap_register.csv",
    "supplement_candidate_register": "05_audit/supplement_candidate_register.csv",
    "fulltext_request_register": "05_audit/fulltext_request_register.csv",
    "online_todo_register": "05_audit/online_todo_register.csv",
    "evidence_closure_todo_register": "05_audit/evidence_closure_todo_register.csv",
    "step8_evidence_resolution_report": "05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md",
    "local_ai_todo": "05_audit/LOCAL_AI_TODO.md",
    "human_review_checklist": "05_audit/human_review_checklist.md",
}


EVIDENCE_CLOSURE_TODO_HEADERS = [
    "task_id", "task_type", "paragraph_id", "target_ref_or_doi", "title", "source_register",
    "source_key", "required_path", "blocking_level", "status", "resolved_by", "resolved_at",
    "related_plan_id", "evidence_state", "next_action", "manual_instruction", "source_file",
    "ui_primary_action", "ui_manual_pdf_enabled", "ui_manual_supp_sync_enabled", "ui_copy_ai_enabled",
]

PROMPT_TARGETS = {
    "master": "02_ai_prompts/{prefix}_AI_MASTER_PROMPT.md",
    "step07": "02_ai_prompts/{prefix}_07_SECTION_ANALYSIS_PROMPT.md",
    "step08": "02_ai_prompts/{prefix}_08_PARAGRAPH_OUTLINE_PROMPT.md",
    "step09": "02_ai_prompts/{prefix}_09_PARAGRAPH_WRITING_PROMPT_TEMPLATE.md",
    "protocol": "02_ai_prompts/{prefix}_MCP_ZOTERO_PROTOCOL.md",
    "online_roundtrip": "02_ai_prompts/{prefix}_ONLINE_ROUNDTRIP_PROMPT.md",
    "local_evidence_resolver": "02_ai_prompts/{prefix}_LOCAL_EVIDENCE_RESOLVER_PROMPT.md",
    "local_mcp_execution": "02_ai_prompts/{prefix}_LOCAL_MCP_EXECUTION_PROMPT.md",
    "local_directory_execution": "02_ai_prompts/{prefix}_LOCAL_DIRECTORY_EXECUTION_PROMPT.md",
    "collaboration_skill": "02_ai_prompts/{prefix}_STAGE4_COLLABORATION_SKILL.md",
}


@dataclass(frozen=True)
class Stage4WorkspaceResult:
    section: str
    section_title: str
    section_dir: Path
    master_prompt_file: Path
    manifest_file: Path
    progress_file: Path
    selected_count: int
    candidate_count: int
    omitted_count: int


def make_stage4_workspace(
    outline_path: str | Path,
    library_path: str | Path,
    classification_path: str | Path,
    outdir: str | Path,
    *,
    section: str,
    sheet: str | int | None = None,
    include_indirect: bool = True,
    max_papers: int = 120,
    min_confidence: float | None = None,
    topic: str | None = None,
    writing_language: str = "English",
    min_paragraph_refs: int = 4,
    mcp_profile: str = "local_or_public",
    target_collection: str | None = None,
) -> Stage4WorkspaceResult:
    """Create a Stage 4 section-drafting workspace.

    Inside each section workspace, compatible output filenames still use 07/08/09
    to map back to the guidance, but the UI treats them as A/B/C subphases.
    This is intentionally not an upload/download pack. It is a local workspace
    that gives an online/offline AI a clear MCP + Zotero protocol while keeping
    every output, evidence gap, fulltext request and Zotero writeback plan in a
    deterministic folder.
    """
    outline_path = Path(outline_path)
    library_path = Path(library_path)
    classification_path = Path(classification_path)
    sections = parse_outline(outline_path)
    if section not in sections:
        raise ValueError(f"章节号 {section} 不在大纲中。可用章节：{', '.join(sections)}")

    outline_text = outline_path.read_text(encoding="utf-8")
    topic_text = topic or _first_nonempty_line(outline_text) or "未指定综述题目"
    all_papers = _merge_library_and_classification(library_path, classification_path, sheet=sheet)
    candidates = _candidate_rows_for_section(
        all_papers,
        section,
        include_indirect=include_indirect,
        min_confidence=min_confidence,
    )
    selected = candidates if max_papers <= 0 else candidates[:max_papers]
    omitted = [] if max_papers <= 0 else candidates[max_papers:]
    for i, paper in enumerate(selected, start=1):
        paper["节内序号"] = i

    out_root = Path(outdir)
    sec_dir = out_root / section_slug(section)
    for rel in [
        "00_overview",
        "01_inputs",
        "02_ai_prompts",
        "03_outputs/09_paragraphs",
        "04_versions",
        "05_audit",
        "06_zotero_writeback",
    ]:
        (sec_dir / rel).mkdir(parents=True, exist_ok=True)

    prefix = section_prefix(section)
    run_id = f"STAGE4_{section_slug(section)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    section_title = sections[section]

    _write_inputs(sec_dir, prefix, outline_text, section, section_title, sections, selected, candidates, omitted)
    _write_output_placeholders(sec_dir, section, section_title)
    _write_audit_placeholders(sec_dir, section, section_title, min_paragraph_refs)
    _write_zotero_writeback_template(sec_dir, section, section_title, target_collection)
    prompt_paths = _write_prompts(
        sec_dir,
        prefix,
        run_id,
        topic_text,
        outline_text,
        section,
        section_title,
        selected,
        include_indirect=include_indirect,
        writing_language=writing_language,
        min_paragraph_refs=min_paragraph_refs,
        mcp_profile=mcp_profile,
        target_collection=target_collection,
    )

    manifest = {
        "workflow_step": STAGE4_WORKFLOW_STEP,
        "run_id": run_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "topic": topic_text,
        "section": section,
        "section_title": section_title,
        "outline_file": str(outline_path),
        "library_file": str(library_path),
        "classification_file": str(classification_path),
        "sheet": sheet or "",
        "include_indirect": include_indirect,
        "max_papers": max_papers,
        "min_confidence": min_confidence,
        "writing_language": writing_language,
        "min_paragraph_refs": min_paragraph_refs,
        "mcp_profile": mcp_profile,
        "target_collection": target_collection or "",
        "candidate_count": len(candidates),
        "selected_count": len(selected),
        "omitted_count": len(omitted),
        "selected_refs": [p.get("编号", "") for p in selected],
        "selected_zotero_keys": {p.get("编号", ""): p.get("ZoteroKey", "") for p in selected},
        "selected_dois": sorted({clean_text(p.get("DOI", "")) for p in selected if clean_text(p.get("DOI", ""))}),
        "prompts": {k: str(v) for k, v in prompt_paths.items()},
        "outputs": OUTPUT_TARGETS,
        "audit_files": AUDIT_TARGETS,
        "stage4_mcp_file_tools": {
            "read": ["stage4_get_workspace", "stage4_read_context", "stage4_read_file", "stage4_read_paragraph"],
            "write_outputs": ["stage4_write_output", "stage4_write_paragraph"],
            "write_audit": ["stage4_append_audit_row", "stage4_upsert_audit_row", "stage4_write_audit_markdown", "stage4_append_action_log", "stage4_append_zotero_writeback_plan"],
            "ai_decision_and_auto_sync": ["stage4_accept_supplement_for_draft", "stage4_request_fulltext_for_draft", "stage4_mark_fulltext_used"],
            "refresh": "stage4_refresh_progress",
            "execution_routes": ["remote_mcp", "local_mcp", "local_directory"],
            "security": "MCP writes are restricted to REVIEWFLOW_STAGE4_ROOT and this section workspace; local_directory mode may edit only this section workspace whitelist and must refresh with reviewflow-step07 stage4-progress.",
        },
    }
    manifest_file = sec_dir / "stage4_manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    _write_dashboard(sec_dir, section, section_title, topic_text, selected, candidates, omitted)
    progress = refresh_stage4_progress(sec_dir)
    progress_file = sec_dir / "stage4_progress.json"
    _write_root_index_if_possible(out_root, outline_path, library_path, classification_path, sheet, include_indirect)

    return Stage4WorkspaceResult(
        section=section,
        section_title=section_title,
        section_dir=sec_dir,
        master_prompt_file=prompt_paths["master"],
        manifest_file=manifest_file,
        progress_file=progress_file if progress_file.exists() else sec_dir / "stage4_progress.json",
        selected_count=len(selected),
        candidate_count=len(candidates),
        omitted_count=len(omitted),
    )


def make_all_stage4_workspaces(
    outline_path: str | Path,
    library_path: str | Path,
    classification_path: str | Path,
    outdir: str | Path,
    *,
    sheet: str | int | None = None,
    include_indirect: bool = True,
    max_papers: int = 120,
    min_confidence: float | None = None,
    topic: str | None = None,
    writing_language: str = "English",
    min_paragraph_refs: int = 4,
    mcp_profile: str = "local_or_public",
    target_collection: str | None = None,
) -> list[Stage4WorkspaceResult]:
    results: list[Stage4WorkspaceResult] = []
    for section in parse_outline(outline_path):
        results.append(
            make_stage4_workspace(
                outline_path,
                library_path,
                classification_path,
                outdir,
                section=section,
                sheet=sheet,
                include_indirect=include_indirect,
                max_papers=max_papers,
                min_confidence=min_confidence,
                topic=topic,
                writing_language=writing_language,
                min_paragraph_refs=min_paragraph_refs,
                mcp_profile=mcp_profile,
                target_collection=target_collection,
            )
        )
    return results


def build_stage4_index(
    outline_path: str | Path,
    library_path: str | Path,
    classification_path: str | Path,
    outdir: str | Path,
    *,
    sheet: str | int | None = None,
    include_indirect: bool = True,
) -> Path:
    sections = parse_outline(outline_path)
    papers = _merge_library_and_classification(library_path, classification_path, sheet=sheet)
    rows: list[dict[str, Any]] = []
    out_root = Path(outdir)
    for code, title in sections.items():
        direct_count = sum(1 for p in papers if code in split_sections(p.get("最直接相关章节", "")))
        indirect_count = sum(1 for p in papers if code in split_sections(p.get("间接相关章节", "")))
        workspace = out_root / section_slug(code)
        progress = refresh_stage4_progress(workspace, write=False) if workspace.exists() else {}
        pending = (progress.get("queues") or {}).get("pending_work") or {}
        rows.append(
            {
                "章节号": code,
                "章节标题": title,
                "直接文献数": direct_count,
                "间接文献数": indirect_count,
                "合计候选数": direct_count + (indirect_count if include_indirect else 0),
                "工作区": str(workspace),
                "工作区状态": progress.get("overall_status", "not_created"),
                "A文献分析": progress.get("outputs", {}).get("07_section_literature_analysis", "not_created"),
                "B段落大纲": progress.get("outputs", {}).get("08_paragraph_outline", "not_created"),
                "C章节初稿": progress.get("outputs", {}).get("09_section_draft", "not_created"),
                "C完成报告": progress.get("outputs", {}).get("09_completion_report", "not_created"),
                "证据缺口待处理": pending.get("open_evidence_gaps", 0),
                "补文献AI未决/待查": pending.get("proposed_supplements", 0),
                "补文献已采用同步中": pending.get("accepted_or_used_supplements_pending_zotero", 0),
                "全文请求待获取": pending.get("pending_fulltext_requests", 0),
                "线上待本地处理": pending.get("pending_online_local_todos", 0),
                "Zotero同步队列中": pending.get("pending_zotero_writeback_plans", 0),
                "最后刷新": progress.get("updated_at", ""),
            }
        )
    out = out_root / "stage4_sections_index.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig")
    return out


OPEN_QUEUE_STATUSES = {"", "open", "pending", "proposed", "candidate", "requested", "planned", "plan_created", "todo", "needs_action", "needs_review", "queued", "queued_for_watcher", "watcher_queued", "waiting_for_watcher", "in_progress", "auto_sync_pending", "manual_pdf_attached_needs_ai_read", "local_ai_read_required", "browser_login_needed", "waiting_for_human_browser_login", "failed_needs_manual_supply", "manual_zotero_sync_needed", "manual_zotero_synced_needs_verification", "fetched_needs_ai_read", "ai_read_required"}
RESOLVED_QUEUE_STATUSES = {"resolved", "closed", "done", "fetched", "downloaded", "available", "used", "used_in_current_draft", "accepted_for_draft", "synced", "applied"}
REJECTED_QUEUE_STATUSES = {"rejected", "reject", "duplicate", "deferred", "defer", "not_needed", "failed", "error"}


def reconcile_stage4_evidence_closure(section_dir: str | Path) -> dict[str, Any]:
    """Reconcile Stage4 evidence-closure registers from AI, manual, and watcher paths.

    Refreshing progress should not merely count stale rows. This function reads
    library-ops status files and updates the Stage4 audit registers so tasks
    finished by the local AI, by a human manual supply/sync, or by the watcher
    are reflected as resolved/needs_next_action before dashboard generation.
    """
    sec_dir = Path(section_dir)
    if not sec_dir.exists():
        return {"changed": False, "updates": []}
    audit = sec_dir / "05_audit"
    updates: list[str] = []

    supp_path = audit / "supplement_candidate_register.csv"
    supp_rows = _read_csv_dicts(supp_path)
    changed = False
    for row in supp_rows:
        if clean_text(row.get("status", "")).lower() == "template":
            continue
        plan_id = clean_text(row.get("library_ops_plan_id") or row.get("zotero_plan_id") or "")
        plan_status = _library_ops_effective_status(plan_id) if plan_id else ""
        if plan_status in {"synced", "applied"}:
            changed |= _set_if_changed(row, "status", "synced")
            changed |= _set_if_changed(row, "zotero_sync_status", "synced_or_applied")
            changed |= _set_if_changed(row, "resolved_by", "watcher")
            changed |= _set_if_missing(row, "resolved_at", datetime.now().isoformat(timespec="seconds"))
            updates.append(f"supplement:{row.get('doi') or row.get('title')} synced by watcher")
        elif plan_status == "processed_not_applied":
            changed |= _set_if_changed(row, "zotero_sync_status", "processed_needs_zotero_apply_or_verify")
            changed |= _set_if_changed(row, "status", "zotero_apply_pending")
        elif plan_status == "failed":
            status_payload = _library_ops_status_payload(plan_id)
            report_payload = _library_ops_execution_report(plan_id)
            failure = clean_text(status_payload.get("error") or status_payload.get("failure_reason") or report_payload.get("failure_reason") or "watcher_sync_failed")
            next_step = clean_text(status_payload.get("recommended_next_step") or report_payload.get("recommended_next_step") or "请人工确认远端 Zotero 中是否已存在该文献；如已手动同步，请登记 manual_zotero_synced；否则修复 queue 后重跑 watcher。")
            changed |= _set_if_changed(row, "status", "sync_failed_needs_manual_sync")
            changed |= _set_if_changed(row, "zotero_sync_status", "failed")
            changed |= _set_if_changed(row, "failure_reason", failure)
            changed |= _set_if_changed(row, "manual_sync_instruction", next_step)
            updates.append(f"supplement:{row.get('doi') or row.get('title')} watcher failed")
        elif plan_status:
            zstatus = "queued_for_watcher" if plan_status == "queued" else plan_status
            changed |= _set_if_changed(row, "zotero_sync_status", zstatus)
    if changed:
        _write_csv_dicts(supp_path, supp_rows)

    ft_path = audit / "fulltext_request_register.csv"
    ft_rows = _read_csv_dicts(ft_path)
    ft_changed = False
    for row in ft_rows:
        if clean_text(row.get("status", "")).lower() == "template":
            continue
        plan_id = clean_text(row.get("library_ops_plan_id") or row.get("plan_id") or "")
        plan_status = _library_ops_effective_status(plan_id) if plan_id else ""
        used_flag = _truthy_cell(row.get("used_in_current_draft", ""))
        if plan_status == "failed":
            status_payload = _library_ops_status_payload(plan_id)
            report_payload = _library_ops_execution_report(plan_id)
            failure = clean_text(status_payload.get("error") or status_payload.get("failure_reason") or report_payload.get("failure_reason") or "fulltext_fetch_failed")
            next_step = clean_text(status_payload.get("recommended_next_step") or report_payload.get("recommended_next_step") or row.get("manual_supply_instruction") or _default_manual_fulltext_instruction())
            ft_changed |= _set_if_changed(row, "status", "failed_needs_manual_supply")
            ft_changed |= _set_if_changed(row, "evidence_access", "not_available_manual_supply_required")
            ft_changed |= _set_if_changed(row, "failure_reason", failure)
            ft_changed |= _set_if_changed(row, "manual_supply_instruction", next_step)
            updates.append(f"fulltext:{row.get('ref_or_doi') or row.get('title')} failed -> manual supply")
        elif plan_status in {"synced", "applied", "processed_not_applied"} and not used_flag:
            report_payload = _library_ops_execution_report(plan_id)
            status_payload = _library_ops_status_payload(plan_id)
            pdf_valid = report_payload.get("pdf_valid") is True or status_payload.get("pdf_valid") is True
            downloaded = clean_text(report_payload.get("downloaded_file") or status_payload.get("downloaded_file") or "")
            extracted = clean_text(report_payload.get("text_excerpt_path") or report_payload.get("extracted_text") or "")
            if pdf_valid or downloaded or extracted or plan_status == "processed_not_applied":
                note = extracted or downloaded or clean_text(report_payload.get("report_json") or status_payload.get("report_json") or "")
                ft_changed |= _set_if_changed(row, "status", "fetched_needs_ai_read")
                ft_changed |= _set_if_changed(row, "evidence_access", "pdf_or_fulltext_available_needs_ai_read")
                ft_changed |= _set_if_changed(row, "resolved_file_or_note", note)
                ft_changed |= _set_if_changed(row, "manual_supply_instruction", "全文/PDF 已由 watcher 获取或生成 Zotero apply bundle；下一步让本地 AI 读取 PDF text/fulltext，确认不是 SI/ESI/MMC 后调用 stage4_mark_fulltext_used。")
                updates.append(f"fulltext:{row.get('ref_or_doi') or row.get('title')} fetched -> AI read needed")
        elif plan_status:
            watcher_status = "queued_for_watcher" if plan_status == "queued" else plan_status
            ft_changed |= _set_if_changed(row, "watcher_status", watcher_status)
    if ft_changed:
        _write_csv_dicts(ft_path, ft_rows)

    todo_path = audit / "online_todo_register.csv"
    todo_rows = _read_csv_dicts(todo_path)
    todo_changed = _reconcile_online_todos(sec_dir, todo_rows, supp_rows, ft_rows)
    if todo_changed:
        _write_csv_dicts(todo_path, todo_rows)
        updates.append("online_todo_register reconciled")

    return {"changed": bool(changed or ft_changed or todo_changed), "updates": updates[:50]}


def register_stage4_manual_supplement_sync(
    section_dir: str | Path,
    *,
    candidate_id: str = "",
    doi: str = "",
    zotero_key: str = "",
    title: str = "",
    paragraph_id: str = "",
    sync_note: str = "",
    human_reviewer: str = "human",
) -> dict[str, Any]:
    """Record that a user manually synced a supplemental literature item in remote Zotero.

    This closes the Zotero-sync part of Step 8, but not any required fulltext
    reading task. The user should have applied section tags and AI章节分类记录 in
    the remote Zotero library before calling this function.
    """
    sec_dir = Path(section_dir).expanduser().resolve()
    audit_path = sec_dir / AUDIT_TARGETS["supplement_candidate_register"]
    cid = clean_text(candidate_id) or f"SUPP:{clean_text(doi) or clean_text(zotero_key) or clean_text(title)}"
    row = {
        "candidate_id": cid,
        "doi": clean_text(doi),
        "zotero_key": clean_text(zotero_key),
        "title": clean_text(title),
        "paragraph_id": clean_text(paragraph_id),
        "status": "manual_zotero_synced",
        "zotero_sync_status": "manual_synced",
        "sync_policy": "human_manual_remote_zotero_sync",
        "resolved_by": human_reviewer or "human",
        "resolved_at": datetime.now().isoformat(timespec="seconds"),
        "manual_sync_instruction": "用户已在远端 Mac Zotero 手动同步该文献；请本地 AI 在 Step 8 读取 metadata/abstract/fulltext 状态，必要时继续请求全文，然后核销相关 TODO。",
        "ai_section_note": sync_note,
        "human_review": "manual_sync_recorded",
    }
    _upsert_stage4_csv_row(audit_path, row, key_fields=["candidate_id", "doi", "zotero_key", "title"])
    _append_stage4_action_log(
        sec_dir,
        phase="manual_supplement_sync",
        action="manual_zotero_supplement_synced",
        target=doi or zotero_key or title or cid,
        reason=sync_note or "User manually synced supplemental literature into remote Zotero.",
        output_file_or_plan_id=zotero_key or cid,
        human_review="recorded",
    )
    progress = refresh_stage4_progress(sec_dir)
    return {"status": "manual_zotero_synced", "candidate_id": cid, "progress": progress}



def _evidence_closure_task_id(prefix: str, *parts: Any) -> str:
    raw = ":".join(clean_text(part) for part in parts if clean_text(part)) or prefix
    safe = re.sub(r"[^A-Za-z0-9_.:/-]+", "_", raw).strip("_:")
    return f"{prefix}:{safe[:120]}"


def _is_research_like_supplement(row: dict[str, Any]) -> bool:
    text = " ".join(
        clean_text(row.get(key, "")).lower().replace(" ", "_").replace("-", "_")
        for key in ["publication_type", "study_type", "research_article_priority", "item_type", "type"]
    )
    research_tokens = {
        "original_research", "research_article", "journal_article", "methods_paper",
        "dataset_or_resource", "data_descriptor", "benchmark", "experimental",
        "computational", "clinical", "field_study", "research_preprint",
        "preferred_research_article", "acceptable_research_preprint",
    }
    if any(token in text for token in research_tokens):
        return True
    non_research_tokens = {
        "review", "meta_analysis", "perspective", "editorial", "comment", "news",
        "blog", "patent", "book", "white_paper", "protocol", "supplement_only",
    }
    if any(token in text for token in non_research_tokens):
        return False
    return False


def _is_introduction_context_review_supplement(row: dict[str, Any]) -> bool:
    text = " ".join(
        clean_text(row.get(key, "")).lower().replace(" ", "_").replace("-", "_")
        for key in [
            "candidate_id", "paragraph_id", "source", "publication_type", "study_type",
            "research_article_priority", "non_research_justification", "decision",
            "support_claim", "why_needed",
        ]
    )
    review_like = any(token in text for token in ["review_article", "systematic_review", "meta_analysis", "review_context", "context_only_review"])
    intro_like = any(token in text for token in ["intro_review", "introduction", "scopus_top_review", "ai引言综述"])
    context_only = "context_only_review" in text and clean_text(row.get("non_research_justification"))
    core_direct_body_adopt = "core_direct_adopt" in text and not context_only
    return review_like and (intro_like or context_only) and not core_direct_body_adopt


def _is_introduction_manifest_payload(manifest: dict[str, Any]) -> bool:
    section_type = clean_text(manifest.get("special_section_type") or manifest.get("section_type")).lower()
    section = clean_text(manifest.get("section")).lower()
    title = clean_text(manifest.get("section_title")).lower()
    return section_type == "introduction" or section in {"intro", "introduction"} or title in {"introduction", "引言"}


def _build_evidence_closure_todo_rows(
    *,
    evidence_rows: list[dict[str, str]],
    supplement_rows: list[dict[str, str]],
    fulltext_rows: list[dict[str, str]],
    online_todo_rows: list[dict[str, str]],
    writeback_rows: list[dict[str, Any]],
    is_introduction: bool = False,
) -> list[dict[str, str]]:
    """Build a canonical Step 8 evidence-closure todo table.

    The source registers remain the source of truth, but this synthesized table
    gives the UI and local AI one place to see which evidence-closure tasks are
    still open, which route can close them, and which path closed them already:
    local AI/MCP, human manual supply/sync, or library-ops watcher.
    """
    rows: list[dict[str, str]] = []

    def add(
        *,
        task_id: str,
        task_type: str,
        paragraph_id: str = "",
        target: str = "",
        title: str = "",
        source_register: str = "",
        source_key: str = "",
        required_path: str = "local_ai_mcp",
        blocking_level: str = "",
        status: str = "open",
        resolved_by: str = "",
        resolved_at: str = "",
        related_plan_id: str = "",
        evidence_state: str = "",
        next_action: str = "",
        manual_instruction: str = "",
        source_file: str = "",
        ui_primary_action: str = "",
        ui_manual_pdf_enabled: str = "",
        ui_manual_supp_sync_enabled: str = "",
        ui_copy_ai_enabled: str = "yes",
    ) -> None:
        rows.append(
            {
                "task_id": task_id,
                "task_type": task_type,
                "paragraph_id": clean_text(paragraph_id),
                "target_ref_or_doi": clean_text(target),
                "title": clean_text(title),
                "source_register": source_register,
                "source_key": clean_text(source_key),
                "required_path": required_path,
                "blocking_level": clean_text(blocking_level),
                "status": clean_text(status) or "open",
                "resolved_by": clean_text(resolved_by),
                "resolved_at": clean_text(resolved_at),
                "related_plan_id": clean_text(related_plan_id),
                "evidence_state": clean_text(evidence_state),
                "next_action": clean_text(next_action),
                "manual_instruction": clean_text(manual_instruction),
                "source_file": source_file,
                "ui_primary_action": clean_text(ui_primary_action),
                "ui_manual_pdf_enabled": clean_text(ui_manual_pdf_enabled),
                "ui_manual_supp_sync_enabled": clean_text(ui_manual_supp_sync_enabled),
                "ui_copy_ai_enabled": clean_text(ui_copy_ai_enabled) or "yes",
            }
        )

    for row in evidence_rows:
        status = _queue_status(row.get("status", ""))
        paragraph_id = clean_text(row.get("paragraph_id", ""))
        source_key = clean_text(row.get("plan_id") or row.get("gap_id") or row.get("core_claim") or paragraph_id)
        add(
            task_id=_evidence_closure_task_id("EG", paragraph_id, source_key),
            task_type="evidence_gap_resolution",
            paragraph_id=paragraph_id,
            target=clean_text(row.get("current_refs", "")),
            title=clean_text(row.get("core_claim", "")),
            source_register="evidence_gap_register",
            source_key=source_key,
            required_path="local_ai_mcp_or_human_review",
            blocking_level=clean_text(row.get("blocking_level") or row.get("priority") or ""),
            status="resolved" if status == "resolved" else ("closed_rejected_or_deferred" if status == "rejected" else "open"),
            resolved_by=clean_text(row.get("resolved_by", "")),
            resolved_at=clean_text(row.get("resolved_at", "")),
            evidence_state=clean_text(row.get("status", "")),
            next_action=clean_text(row.get("action_plan") or "本地 AI/MCP 补证据或明确 defer/reject 后核销。"),
            source_file="05_audit/evidence_gap_register.csv",
            ui_primary_action="copy_to_ai",
        )

    for row in supplement_rows:
        category = _supplement_category(row)
        paragraph_id = clean_text(row.get("paragraph_id", ""))
        target = clean_text(row.get("doi") or row.get("candidate_id") or row.get("online_ref") or row.get("title", ""))
        title = clean_text(row.get("title", ""))
        plan_id = clean_text(row.get("library_ops_plan_id") or row.get("zotero_plan_id") or "")
        source_key = clean_text(row.get("candidate_id") or target or title)
        if category == "synced":
            status = "resolved"
            required_path = "watcher_or_human_manual_zotero_sync"
            next_action = "Zotero 同步已完成；如 core/direct 仍需全文，请查看全文任务。"
        elif category in {"accepted", "used"}:
            status = "open"
            required_path = "watcher_or_human_manual_zotero_sync"
            next_action = "等待 library-ops watcher 自动入库/打标签，或人工在远端 Zotero 同步后登记 manual_zotero_synced。"
        elif category == "rejected":
            status = "closed_rejected_or_deferred"
            required_path = "local_ai_decision"
            next_action = "本轮不采用或重复，已关闭。"
        else:
            status = "open"
            required_path = "local_ai_mcp_decision"
            if is_introduction:
                next_action = "本地 AI/MCP 检索去重，决定 adopt/reject/defer；引言背景/综述定位可采用高质量 review，原创事实/数据仍需研究论文或全文支撑。"
            else:
                next_action = "本地 AI/MCP 检索去重，决定 adopt/reject/defer；线上补充应优先研究型论文。"
        add(
            task_id=_evidence_closure_task_id("SUPP", source_key),
            task_type="supplement_zotero_sync_or_decision",
            paragraph_id=paragraph_id,
            target=target,
            title=title,
            source_register="supplement_candidate_register",
            source_key=source_key,
            required_path=required_path,
            blocking_level=clean_text(row.get("blocking_level", "")),
            status=status,
            resolved_by=clean_text(row.get("resolved_by", "watcher" if category == "synced" else "")),
            resolved_at=clean_text(row.get("resolved_at", "")),
            related_plan_id=plan_id,
            evidence_state=clean_text(row.get("status") or row.get("decision") or category),
            next_action=next_action,
            manual_instruction=clean_text(row.get("manual_sync_instruction") or "如 watcher 未自动完成，请在远端 Mac Zotero 手动添加/去重/打章节标签和 AI章节分类记录，再登记 manual_zotero_synced。"),
            source_file="05_audit/supplement_candidate_register.csv",
            ui_primary_action="manual_supp_sync" if category in {"accepted", "used"} else "copy_to_ai",
            ui_manual_supp_sync_enabled="yes" if category in {"accepted", "used"} else "",
        )
        if (
            category in {"accepted", "used", "synced"}
            and not _is_research_like_supplement(row)
            and not (is_introduction and _is_introduction_context_review_supplement(row))
        ):
            add(
                task_id=_evidence_closure_task_id("RESEARCH_TYPE", source_key),
                task_type="research_article_type_validation",
                paragraph_id=paragraph_id,
                target=target,
                title=title,
                source_register="supplement_candidate_register",
                source_key=source_key,
                required_path="local_ai_mcp_decision",
                blocking_level=clean_text(row.get("blocking_level") or ("blocks_step9" if clean_text(row.get("decision", "")).lower() == "core_direct_adopt" else "")),
                status="open" if category != "rejected" else "closed_rejected_or_deferred",
                related_plan_id=plan_id,
                evidence_state="publication_type_uncertain_or_non_research",
                next_action="核实该线上补文献是否为研究型论文。非研究型文献只能做背景/方法边界；不能作为 core 直接证据，必要时替换为 original research paper。",
                manual_instruction="人工可在远端 Zotero 条目中补 metadata 后重跑刷新；仍非研究型则由本地 AI 标为 context/defer/reject。",
                source_file="05_audit/supplement_candidate_register.csv",
                ui_primary_action="copy_to_ai",
            )

    for row in fulltext_rows:
        category = _fulltext_category(row)
        paragraph_id = clean_text(row.get("paragraph_id", ""))
        target = clean_text(row.get("ref_or_doi") or row.get("zotero_key") or row.get("request_id") or row.get("title", ""))
        title = clean_text(row.get("title", ""))
        plan_id = clean_text(row.get("library_ops_plan_id") or row.get("plan_id") or "")
        source_key = clean_text(row.get("request_id") or target or title)
        if category == "used":
            status = "resolved"
            required_path = "local_ai_mcp_fulltext_read"
            next_action = "全文已读取并标记 used_in_current_draft。"
        elif category == "fetched":
            status = "open"
            required_path = "local_ai_reads_fulltext_then_marks_used"
            next_action = "全文/PDF 已可用，等待本地 AI 读取正文并调用 stage4_mark_fulltext_used 核销。"
        elif category == "failed":
            status = "open"
            required_path = "human_manual_fulltext_supply_then_local_ai_read"
            next_action = "全文自动获取失败，需要人工补充正文 PDF：把 PDF 加到当前项目 Zotero 或当前 MCP/本地目录可读路径，然后登记/重跑 Step 8。"
        else:
            status = "open"
            required_path = "watcher_or_local_ai_mcp_fulltext_fetch"
            next_action = "等待 watcher/API 获取全文；ScienceDirect/Elsevier 必须 MCP/API/direct first，失败才 browser/人工。"
        add(
            task_id=_evidence_closure_task_id("FT", source_key),
            task_type="fulltext_fetch_or_read",
            paragraph_id=paragraph_id,
            target=target,
            title=title,
            source_register="fulltext_request_register",
            source_key=source_key,
            required_path=required_path,
            blocking_level=clean_text(row.get("blocking_level", "")),
            status=status,
            resolved_by=clean_text(row.get("resolved_by") or ("local_ai" if category == "used" else "")),
            resolved_at=clean_text(row.get("resolved_at", "")),
            related_plan_id=plan_id,
            evidence_state=clean_text(row.get("status") or category),
            next_action=next_action,
            manual_instruction=clean_text(row.get("manual_supply_instruction") or (_default_manual_fulltext_instruction() if category == "failed" else "")),
            source_file="05_audit/fulltext_request_register.csv",
            ui_primary_action="manual_pdf" if category == "failed" else ("copy_to_ai" if category == "fetched" else "watcher_or_ai"),
            ui_manual_pdf_enabled="yes" if category != "used" else "",
        )

    for row in online_todo_rows:
        qstatus = _queue_status(row.get("status", ""))
        status = "resolved" if qstatus == "resolved" else ("closed_rejected_or_deferred" if qstatus == "rejected" else "open")
        target = clean_text(row.get("target_ref_or_doi") or row.get("todo_id") or row.get("title", ""))
        add(
            task_id=_evidence_closure_task_id("ONLINE_TODO", row.get("todo_id") or target),
            task_type=clean_text(row.get("todo_type") or "online_local_todo"),
            paragraph_id=clean_text(row.get("paragraph_id", "")),
            target=target,
            title=clean_text(row.get("title", "")),
            source_register="online_todo_register",
            source_key=clean_text(row.get("todo_id") or target),
            required_path=clean_text(row.get("required_local_tool") or "local_ai_mcp_or_human_or_watcher"),
            blocking_level=clean_text(row.get("blocking_level", "")),
            status=status,
            resolved_by=clean_text(row.get("resolved_by", "")),
            resolved_at=clean_text(row.get("resolved_at", "")),
            evidence_state=clean_text(row.get("status", "")),
            next_action=clean_text(row.get("reason") or "处理线上输出包留下的本地待办。"),
            source_file="05_audit/online_todo_register.csv",
            ui_primary_action="manual_pdf" if "fulltext" in clean_text(row.get("todo_type") or row.get("required_local_tool") or "").lower() else ("manual_supp_sync" if "supp" in clean_text(row.get("todo_type") or row.get("required_local_tool") or "").lower() or "zotero" in clean_text(row.get("todo_type") or row.get("required_local_tool") or "").lower() else "copy_to_ai"),
            ui_manual_pdf_enabled="yes" if "fulltext" in clean_text(row.get("todo_type") or row.get("required_local_tool") or "").lower() else "",
            ui_manual_supp_sync_enabled="yes" if "supp" in clean_text(row.get("todo_type") or row.get("required_local_tool") or "").lower() or "zotero" in clean_text(row.get("todo_type") or row.get("required_local_tool") or "").lower() else "",
        )

    for obj in writeback_rows:
        plan_id = clean_text(obj.get("library_ops_plan_id") or obj.get("plan_id") or obj.get("zotero_plan_id") or "")
        plan_status = _writeback_effective_status(obj, supplement_rows, fulltext_rows)
        qstatus = _queue_status(obj.get("status", ""))
        status = "resolved" if plan_status in {"synced", "applied"} or qstatus == "resolved" else ("closed_rejected_or_deferred" if plan_status == "failed" or qstatus == "rejected" else "open")
        add(
            task_id=_evidence_closure_task_id("ZWB", plan_id or obj.get("target") or obj.get("doi") or obj.get("title")),
            task_type="zotero_writeback_plan",
            paragraph_id=clean_text(obj.get("paragraph_id", "")),
            target=clean_text(obj.get("doi") or obj.get("zotero_key") or obj.get("target") or plan_id),
            title=clean_text(obj.get("title", "")),
            source_register="zotero_stage4_writeback_plan",
            source_key=plan_id,
            required_path="library_ops_watcher_or_manual_zotero_writeback",
            blocking_level=clean_text(obj.get("blocking_level", "")),
            status=status,
            resolved_by="watcher_or_verified_register" if plan_status in {"synced", "applied"} else "",
            related_plan_id=plan_id,
            evidence_state=plan_status or clean_text(obj.get("status", "")),
            next_action="等待 watcher 自动写回 Zotero；若失败则人工在远端 Zotero 应用标签/笔记后登记。",
            source_file="06_zotero_writeback/zotero_stage4_writeback_plan.jsonl",
            ui_primary_action="manual_supp_sync" if status == "open" else "",
            ui_manual_supp_sync_enabled="yes" if status == "open" else "",
        )

    # Deduplicate by task_id, keeping the last and most up-to-date row.
    deduped: dict[str, dict[str, str]] = {}
    for row in rows:
        tid = row.get("task_id", "")
        if not tid:
            continue
        prev = deduped.get(tid)
        if prev and _queue_status(prev.get("status", "")) == "resolved" and _queue_status(row.get("status", "")) != "resolved":
            continue
        deduped[tid] = row
    return list(deduped.values())

def summarize_stage4_queues(section_dir: str | Path) -> dict[str, Any]:
    """Summarise evidence gaps, fulltext requests, supplemental papers and Zotero writeback plans.

    AI, not the user, decides during A/B/C whether a candidate is adopted for
    the current draft. Proposed rows are not evidence. Adopted supplemental
    papers are automatically queued for Zotero sync through library-ops watcher.
    """
    sec_dir = Path(section_dir)
    audit = sec_dir / "05_audit"
    zplan = sec_dir / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl"
    manifest = _read_json_object(sec_dir / "stage4_manifest.json")
    is_introduction = _is_introduction_manifest_payload(manifest)

    evidence_rows = _meaningful_csv_rows(
        audit / "evidence_gap_register.csv",
        ["paragraph_id", "core_claim", "current_refs", "gap_type", "action_plan", "plan_id", "resolved_by"],
    )
    evidence_open = [r for r in evidence_rows if _queue_status(r.get("status", "")) == "open"]
    evidence_resolved = [r for r in evidence_rows if _queue_status(r.get("status", "")) == "resolved"]
    evidence_rejected = [r for r in evidence_rows if _queue_status(r.get("status", "")) == "rejected"]

    supplement_rows = _meaningful_csv_rows(
        audit / "supplement_candidate_register.csv",
        ["candidate_id", "title", "doi", "why_needed", "mcp_query", "zotero_plan_id", "ai_section_note"],
    )
    supplement_proposed: list[dict[str, str]] = []
    supplement_accepted: list[dict[str, str]] = []
    supplement_used: list[dict[str, str]] = []
    supplement_synced: list[dict[str, str]] = []
    supplement_rejected: list[dict[str, str]] = []
    for row in supplement_rows:
        category = _supplement_category(row)
        if category == "used":
            supplement_used.append(row)
        elif category == "accepted":
            supplement_accepted.append(row)
        elif category == "synced":
            supplement_synced.append(row)
        elif category == "rejected":
            supplement_rejected.append(row)
        else:
            supplement_proposed.append(row)

    fulltext_rows = _meaningful_csv_rows(
        audit / "fulltext_request_register.csv",
        ["request_id", "ref_or_doi", "zotero_key", "reason", "requested_tool", "plan_id", "resolved_file_or_note"],
    )
    fulltext_pending: list[dict[str, str]] = []
    fulltext_fetched: list[dict[str, str]] = []
    fulltext_used: list[dict[str, str]] = []
    fulltext_failed: list[dict[str, str]] = []
    for row in fulltext_rows:
        category = _fulltext_category(row)
        if category == "used":
            fulltext_used.append(row)
        elif category == "fetched":
            fulltext_fetched.append(row)
        elif category == "failed":
            fulltext_failed.append(row)
        else:
            fulltext_pending.append(row)

    online_todo_rows = _meaningful_csv_rows(
        audit / "online_todo_register.csv",
        ["todo_id", "paragraph_id", "todo_type", "target_ref_or_doi", "title", "reason", "required_local_tool"],
    )
    online_todo_open = [r for r in online_todo_rows if _queue_status(r.get("status", "")) == "open"]
    online_todo_resolved = [r for r in online_todo_rows if _queue_status(r.get("status", "")) == "resolved"]
    online_todo_rejected = [r for r in online_todo_rows if _queue_status(r.get("status", "")) == "rejected"]

    writeback_rows = _read_jsonl_objects(zplan)
    writeback_pending: list[dict[str, Any]] = []
    writeback_synced: list[dict[str, Any]] = []
    writeback_rejected: list[dict[str, Any]] = []
    for obj in writeback_rows:
        plan_status = _writeback_effective_status(obj, supplement_rows, fulltext_rows)
        status = _queue_status(obj.get("status", ""))
        if plan_status in {"synced", "applied"} or status == "resolved":
            writeback_synced.append(obj)
        elif plan_status == "failed" or status == "rejected":
            writeback_rejected.append(obj)
        else:
            writeback_pending.append(obj)

    evidence_todo_rows = _build_evidence_closure_todo_rows(
        evidence_rows=evidence_rows,
        supplement_rows=supplement_rows,
        fulltext_rows=fulltext_rows,
        online_todo_rows=online_todo_rows,
        writeback_rows=writeback_rows,
        is_introduction=is_introduction,
    )
    evidence_todo_open = [r for r in evidence_todo_rows if _queue_status(r.get("status", "")) == "open"]
    evidence_todo_resolved = [r for r in evidence_todo_rows if _queue_status(r.get("status", "")) == "resolved"]
    evidence_todo_closed = [r for r in evidence_todo_rows if _queue_status(r.get("status", "")) == "rejected"]
    evidence_todo_manual = [r for r in evidence_todo_open if "manual" in clean_text(r.get("required_path", "")).lower() or "manual" in clean_text(r.get("status", "")).lower()]
    evidence_todo_watcher = [r for r in evidence_todo_open if "watcher" in clean_text(r.get("required_path", "")).lower()]
    evidence_todo_local_ai = [r for r in evidence_todo_open if "local_ai" in clean_text(r.get("required_path", "")).lower()]

    pending_work = {
        "open_evidence_gaps": len(evidence_open),
        "proposed_supplements": len(supplement_proposed),
        "accepted_or_used_supplements_pending_zotero": len(supplement_accepted) + len(supplement_used),
        "pending_fulltext_requests": len(fulltext_pending),
        "failed_fulltext_requests": len(fulltext_failed),
        "failed_fulltext_manual_supply": len(fulltext_failed),
        "pending_online_local_todos": len(online_todo_open),
        "pending_zotero_writeback_plans": len(writeback_pending),
    }
    needs_attention = any(v > 0 for v in pending_work.values())
    if needs_attention:
        attention_text = (
            f"待处理：证据缺口 {pending_work['open_evidence_gaps']}；"
            f"补文献AI未决/待查 {pending_work['proposed_supplements']}；"
            f"补文献已采用同步中 {pending_work['accepted_or_used_supplements_pending_zotero']}；"
            f"全文请求/获取中 {pending_work['pending_fulltext_requests']}；"
            f"全文获取失败/需人工补充 {pending_work['failed_fulltext_requests']}；"
            f"线上待本地处理 {pending_work['pending_online_local_todos']}；"
            f"Zotero同步队列中 {pending_work['pending_zotero_writeback_plans']}。"
        )
    else:
        attention_text = "当前没有待处理的证据缺口、AI未决补文献、全文请求或 Zotero 同步队列。"

    failed_fulltext_details: list[dict[str, Any]] = []
    for row in fulltext_failed[:20]:
        plan_id = clean_text(row.get("library_ops_plan_id") or row.get("plan_id") or "")
        status_payload = _library_ops_status_payload(plan_id) if plan_id else {}
        report_payload = _library_ops_execution_report(plan_id) if plan_id else {}
        failure_reason = clean_text(
            row.get("failure_reason")
            or status_payload.get("error")
            or report_payload.get("failure_reason")
            or "failed_or_unavailable"
        )
        manual_instruction = clean_text(
            row.get("manual_supply_instruction")
            or report_payload.get("recommended_next_step")
            or "请在当前项目 Zotero 对应条目手动添加 PDF，或把 PDF 放到当前 MCP/本地目录可读位置后重跑 Step 8；remote_mcp 模式不要放到 AI 客户端的影子副本。"
        )
        failed_fulltext_details.append(
            {
                "request_id": row.get("request_id", ""),
                "ref_or_doi": row.get("ref_or_doi", ""),
                "zotero_key": row.get("zotero_key", ""),
                "title": row.get("title", ""),
                "paragraph_id": row.get("paragraph_id", ""),
                "plan_id": plan_id,
                "failure_reason": failure_reason,
                "manual_supply_instruction": manual_instruction,
                "blocking_level": row.get("blocking_level", ""),
                "route_policy": row.get("route_policy", ""),
            }
        )

    return {
        "policy": "AI decides adoption during A/B/C. Proposed rows are not evidence; adopted supplemental papers are queued to library-ops watcher for automatic Zotero sync. Fulltext must be resolved in Step 8 before Step 9; failed fulltext rows need manual supply and remain blocking until marked used. The canonical UI table for this phase is evidence_closure_todo_register.csv; local AI, human manual actions, and watcher results can all close its tasks after refresh.",
        "needs_attention": needs_attention or bool(evidence_todo_open),
        "attention_text": attention_text,
        "pending_work": pending_work,
        "evidence_closure_todos": {
            "total": len(evidence_todo_rows),
            "open": len(evidence_todo_open),
            "resolved": len(evidence_todo_resolved),
            "closed_rejected_or_deferred": len(evidence_todo_closed),
            "manual_path_open": len(evidence_todo_manual),
            "watcher_path_open": len(evidence_todo_watcher),
            "local_ai_path_open": len(evidence_todo_local_ai),
            "file": "05_audit/evidence_closure_todo_register.csv",
            "top_open": evidence_todo_open[:20],
        },
        "_evidence_closure_todo_rows": evidence_todo_rows,
        "evidence_gaps": {
            "total": len(evidence_rows),
            "open": len(evidence_open),
            "resolved": len(evidence_resolved),
            "rejected_or_deferred": len(evidence_rejected),
            "file": "05_audit/evidence_gap_register.csv",
        },
        "supplement_candidates": {
            "total": len(supplement_rows),
            "proposed": len(supplement_proposed),
            "accepted_pending_zotero": len(supplement_accepted),
            "used_in_current_draft_pending_zotero": len(supplement_used),
            "synced": len(supplement_synced),
            "rejected_or_duplicate": len(supplement_rejected),
            "file": "05_audit/supplement_candidate_register.csv",
        },
        "fulltext_requests": {
            "total": len(fulltext_rows),
            "pending_or_plan_created": len(fulltext_pending),
            "fetched_not_marked_used": len(fulltext_fetched),
            "used_in_current_draft": len(fulltext_used),
            "failed_or_deferred": len(fulltext_failed),
            "failed_needs_manual_supply": len(fulltext_failed),
            "failed_details": failed_fulltext_details,
            "file": "05_audit/fulltext_request_register.csv",
        },
        "online_local_todos": {
            "total": len(online_todo_rows),
            "open": len(online_todo_open),
            "resolved": len(online_todo_resolved),
            "rejected_or_deferred": len(online_todo_rejected),
            "file": "05_audit/online_todo_register.csv",
            "markdown_file": "05_audit/LOCAL_AI_TODO.md",
        },
        "zotero_writeback": {
            "total": len(writeback_rows),
            "pending": len(writeback_pending),
            "synced_or_applied": len(writeback_synced),
            "rejected_or_deferred": len(writeback_rejected),
            "file": "06_zotero_writeback/zotero_stage4_writeback_plan.jsonl",
        },
    }


def build_stage4_markdown_dashboard(
    section_dir: str | Path,
    *,
    output_status: dict[str, str] | None = None,
    queue_summary: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Parse the Stage4 Markdown outputs into a compact review dashboard."""
    sec_dir = Path(section_dir)
    manifest = _read_json_object(sec_dir / "stage4_manifest.json")
    output_status = output_status or {name: _file_status(sec_dir / rel) for name, rel in OUTPUT_TARGETS.items()}
    queue_summary = queue_summary or summarize_stage4_queues(sec_dir)

    a_review = _analyze_literature_analysis_md(sec_dir / OUTPUT_TARGETS["07_section_literature_analysis"])
    b_review = _analyze_paragraph_outline_md(sec_dir / OUTPUT_TARGETS["08_paragraph_outline"])
    c_review = _analyze_section_draft_md(sec_dir)
    completion_report = _analyze_completion_report_md(sec_dir / OUTPUT_TARGETS["09_completion_report"])
    checklist = _analyze_checklist_md(sec_dir / AUDIT_TARGETS["human_review_checklist"])
    local_todo = _analyze_local_todo_md(sec_dir / AUDIT_TARGETS["local_ai_todo"])
    action_log = _analyze_action_log_md(sec_dir / AUDIT_TARGETS["ai_action_log"])

    output_completion = _output_completion_percent(output_status)
    pending = queue_summary.get("pending_work") or {}
    pending_total = sum(int(v or 0) for v in pending.values())
    risk_flags = _stage4_dashboard_risk_flags(
        output_status=output_status,
        queue_summary=queue_summary,
        a_review=a_review,
        b_review=b_review,
        c_review=c_review,
        checklist=checklist,
        local_todo=local_todo,
    )
    attention_level = "blocked" if pending_total or any(flag.get("level") == "blocked" for flag in risk_flags) else ("review" if risk_flags else "clear")

    phase_cards = [
        {
            "key": "A",
            "label": OUTPUT_DISPLAY_NAMES["07_section_literature_analysis"],
            "status": output_status.get("07_section_literature_analysis", "missing"),
            "file": OUTPUT_TARGETS["07_section_literature_analysis"],
            "summary": (
                f"{a_review['ref_count']} refs; "
                f"{a_review['abstract_sufficient']} 摘要足够; "
                f"{a_review['needs_fulltext_or_pdf']} 需全文/PDF; "
                f"{a_review['needs_supplement']} 需补文献"
            ),
            "attention_count": a_review["needs_fulltext_or_pdf"] + a_review["needs_supplement"],
        },
        {
            "key": "B",
            "label": OUTPUT_DISPLAY_NAMES["08_paragraph_outline"],
            "status": output_status.get("08_paragraph_outline", "missing"),
            "file": OUTPUT_TARGETS["08_paragraph_outline"],
            "summary": (
                f"{b_review['paragraph_count']} 段计划; "
                f"{b_review['ready_paragraphs']} ready; "
                f"{b_review['needs_attention_paragraphs']} 需证据处理"
            ),
            "attention_count": b_review["needs_attention_paragraphs"],
        },
        {
            "key": "C",
            "label": OUTPUT_DISPLAY_NAMES["09_section_draft"],
            "status": output_status.get("09_section_draft", "missing"),
            "file": OUTPUT_TARGETS["09_section_draft"],
            "summary": (
                f"{c_review['paragraph_files']} 个段落文件; "
                f"{c_review['draft_citations']['re_refs']} RE / "
                f"{c_review['draft_citations']['supp_refs']} SUPP / "
                f"{c_review['draft_citations']['online_supp_refs']} ONLINE_SUPP; "
                f"{c_review['unresolved_marker_count']} 个未闭环标记"
            ),
            "attention_count": c_review["blocked_paragraphs"] + c_review["unresolved_marker_count"] + c_review["draft_citations"]["online_supp_refs"],
        },
        {
            "key": "report",
            "label": OUTPUT_DISPLAY_NAMES["09_completion_report"],
            "status": output_status.get("09_completion_report", "missing"),
            "file": OUTPUT_TARGETS["09_completion_report"],
            "summary": (
                f"{completion_report['citation_counts']['re_refs']} RE; "
                f"{completion_report['human_review_mentions']} 人工核查提示"
            ),
            "attention_count": completion_report["human_review_mentions"],
        },
    ]

    return {
        "schema_version": "reviewflow.stage4_dashboard.v1",
        "section": manifest.get("section") or sec_dir.name,
        "section_title": manifest.get("section_title", ""),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "output_completion_percent": output_completion,
        "output_completion_bar": _ascii_progress_bar(output_completion),
        "attention_level": attention_level,
        "pending_total": pending_total,
        "phase_cards": phase_cards,
        "literature_analysis": a_review,
        "paragraph_outline": b_review,
        "section_draft": c_review,
        "completion_report": completion_report,
        "human_review_checklist": checklist,
        "local_todo": local_todo,
        "action_log": action_log,
        "risk_flags": risk_flags,
        "next_actions": _stage4_dashboard_next_actions(output_status, queue_summary, a_review, b_review, c_review, checklist, local_todo),
        "source_files": {
            "dashboard": "00_overview/STAGE4_DASHBOARD.md",
            "progress": "00_overview/STAGE4_PROGRESS.md",
            "literature_analysis": OUTPUT_TARGETS["07_section_literature_analysis"],
            "paragraph_outline": OUTPUT_TARGETS["08_paragraph_outline"],
            "section_draft": OUTPUT_TARGETS["09_section_draft"],
            "paragraphs_dir": "03_outputs/09_paragraphs",
            "human_review_checklist": AUDIT_TARGETS["human_review_checklist"],
            "local_todo": AUDIT_TARGETS["local_ai_todo"],
        },
    }


def refresh_stage4_progress(section_dir: str | Path, *, write: bool = True) -> dict[str, Any]:
    sec_dir = Path(section_dir)
    manifest = {}
    manifest_file = sec_dir / "stage4_manifest.json"
    if manifest_file.exists():
        try:
            manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}
    output_status = {name: _file_status(sec_dir / rel) for name, rel in OUTPUT_TARGETS.items()}
    ordered = [output_status[k] for k in OUTPUT_TARGETS]
    if not sec_dir.exists():
        overall = "not_created"
    elif all(s == "done" for s in ordered):
        overall = "done"
    elif any(s == "done" for s in ordered):
        overall = "in_progress"
    elif any(s == "in_progress" for s in ordered):
        overall = "in_progress"
    else:
        overall = "not_started"
    if write and sec_dir.exists():
        reconcile_stage4_evidence_closure(sec_dir)
    queue_summary = summarize_stage4_queues(sec_dir)
    dashboard = build_stage4_markdown_dashboard(sec_dir, output_status=output_status, queue_summary=queue_summary)
    evidence_closure = build_stage4_evidence_closure_summary(queue_summary, dashboard)
    progress = {
        "workflow_step": STAGE4_WORKFLOW_STEP,
        "section": manifest.get("section") or sec_dir.name,
        "section_title": manifest.get("section_title", ""),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "overall_status": overall,
        "outputs": output_status,
        "audit": {name: _audit_status(sec_dir / rel) for name, rel in AUDIT_TARGETS.items()},
        "queues": queue_summary,
        "dashboard": dashboard,
        "evidence_closure": evidence_closure,
        "workspace": str(sec_dir),
    }
    if write and sec_dir.exists():
        evidence_todo_rows = queue_summary.get("_evidence_closure_todo_rows") or []
        _write_csv_dicts(sec_dir / AUDIT_TARGETS["evidence_closure_todo_register"], evidence_todo_rows, EVIDENCE_CLOSURE_TODO_HEADERS)
        (sec_dir / "stage4_progress.json").write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
        _write_progress_markdown(sec_dir, progress)
        _write_stage4_dashboard_markdown(sec_dir, progress)
    return progress


def register_stage4_manual_fulltext_pdf(
    section_dir: str | Path,
    *,
    pdf_path: str | Path,
    request_id: str = "",
    ref_or_doi: str = "",
    zotero_key: str = "",
    title: str = "",
    paragraph_id: str = "",
    library_ops_plan_id: str = "",
    attach_report: str = "",
) -> dict[str, Any]:
    """Record that a user supplied and attached a PDF, pending AI reading."""
    sec_dir = Path(section_dir).expanduser().resolve()
    (sec_dir / "00_overview").mkdir(parents=True, exist_ok=True)
    audit_path = sec_dir / AUDIT_TARGETS["fulltext_request_register"]
    rid = clean_text(request_id) or f"FT:{clean_text(ref_or_doi) or clean_text(zotero_key) or Path(pdf_path).stem}"
    row = {
        "request_id": rid,
        "ref_or_doi": clean_text(ref_or_doi),
        "zotero_key": clean_text(zotero_key),
        "title": clean_text(title),
        "paragraph_id": clean_text(paragraph_id),
        "requested_tool": "manual_pdf_supply_via_app",
        "plan_id": clean_text(library_ops_plan_id),
        "library_ops_plan_id": clean_text(library_ops_plan_id),
        "status": "manual_pdf_attached_needs_ai_read",
        "evidence_access": "pdf_attached_needs_ai_read",
        "used_in_current_draft": "no",
        "resolved_file_or_note": clean_text(attach_report) or str(Path(pdf_path).expanduser().resolve()),
        "failure_reason": "",
        "manual_supply_instruction": "PDF 已通过 ReviewFlow app 挂回 Zotero；下一步让本地 AI 调用 zotero_fetch(include_pdf_text=true) 或等价工具读取正文，成功后调用 stage4_mark_fulltext_used 并刷新进度。",
        "sync_policy": "manual_pdf_attached_then_ai_reads",
    }
    _upsert_stage4_csv_row(audit_path, row, key_fields=["request_id", "ref_or_doi", "zotero_key"])
    _append_stage4_action_log(
        sec_dir,
        phase="manual_fulltext_supply",
        action="manual_pdf_attached_needs_ai_read",
        target=ref_or_doi or zotero_key or title or rid,
        reason="User supplied a PDF through ReviewFlow app; evidence is not closed until AI reads PDF text and marks used.",
        output_file_or_plan_id=library_ops_plan_id or attach_report or str(pdf_path),
        human_review="pending_ai_read",
    )
    progress = refresh_stage4_progress(sec_dir)
    return {
        "status": "manual_pdf_attached_needs_ai_read",
        "request_id": rid,
        "library_ops_plan_id": library_ops_plan_id,
        "progress": progress,
    }


def build_stage4_evidence_closure_summary(queue_summary: dict[str, Any], dashboard: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return the Step 8 evidence-closure state in a compact MCP-friendly form."""
    pending = queue_summary.get("pending_work") or {}
    dashboard = dashboard or {}
    todo_summary = queue_summary.get("evidence_closure_todos") or {}
    top_open = todo_summary.get("top_open") or []
    remaining_actions: list[str] = []

    for row in top_open[:12]:
        target = clean_text(row.get("target_ref_or_doi") or row.get("title") or row.get("task_id"))
        path = clean_text(row.get("required_path") or "local_ai_mcp")
        action = clean_text(row.get("next_action") or "处理并刷新证据闭环待办表。")
        remaining_actions.append(f"{row.get('task_type', 'evidence_task')}: {target}｜path={path}｜{action}")

    if not remaining_actions:
        def add_action(count_key: str, message: str) -> None:
            try:
                count = int(pending.get(count_key, 0) or 0)
            except Exception:
                count = 0
            if count > 0:
                remaining_actions.append(message.format(count=count))

        add_action("pending_online_local_todos", "处理 {count} 个 online/local TODO：核销 LOCAL_AI_TODO.md 与 online_todo_register.csv。")
        add_action("open_evidence_gaps", "关闭 {count} 个证据缺口：补充可引用文献、全文或将缺口标为 rejected/deferred 并说明原因。")
        add_action("proposed_supplements", "判定 {count} 个补文献候选：adopt/reject/defer；采用项需进入 Zotero 同步队列。")
        add_action("accepted_or_used_supplements_pending_zotero", "等待或执行 {count} 个已采用补文献的 Zotero 同步：启动 watcher 或检查 apply report。")
        add_action("pending_fulltext_requests", "处理 {count} 个全文请求：执行 fulltext queue，读取 PDF/fulltext 后调用 stage4_mark_fulltext_used。")
        add_action("failed_fulltext_manual_supply", "人工补充 {count} 个失败全文：把 PDF 加到远端 Zotero 条目或 MCP 可读位置后重新读取并标记 used。")
        add_action("pending_zotero_writeback_plans", "处理 {count} 个 Zotero 写回计划：启动 watcher、重放 apply bundle 或检查 Zotero apply 错误。")

    fulltext = queue_summary.get("fulltext_requests") or {}
    try:
        fetched_not_used = int(fulltext.get("fetched_not_marked_used", 0) or 0)
    except Exception:
        fetched_not_used = 0
    if fetched_not_used:
        remaining_actions.append(f"已有 {fetched_not_used} 个全文下载/获取完成但未被 AI 标记使用：读取 PDF text 后调用 stage4_mark_fulltext_used。")

    manual_supply = list(fulltext.get("failed_details") or [])
    risk_flags = list(dashboard.get("risk_flags") or [])
    pending_total_keys = [
        "pending_online_local_todos",
        "open_evidence_gaps",
        "proposed_supplements",
        "accepted_or_used_supplements_pending_zotero",
        "pending_fulltext_requests",
        "failed_fulltext_manual_supply",
        "pending_zotero_writeback_plans",
    ]
    if todo_summary:
        evidence_pending_total = int(todo_summary.get("open", 0) or 0)
    else:
        evidence_pending_total = sum(int(pending.get(k, 0) or 0) for k in pending_total_keys) + fetched_not_used
    status = "evidence_closed" if evidence_pending_total == 0 else "evidence_open"
    if status == "evidence_closed":
        message = "证据闭环未解析出剩余阻塞项；可进入 Step 9 写 C 段落，仍需人工终审。"
    else:
        message = f"证据闭环仍有 {evidence_pending_total} 个待处理项；先处理 remaining_actions 和 manual_fulltext_supply_needed。"

    return {
        "status": status,
        "evidence_pending_total": evidence_pending_total,
        "attention_text": queue_summary.get("attention_text", ""),
        "pending_work": pending,
        "remaining_actions": remaining_actions,
        "manual_fulltext_supply_needed": manual_supply,
        "risk_flags": risk_flags[:12],
        "message": message,
        "source_files": {
            "progress": "00_overview/STAGE4_PROGRESS.md",
            "dashboard": "00_overview/STAGE4_DASHBOARD.md",
            "fulltext_requests": "05_audit/fulltext_request_register.csv",
            "supplement_candidates": "05_audit/supplement_candidate_register.csv",
            "online_todos": "05_audit/online_todo_register.csv",
            "evidence_closure_todos": "05_audit/evidence_closure_todo_register.csv",
            "step8_report": "05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md",
        },
    }


def _write_inputs(
    sec_dir: Path,
    prefix: str,
    outline_text: str,
    section: str,
    section_title: str,
    sections: dict[str, str],
    selected: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    omitted: list[dict[str, Any]],
) -> None:
    inputs = sec_dir / "01_inputs"
    selection_rows: list[dict[str, Any]] = []
    selected_refs = {p.get("编号", "") for p in selected}
    for p in candidates:
        selection_rows.append(
            {
                "是否纳入Stage4": "是" if p.get("编号") in selected_refs else "否",
                "省略原因": "超过max_papers限制" if p.get("编号") not in selected_refs else "",
                "章节号": section,
                "章节标题": section_title,
                "关联类型": p.get("关联类型", ""),
                "节内序号": p.get("节内序号", ""),
                "总序号": p.get("总序号", ""),
                "编号": p.get("编号", ""),
                "ZoteroKey": p.get("ZoteroKey", ""),
                "DOI": p.get("DOI", ""),
                "相关性等级": p.get("相关性等级", ""),
                "Step06置信度": p.get("Step06置信度", ""),
                "发表年份": p.get("发表年份", ""),
                "作者": p.get("作者", ""),
                "标题": p.get("标题", ""),
                "期刊": p.get("期刊", ""),
                "最直接相关章节": p.get("最直接相关章节", ""),
                "间接相关章节": p.get("间接相关章节", ""),
                "核心贡献与应用点": p.get("核心贡献与应用点", ""),
                "Step06分类理由": p.get("Step06分类理由", ""),
                "摘要": p.get("摘要", ""),
            }
        )
    pd.DataFrame(selection_rows).to_csv(inputs / f"{prefix}_selection.csv", index=False, encoding="utf-8-sig")
    with (inputs / f"{prefix}_papers.jsonl").open("w", encoding="utf-8") as f:
        for p in selected:
            f.write(json.dumps(_json_ready_paper(p), ensure_ascii=False) + "\n")
    dois = sorted({clean_text(p.get("DOI", "")) for p in selected if clean_text(p.get("DOI", ""))})
    (inputs / f"{prefix}_existing_dois.txt").write_text("\n".join(dois) + ("\n" if dois else ""), encoding="utf-8")

    outline_context = [
        f"# Outline context for {section} {section_title}",
        "",
        f"## Current section",
        "",
        f"{section} {section_title}",
        "",
        "## Full outline",
        "",
        outline_text,
        "",
        "## Available x.x sections parsed from outline",
        "",
    ]
    outline_context.extend(f"- {code}: {title}" for code, title in sections.items())
    (inputs / f"{prefix}_outline_context.md").write_text("\n".join(outline_context).strip() + "\n", encoding="utf-8")

    mcp_lines = [
        f"# MCP seed context for {section} {section_title}",
        "",
        "Use these seed records as local IDs. Prefer ZoteroKey when calling Zotero MCP tools; use DOI when a fulltext or supplemental-search workflow requires it.",
        "",
        f"Selected seed papers: {len(selected)}",
        f"Omitted by max_papers: {len(omitted)}",
        "",
        "## Seed paper list",
        "",
    ]
    for p in selected:
        mcp_lines.append(format_seed_paper(p))
    (inputs / f"{prefix}_mcp_seed_context.md").write_text("\n".join(mcp_lines).strip() + "\n", encoding="utf-8")


def _write_output_placeholders(sec_dir: Path, section: str, title: str) -> None:
    outputs = sec_dir / "03_outputs"
    para_readme = outputs / "09_paragraphs" / "README_SAVE_EACH_PARAGRAPH_HERE.md"
    if not para_readme.exists():
        para_readme.write_text(
            f"""# 09 paragraph drafts — {section} {title}

把 AI 每次单段落写作输出保存到这里，例如：

- `P01.md`
- `P02.md`
- `P03.md`

每个 `Pxx.md` 建议包含：段落核心主张、支撑文献列表、证据充分性检查、正文草稿、需全文/人工核查点。
""".strip() + "\n",
            encoding="utf-8",
        )
    template = outputs / "09_paragraphs" / "Pxx_TEMPLATE.md"
    if not template.exists():
        template.write_text(
            f"""# Pxx — {section} {title}

## Evidence check

- Core claim:
- Supporting refs:
- Evidence sufficiency:
- Action before writing:

## Draft paragraph

请把 AI 单段落正文保存到这里。

## Audit notes

- MCP calls / plan_id:
- Fulltext requests:
- Human review notes:
""".strip() + "\n",
            encoding="utf-8",
        )
    for rel in OUTPUT_TARGETS.values():
        path = sec_dir / rel
        if not path.exists():
            path.write_text(f"# {section} {title}\n\n{PLACEHOLDER_MARKER}。\n", encoding="utf-8")


def _write_audit_placeholders(sec_dir: Path, section: str, title: str, min_paragraph_refs: int) -> None:
    audit = sec_dir / "05_audit"
    action_log = audit / "AI_ACTION_LOG.md"
    if not action_log.exists():
        action_log.write_text(
            f"""# AI action log — {section} {title}

记录 AI 在本 section 写作工作区采取的关键行动。建议每次 AI 调用 MCP、补全文、补文献、修改段落大纲或改写段落时追加一条。

| time | phase | action | target | reason | output_file_or_plan_id | human_review |
|---|---|---|---|---|---|---|
""".strip() + "\n",
            encoding="utf-8",
        )
    _write_csv_if_missing(
        audit / "mcp_call_log.csv",
        ["time", "phase", "tool", "query_or_key", "reason", "result_summary", "output_or_plan_id"],
    )
    _write_csv_if_missing(
        audit / "evidence_gap_register.csv",
        ["paragraph_id", "core_claim", "current_refs", "confirmed_refs", "normalized_ref_ids", "required_min_refs", "gap_type", "action_plan", "plan_id", "status", "used_in_current_draft", "resolved_by"],
        rows=[{"required_min_refs": min_paragraph_refs, "status": "template"}],
    )
    _write_csv_if_missing(
        audit / "supplement_candidate_register.csv",
        [
            "candidate_id", "normalized_ref_id", "replaces_online_supp", "paragraph_id", "title", "doi", "zotero_key", "source", "publication_type", "study_type",
            "research_article_priority", "non_research_justification", "why_needed", "support_claim", "mcp_query",
            "decision", "status", "relation_to_section", "core_relevance", "directness", "fulltext_requirement",
            "fulltext_reason", "must_fetch_before_step9", "recommended_local_action", "evidence_access",
            "used_in_current_draft", "zotero_plan_id", "library_ops_plan_id", "zotero_sync_status", "sync_policy",
            "tags_to_apply", "ai_section_note", "ai_decision", "ai_decided_at", "human_review",
        ],
    )
    _write_csv_if_missing(
        audit / "fulltext_request_register.csv",
        [
            "request_id", "normalized_ref_id", "ref_or_doi", "zotero_key", "title", "paragraph_id", "reason", "requested_tool",
            "publisher_hint", "route_policy", "priority", "blocking_level", "plan_id", "library_ops_plan_id",
            "status", "evidence_access", "used_in_current_draft", "resolved_file_or_note", "failure_reason",
            "manual_supply_instruction", "sync_policy", "used_marked_at",
        ],
    )
    _write_csv_if_missing(
        audit / "online_todo_register.csv",
        ["todo_id", "normalized_ref_id", "paragraph_id", "todo_type", "target_ref_or_doi", "title", "reason", "required_local_tool", "blocking_level", "status", "resolved_by", "source_package"],
    )
    _write_csv_if_missing(
        audit / "evidence_closure_todo_register.csv",
        EVIDENCE_CLOSURE_TODO_HEADERS,
    )
    step8_report = audit / "STEP8_EVIDENCE_RESOLUTION_REPORT.md"
    if not step8_report.exists():
        step8_report.write_text(
            f"""# STEP8 Evidence resolution report — {section} {title}

本文件由本地 AI/MCP 在 Step 8 结束时写入。Step 8 只做证据闭环，不写 C 正式段落；Step 9 才写 `03_outputs/09_paragraphs/Pxx.md` 和 `09_section_draft.md`。

## Required at Step 8 completion

- [ ] 所有采用的 `[ONLINE_SUPP:*]`、`[SUPP:DOI]` 和 raw DOI 补充文献已检索、去重、采用/拒绝/延期，并归一化为正式 `[REXXX]` 或明确排除。
- [ ] 采用的补充文献已同步到当前项目 Zotero 或完成可验证的人工同步；已按既有文献库规则打标签：直接相关 / core 文献用 `#{section}`，间接相关 / 背景上下文文献用 `##{section}`；可额外打 `stage4:{section}`、`AI补充`、`AI章节分类记录`，并写入 AI章节分类记录。
- [ ] 所有涉及该补充文献 ID 的源表、A/B 文件和 Step 8 报告已使用同一个 `[REXXX]`，不再混用 `[ONLINE_SUPP:*]`、`[SUPP:DOI]`、raw DOI 和 `[REXXX]`。
- [ ] `core_direct_adopt` 或 `required_before_step9` 的全文已下载/读取并挂到远端 Zotero，或登记为 `failed_needs_manual_supply`。
- [ ] ScienceDirect/Elsevier 全文已优先走 MCP/API 或 direct resolver，不先走浏览器。
- [ ] 每段进入 Step 9 前的 confirmed_refs、adopted_supplements、fulltext_used、still_missing 已列出。

## Paragraph readiness

| paragraph_id | confirmed_refs | citation_allowed_refs | unused_supporting_refs | adopted_supplements | fulltext_used | fulltext_required_unread | still_missing | step9_decision | notes |
|---|---|---|---|---|---|---|---|---|---|
""".strip() + "\n",
            encoding="utf-8",
        )

    local_todo = audit / "LOCAL_AI_TODO.md"
    if not local_todo.exists():
        local_todo.write_text(
            f"""# Local AI TODO — {section} {title}

这里收集线上 AI 无 MCP 往返包留下的待办事项，以及本地 AI/MCP 后续需要处理的证据闭环任务。

## Typical TODO types

- evidence_closure_todo：以 `05_audit/evidence_closure_todo_register.csv` 为 Step 8 总待办表；本地 AI、人工补全文/补文献、watcher 自动同步完成后刷新本节进度即可核销。
- online_supp_sync：把 `[ONLINE_SUPP:*]` 检索、去重、同步到 Zotero，并补本节真实相关性标签：直接相关 / core 用 `#{section}`，间接相关 / context 用 `##{section}`；可额外补 `stage4:{section}`、`AI补充`、`AI章节分类记录`；不要写入字面量 `#section`、`##section`、`stage4:section` 或裸 `{section}`。
- fulltext_fetch：下载或读取 Zotero PDF / ScienceDirect 全文；ScienceDirect 必须先走 MCP/API，失败后才 browser/manual；实际使用后标记 `used_in_current_draft`。
- citation_normalize：把线上临时引用、`[ONLINE_SUPP:*]`、`[SUPP:DOI]` 和 raw DOI 统一归一化为正式 `[REXXX]`；`[SUPP:DOI]` 只能作为待闭环占位，不能进入 Step 9 final draft。
- manual_fulltext_supply：MCP/API 与 watcher 都拿不到全文时，由用户把 PDF 人工加入当前项目 Zotero 条目或当前 MCP/本地目录可读位置，再让本地 AI 重新读取并核销。
- paragraph_rewrite：本地完成或重写 C 段落，确保具体事实有全文/摘要支撑。

## Imported TODOs

等待线上输出包或本地 AI 写入。
""".strip() + "\n",
            encoding="utf-8",
        )
    checklist = audit / "human_review_checklist.md"
    if not checklist.exists():
        checklist.write_text(
            f"""# Human review checklist — {section} {title}

- [ ] 07 文献分析没有遗漏 seed 文献。
- [ ] 摘要不足的关键文献已经登记全文请求，或明确标为人工核查。
- [ ] 08 每个段落均有明确核心主张，而不是按论文列表堆砌。
- [ ] 每段支撑文献数量原则上不少于 {min_paragraph_refs} 篇；不足时已登记补文献或解释原因。
- [ ] AI 通过 MCP 补充的候选文献已经写入 `supplement_candidate_register.csv`。
- [ ] 需要入库/打标签/写笔记的补充文献已经写入 `06_zotero_writeback/`。
- [ ] 09 初稿中每个具体机制、数据、性能声明都只使用正式 `[REXXX]` 引用，没有遗留未核实的 `[ONLINE_SUPP:*]`、`[SUPP:DOI]`、raw DOI 或未归一化 citation key。
- [ ] `LOCAL_AI_TODO.md` 和 `online_todo_register.csv` 中阻塞 C 写作的事项已经由本地 AI/MCP 解决或明确延期。
- [ ] 对争议、矛盾、局限的表述没有被 AI 过度简化。
""".strip() + "\n",
            encoding="utf-8",
        )


def _write_zotero_writeback_template(sec_dir: Path, section: str, title: str, target_collection: str | None) -> None:
    payloads = [
        {
            "action": "tag_existing_or_new_item",
            "status": "template",
            "zotero_key": "",
            "doi": "",
            "title": "",
            "target_collection": target_collection or "",
            "tags": [f"#{section}", f"stage4:{section}", "AI章节分类记录"],
            "tag_policy": f"Use #{section} for direct/core relevance; use ##{section} for indirect/context relevance. Do not use bare {section} or placeholder #section/##section/stage4:section.",
            "note_title": "AI章节分类记录",
            "note_body": f"Stage4 section {section} {title}: 补充文献/现有文献的章节用途、段落用途和证据类型写在这里。",
            "source_output": "05_audit/supplement_candidate_register.csv",
        }
    ]
    out = sec_dir / "06_zotero_writeback" / "zotero_stage4_writeback_plan_template.jsonl"
    if not out.exists():
        with out.open("w", encoding="utf-8") as f:
            for item in payloads:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
    plan = sec_dir / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl"
    if not plan.exists():
        plan.write_text("", encoding="utf-8")


def _write_prompts(
    sec_dir: Path,
    prefix: str,
    run_id: str,
    topic: str,
    outline_text: str,
    section: str,
    section_title: str,
    selected: list[dict[str, Any]],
    *,
    include_indirect: bool,
    writing_language: str,
    min_paragraph_refs: int,
    mcp_profile: str,
    target_collection: str | None,
) -> dict[str, Path]:
    prompt_dir = sec_dir / "02_ai_prompts"
    seed_text = "\n".join(format_seed_paper(p) for p in selected)
    common = _common_prompt_context(
        run_id,
        topic,
        outline_text,
        section,
        section_title,
        selected,
        include_indirect=include_indirect,
        writing_language=writing_language,
        min_paragraph_refs=min_paragraph_refs,
        mcp_profile=mcp_profile,
        target_collection=target_collection,
        seed_text=seed_text,
        stage4_root=str(sec_dir.parent),
        section_workspace=str(sec_dir),
    )
    paths: dict[str, Path] = {}
    prompt_payloads = {
        "master": build_master_prompt(common),
        "step07": build_step07_prompt(common),
        "step08": build_step08_prompt(common),
        "step09": build_step09_prompt(common),
        "protocol": build_protocol_prompt(common),
        "online_roundtrip": build_online_roundtrip_static_prompt(common),
        "local_evidence_resolver": build_local_evidence_resolver_prompt(common),
        "local_mcp_execution": build_local_mcp_execution_prompt(common),
        "local_directory_execution": build_local_directory_execution_prompt(common),
        "collaboration_skill": build_stage4_collaboration_skill_prompt(common),
    }
    for key, text in prompt_payloads.items():
        path = sec_dir / PROMPT_TARGETS[key].format(prefix=prefix)
        path.write_text(text.strip() + "\n", encoding="utf-8")
        paths[key] = path
    return paths


def _common_prompt_context(
    run_id: str,
    topic: str,
    outline_text: str,
    section: str,
    section_title: str,
    selected: list[dict[str, Any]],
    *,
    include_indirect: bool,
    writing_language: str,
    min_paragraph_refs: int,
    mcp_profile: str,
    target_collection: str | None,
    seed_text: str,
    stage4_root: str = "runs/stage4_sections",
    section_workspace: str = "",
) -> dict[str, Any]:
    return {
        "run_id": run_id,
        "topic": topic,
        "outline_text": outline_text,
        "section": section,
        "section_title": section_title,
        "selected_count": len(selected),
        "direct_refs": [p.get("编号", "") for p in selected if p.get("关联类型") == "直接"],
        "indirect_refs": [p.get("编号", "") for p in selected if p.get("关联类型") == "间接"],
        "include_indirect": include_indirect,
        "writing_language": writing_language,
        "min_paragraph_refs": min_paragraph_refs,
        "mcp_profile": mcp_profile,
        "target_collection": target_collection or "",
        "seed_text": seed_text,
        "stage4_root": stage4_root,
        "section_workspace": section_workspace,
    }


def _remote_mcp_write_policy(ctx: dict[str, Any]) -> str:
    return f"""## Execution route and write policy

兼容旧模板关键词：remote MCP write policy。当前主线不再把 remote_mcp 作为默认路线；本机 app 的 Step 8/9 主线默认是 `local_mcp`。

开始前必须先声明并遵守当前执行路线。三条路线可以服务同一套 section workspace，但**同一轮任务只选一条**，不要混写：

```text
route=remote_mcp
  AI 客户端不在项目 Mac 上，ReviewFlow MCP / Zotero / PDF 队列在远端项目 Mac。
  所有项目写入只能通过远端 `stage4_*` MCP 白名单工具进入 `REVIEWFLOW_STAGE4_ROOT`。
  不得在 AI 客户端本机创建、复制或修改项目副本。

route=local_mcp
  AI、ReviewFlow MCP、项目 root、Zotero 在同一台 Mac 或同一可信本地环境。
  仍优先通过 `stage4_*` MCP 白名单工具写入；开始前核对 MCP 返回的 root/workspace。
  不要绕过 MCP 直接改 Zotero 数据库；Zotero 写回仍走 library-ops / Local API / watcher。

route=local_directory
  AI 可以直接读写真实 section workspace 目录，且用户明确希望本地目录执行。
  允许直接编辑当前 workspace 的白名单文件；每轮写入后必须运行/触发 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`。
  只允许写当前 section 下的 `03_outputs/`、`05_audit/`、`06_zotero_writeback/` 和必要的 `00_overview/` 刷新产物；不得写任意路径、不得改 `zotero.sqlite`、不得提交 `.env.local`/PDF/密钥。
```

共同校验：

1. 预期 Stage4 root：`{ctx['stage4_root']}`。
2. 预期 section workspace：`{ctx['section_workspace']}`。
3. MCP 路线开始前必须调用 `stage4_get_workspace(section="{ctx['section']}")` 或 `stage4_read_context(section="{ctx['section']}")`，核对返回的 `stage4_root` 和 `workspace`。
4. local_directory 路线开始前必须读取 `stage4_manifest.json`，确认 `section="{ctx['section']}"`，并确认当前目录就是上面的 section workspace。
5. 如果 MCP 不可用且你也不能直接访问真实 workspace，只能输出待执行计划或改用线上往返包；不要生成“看起来像项目目录”的影子副本。
6. 线上无 MCP 模式是例外：线上 AI 只能生成可下载 output package；该 package 由用户下载后通过本地 UI 合并，线上 AI 不得声称已经写入项目 root。
"""


def _stage8_9_boundary_policy(ctx: dict[str, Any]) -> str:
    return f"""## Step 8 / Step 9 boundary policy

- **Step 8 = 本地证据闭环，不写正式 C 段落。** Step 8 处理 `[ONLINE_SUPP:*]`、补文献入 Zotero、全文/PDF 下载与读取、标签/`AI章节分类记录`、引用归一化、证据缺口状态更新，并输出 `05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md`。
- **Step 8 必须把“决定采用”的补充文献闭环成项目内正式证据。** 也就是说，凡是最终要进入 Step 9 C 正文的补充文献，必须在 Step 8 完成去重、采用/拒绝决定、Zotero 同步计划或人工同步验证、章节标签、`AI章节分类记录`、归一化 `[REXXX]` 分配，并同步更新所有涉及该文献 ID 的 workspace 文件。
- **Step 8 必须尽量把需要下载的全文下载/读取完。** 如果全文拿不到，必须登记到 `05_audit/fulltext_request_register.csv`，标为 `failed_needs_manual_supply` 或 `queued_for_watcher`，并写明人工补充方法；刷新进度后这些失败/待补全文应显示在 dashboard。
- **Step 9 = C 逐段正式初稿。** Step 9 只消费 Step 8 已闭环的证据。只有在 Step 8 报告中该段达到 `evidence_closed`，或明确允许 `write_with_caveat` 时，才写 `03_outputs/09_paragraphs/Pxx.md`、`03_outputs/09_section_draft.md` 和 `03_outputs/09_section_completion_report.md`。
- Step 9 不应重新开始大规模检索、补文献归一化或 Zotero 同步；如果写作中发现新的 `[ONLINE_SUPP:*]`、raw DOI、未分配 `[REXXX]`、Zotero 未同步/未验证或全文阻塞，先暂停该段，回到 Step 8 处理，再刷新进度。
"""


def _citation_normalization_sync_policy(ctx: dict[str, Any]) -> str:
    return f"""## Citation normalization and ID synchronization policy — Step 8 closes, Step 9 consumes

本项目中，补充文献从 `[ONLINE_SUPP:*]`、`[SUPP:DOI]` 或 raw DOI 进入正式 C 段落前，必须在 Step 8 完成归一化与同步。Step 9 不负责把补充文献“临时转正”。

### Step 8 Zotero reference-tag writeback hard gate

When Step 8 adopts, normalizes, supersedes, or assigns any formal `[REXXX]` citation ID to a paper, the mapping is not complete until the corresponding Zotero item is verified to carry the same reference tag.

For every adopted supplemental or newly normalized source:

1. Define the canonical citation label as `[REXXX]`.
2. Sync or update the Zotero item through ReviewFlow MCP / library-ops / Zotero Local API only; never edit `zotero.sqlite` directly.
3. The Zotero item must receive all of the following tags:
   - the section evidence-role tag: `#{ctx['section']}` for core/direct evidence, or `##{ctx['section']}` for context/background evidence
   - `stage4:{ctx['section']}`
   - `AI补充` when the item was added as a supplement
   - `AI章节分类记录`
   - the exact normalized reference tag as a bare Zotero tag, e.g. `RE275` (Markdown citations still use `[RE275]`)
4. After the writeback/watcher/manual sync, fetch the Zotero item again and verify that the exact bare `REXXX` tag is present in the Zotero `tags` field.
5. Record the verification in Step 8 audit tables and the Step 8 report with fields or notes equivalent to:
   - `normalized_ref=[REXXX]`
   - `zotero_key=...`
   - `zotero_reference_tag=REXXX`
   - `zotero_reference_tag_applied=yes`
   - `zotero_reference_tag_verified_at=...`
   - `citation_allowed_in_C=yes/no`
6. Do not mark the citation-normalization task as fully resolved, and do not allow Step 9 to cite `[REXXX]`, unless both conditions are true:
   - the source has been normalized in Stage4 registers/outline/report;
   - the corresponding Zotero item has been fetched after sync and verified to contain the exact bare `REXXX` tag.
7. If the Zotero item is synced but the bare `REXXX` tag is missing, treat this as `zotero_reference_tag_pending`, queue or apply a tag-update writeback, and leave the relevant Step 8 closure row open until verified.
8. During Step 8.5 normalization, scan all adopted online supplements and newly added papers for missing bare `REXXX` Zotero tags. Backfill missing tags before reporting `evidence_closed`.
9. Also validate section evidence-role tag spelling: use `#{ctx['section']}` for core/direct evidence and `##{ctx['section']}` for context/background evidence; do not let a correct RE id hide a wrong section role tag.

Important distinction: Stage4 CSV/register normalization alone is not sufficient. A paper is considered fully normalized only when the Stage4 registers, Step 8 report, paragraph outline, and Zotero item tags all agree on the same `[REXXX]` identity.

### Step 8 responsibilities

对每一条决定采用、且可能进入 Step 9 正文的补充文献，Step 8 必须完成以下闭环：

1. **去重与采用决定**：用 DOI/title/Zotero key 查重，判断 duplicate / reject / defer / adopt。duplicate 要映射到既有 `[REXXX]`；adopt 才能分配新的正式 ID。
2. **正式 ID 分配**：把 `[ONLINE_SUPP:*]`、`[SUPP:DOI]` 或 raw DOI 映射为项目内正式 `[REXXX]`。若已有相同 DOI/title 的既有文献，使用既有 `[REXXX]`；若是新采用文献，分配下一个未占用的 `[REXXX]`，并在 Step 8 报告中记录映射。
3. **Zotero 同步或验证**：采用的新文献必须通过 `stage4_accept_supplement_for_draft`、library-ops watcher、Local API 或人工同步验证进入当前项目 Zotero。必须写入/验证 Zotero key、章节标签、`AI章节分类记录`、段落用途、direct/context 关系，以及裸 `REXXX` Zotero tag。只创建计划但未同步/未验证时，不能作为 Step 9 final evidence。
4. **源表同步更新**：把 `supplement_candidate_register.csv`、`fulltext_request_register.csv`、`online_todo_register.csv`、`evidence_gap_register.csv` 中涉及该文献的字段同步为同一个正式 ID / Zotero key / DOI / paragraph_id / status。不要让同一文献在不同表中同时以 `[ONLINE_SUPP:*]`、`[SUPP:DOI]`、raw DOI 和 `[REXXX]` 多种身份存在。
5. **A/B 文件同步更新**：将 `03_outputs/07_section_literature_analysis.md` 和 `03_outputs/08_paragraph_outline.md` 中被采用文献的 `[ONLINE_SUPP:*]`、`[SUPP:DOI]` 或 raw DOI 引用占位替换为正式 `[REXXX]`；未采用文献必须保留为 rejected/deferred audit，不得留在 supporting_refs 中。
6. **全文状态联动**：如果该补充文献是 required/core/direct 或支撑段落核心 claim，必须确认正文全文已读并标记 used，或在 `fulltext_request_register.csv` 中保持阻塞状态。Zotero 已同步不等于全文已读。
7. **报告映射**：`STEP8_EVIDENCE_RESOLUTION_REPORT.md` 必须包含 `Citation normalization map`，列出 original token（`[ONLINE_SUPP:*]` / `[SUPP:DOI]` / raw DOI）、token_type、normalized_ref_id、Zotero key、DOI、paragraph_id、decision、updated files、remaining blockers。
8. **刷新核验**：完成同步后先 refresh，再基于刷新后的状态写 Step 8 报告，再 refresh 一次。只有最后一次 refresh 后不再出现 unresolved `[ONLINE_SUPP:*]` / `[SUPP:DOI]` / raw DOI / missing `[REXXX]`，相关段落才可进入 Step 9。

### Step 9 responsibilities

Step 9 必须读取 Step 8 报告中的 `Citation normalization map`，并只使用 `[REXXX]`。若目标段落的 supporting_refs、Step 8 报告、fulltext register、A/B 文件或现有 09 outputs 中仍出现以下内容，Step 9 必须暂停：

```text
[ONLINE_SUPP:*]
[SUPP:DOI]
raw DOI used as citation
unnormalized citation key
adopted supplement without normalized_ref_id
adopted/normalized source whose Zotero item lacks the exact bare RE tag
adopted supplement without verified Zotero key when Zotero sync is required
required/core/direct supplement without fulltext used/read status
```

暂停时输出 `decision: pause_for_evidence` 或 `decision: pause_for_local_evidence`，并明确指出需要回到 Step 8 更新的文件和文献。
"""


def _supporting_refs_readiness_policy(ctx: dict[str, Any]) -> str:
    return f"""## Supporting_refs reading and citation-readiness policy — Step 8 classifies, Step 9 cites only allowed refs

`03_outputs/08_paragraph_outline.md` 中的 `supporting_refs` 是段落证据池，不等于 Step 9 必须全部引用。但凡 Step 9 `Draft paragraph` 实际采用并引用的文献，必须先在 Step 8 完成足够读取与证据许可判定。

### Step 8 responsibilities for every paragraph supporting_ref

Step 8 必须逐段检查 08 outline 中的 `supporting_refs`，并在 `STEP8_EVIDENCE_RESOLUTION_REPORT.md` 的 paragraph readiness / citation-readiness 表中为每条 ref 记录：

```text
paragraph_id
title
ref_id [REXXX]
source_origin = seed / adopted_online_supp / duplicate_mapped / manual_added
evidence_role = core_direct / method_metric / quantitative_data / validation_example / limitation_tradeoff / contextual_background / candidate_unused
citation_intent = will_cite / maybe_cite / not_for_C
read_scope_required = fulltext_required / abstract_or_notes_sufficient / not_used
read_status = fulltext_used / fulltext_snippet_used / abstract_notes_verified / pending / queued / failed / not_used
claim_coverage = core_claim / material_system / screening_metric / mechanism / quantitative_data / validation / limitation / background / none
citation_allowed_in_C = yes / no
blocker_if_no = none / needs_fulltext / needs_zotero_sync / needs_normalization / needs_manual_pdf / insufficient_claim_support
```

### When fulltext is required

以下文献若将在 Step 9 正文中采用，必须在 Step 8 读取正文 PDF/fulltext 或可靠 fulltext snippet，并标记 `read_status=fulltext_used` 或 `fulltext_snippet_used`；仅有 Crossref、DOI landing page、publisher landing page、题录、abstract 不足以支撑：

1. 支撑段落 `core_claim` 的文献；
2. `evidence_role=core_direct` 的文献；
3. 支撑具体材料体系、化学组成、离子电导、稳定窗口、迁移能垒、筛选指标、算法流程、数据库构建、实验验证或失败模式的文献；
4. 含任何量化数据、benchmark、ranking、性能比较或 mechanistic interpretation 的文献；
5. 作为局限、反例、trade-off 或 validation bottleneck 证据的文献；
6. 所有 adopted online supplement 中被判定为 required/core/direct 的文献。

这里的“读完全文”不是要求机械逐字阅读整篇 PDF，而是要求已经实际读取正文全文中足以支撑目标 claims 的 relevant sections、figures/tables captions、methods/results/discussion 片段；不得只凭题名、摘要、metadata 或二手总结写具体事实。

### When abstract/notes may be sufficient

只有在以下全部条件满足时，Step 8 才可标记 `read_scope_required=abstract_or_notes_sufficient`：

1. 该文献只用于背景、领域定位、术语定义或非常概括的 contextual statement；
2. 不支撑段落核心论点；
3. 不支撑材料体系、机制、方法细节、性能数据、筛选指标或局限判断；
4. abstract、Zotero notes 或已验证摘录中已经直接包含要使用的概括性信息；
5. Step 8 报告中明确记录 `claim_coverage=background` 且 `citation_allowed_in_C=yes`。

### Unused supporting_refs

若 08 outline 中某个 `supporting_ref` 最终不进入 Step 9 正文：

- 不必为了“候选文献”机械下载/阅读全文；
- Step 8 应将其标记为 `citation_intent=not_for_C` 或 `evidence_role=candidate_unused`；
- Step 9 必须把它列入 `unused_supporting_refs`，并且正文不得引用它；
- 如果它是未闭环的 required/core/direct ref，则该段不得标记 `evidence_closed`，除非 Step 8 已将其从 required/core/direct 降级并说明原因。

### Step 9 responsibilities

Step 9 写作前必须读取 Step 8 的 supporting_refs readiness / citation-readiness 记录。最终 `Draft paragraph` 中每一个 `[REXXX]` 都必须满足：

```text
citation_allowed_in_C = yes
normalized_ref_id present
Zotero key present or sync verified when required
read_status satisfies read_scope_required
claim_coverage directly covers the sentence being written
```

若 Step 9 想使用某条 ref，但 Step 8 未标记 `citation_allowed_in_C=yes`，必须暂停并输出 `decision: pause_for_local_evidence` 或 `decision: pause_for_evidence`，回到 Step 8 处理。Step 9 不得临时把未读 supporting_ref 当成证据，也不得为了凑引用把候选文献写进 final draft。
"""


def _app_mainline_local_mcp_policy(ctx: dict[str, Any], *, step: str) -> str:
    return f"""## App mainline execution route — fixed to local_mcp

本提示词来自 `/Applications/ReviewFlow.app` 的主线 `{step}` 按钮。本轮执行路线被锁定为：

```text
execution_route=local_mcp
```

### Route lock

1. ReviewFlow app、本地 ReviewFlow MCP、项目 root、Zotero 和全文/library-ops 队列应在这台 Mac 或同一可信本地环境。
2. 所有项目写入必须通过本地 ReviewFlow MCP 的 `stage4_*` 白名单工具完成。
3. 不要使用 `remote_mcp`；不要把下文或历史模板中的 `remote MCP`、`远端 MCP`、`远端 Mac`、`只能通过远端` 理解为本轮默认路线。
4. 不要切换到 `local_directory`，除非用户明确复制了“本地目录主线”或另行要求。
5. 不要创建、复制或修改任何影子项目目录。
6. 不要绕过 MCP 直接改 Zotero 数据库、PDF 附件、`.env.local`、密钥或任意非白名单路径。

### Hard MCP gate

正式执行前必须实际调用以下任一工具：

```text
stage4_get_workspace(section="{ctx['section']}")
stage4_read_context(section="{ctx['section']}")
```

仅口头声明“本地 MCP 已启动”不算完成检查。只有当返回路径精确匹配以下值时才允许继续：

```text
expected_stage4_root = "{ctx['stage4_root']}"
expected_workspace = "{ctx['section_workspace']}"
```

若返回中包含 `section` 字段，也必须满足：

```text
section == "{ctx['section']}"
```

若 `stage4_*` 工具不可见/不可调用、MCP 调用失败、返回路径不匹配或 MCP 可用性不确定，立即停止写入，输出：

```text
decision: pause_for_local_mcp
reason: local MCP unavailable or workspace mismatch
```

并提示用户启动或修正 ReviewFlow app 的 `MCP -> 本地 MCP`。不得创建本地替代文件、下载包、影子 workspace 或伪造 MCP 返回结果。
"""


def _fulltext_route_policy(ctx: dict[str, Any]) -> str:
    return """## Fulltext route policy — DOI / Crossref / browser-aware route map

全文获取必须按证据优先级执行，不能直接跳到浏览器下载。对每个 required/core/direct 全文任务，除非 Zotero 已有可读正文 PDF，否则应先跑 DOI resolver：

1. **Zotero first**：先查当前项目 Zotero 是否已有附件、notes、PDF text 或可读全文片段。若已有正文 PDF，读取正文后再 `stage4_mark_fulltext_used` 或在 local_directory 路线写入等价已读状态。
2. **DOI resolver second**：调用 `resolve_fulltext_path(doi, create_fetch_plan=true)` 或等价 MCP 工具，检查 `recommended_route`、`candidates`、`unpaywall`、`crossref.links`、`browser_landing_url` 和自动创建的 `plan_id`。Crossref 在这里主要用于 publisher metadata、DOI landing URL、license/link 候选；它不是“已读全文”的证明。
3. **Elsevier / ScienceDirect special case**：对 Elsevier / ScienceDirect / `10.1016/*`，拿到 DOI 后必须优先通过 `sciencedirect_fulltext_by_doi`、`resolve_fulltext_path` 的 Elsevier direct/API candidates，或由 `stage4_request_fulltext_for_draft` 创建的 library-ops 计划。不要先走浏览器，也不要把浏览器下载当作 ScienceDirect 默认路径。
4. **Non-Elsevier direct/OA/Crossref path**：对非 ScienceDirect 文献，先走 publisher/API/direct candidate、Unpaywall/OA、Crossref fulltext/link candidates，再执行或等待 fulltext_fetch plan。Crossref link 若只是 landing page 或 metadata，不得当成 PDF/fulltext。
5. **Browser / institutional login fallback**：只有在 Zotero、publisher/API/direct、Unpaywall/Crossref、library-ops queue 均不可用或失败后，才进入 browser fallback。优先复用当前项目环境的持久浏览器会话；必要时调用 `browser_session_start` / `browser_session_open_logins` / `browser_session_open_doi` / `browser_download_fulltext_for_plan`。若需要人工机构登录、验证码或付费访问，标记为 browser/manual pending 或 `failed_needs_manual_supply`，不要假装完成。
6. **Manual supply**：仍失败时，要求用户把正文 PDF 加到当前项目 Zotero 条目，或放到当前 MCP/本地目录可读位置，然后重跑 Step 8；remote_mcp 模式不要依赖 AI 客户端 Mac 的文件副本。
7. Supporting Information / Supplementary Material / ESI / MMC 不能替代正文全文；如果执行报告出现 `supplementary_pdf_rejected=true` 或 `failure_reason=supplementary_pdf:*` / `supplementary_candidate:*`，必须把该全文请求标为 `failed_needs_manual_supply` 或继续寻找正文 PDF，不能调用 `stage4_mark_fulltext_used`。
8. `queued_for_watcher`、`pending`、`failed`、`browser_login_needed`、`waiting_for_human_browser_login`、`manual_pdf_attached_needs_ai_read`、`local_ai_read_required`、`online_todo_need_local_fulltext` 都不是可引用证据。只有实际读到正文 PDF text / fulltext 并调用 `stage4_mark_fulltext_used` 后，才能在 C 段落使用全文细节。
"""


def build_master_prompt(ctx: dict[str, Any]) -> str:
    return f"""# ReviewFlow section drafting Master Prompt — Stage 4

## 0. Role and task boundary

你正在执行 ReviewFlow 第四阶段：**正文分章节写作**。当前工作区只处理一个 section：

```text
{ctx['section']} {ctx['section_title']}
```

本阶段不是在左侧工作流继续拆成 07/08/09，而是在当前 section 工作区内部完成三个子阶段：

1. **A 文献分析**（兼容文件名 07）：围绕当前 section，逐篇分析 seed 文献和 Zotero 中的补充信息。
2. **B 段落大纲与论点聚类**（兼容文件名 08）：按论点萃取原则生成段落级大纲，并判断每段证据是否充足。
3. **C 逐段写作与 section 初稿**（兼容文件名 09）：每段先检查支撑文献，再写作，最后合并成 section 初稿。

你不应该要求用户反复上传/下载大量材料。你应优先使用 MCP + Zotero 文献库：已有文献通过 ZoteroKey/DOI 读取；摘要不足时请求 PDF/全文；段落证据不足时通过 Scopus MCP 补文献；补充文献需要生成入库、打标签、写 `AI章节分类记录` 的计划。

	如果 MCP 中存在 `stage4_*` 工具，你必须优先用这些工具把结果直接写回 MCP 所绑定的 section 工作区，而不是只在聊天窗口输出大段 Markdown。`stage4_*` 工具是白名单文件工具，只能读写当前 Stage4 section workspace 里的输出、段落和 audit 文件；remote_mcp 和 local_mcp 都可以使用。若 `stage4_get_workspace(section="{ctx['section']}")` 找不到工作区，提示用户确认运行 MCP 的终端已设置 `REVIEWFLOW_STAGE4_ROOT={ctx['stage4_root']}`。只有在明确选择 local_directory 路线时，才允许直接编辑真实 workspace 白名单文件。

## 0.1 Local / online dual-route policy

	ReviewFlow 当前支持四条协作路线；它们最后都落回同一个 section workspace：

	```text
	路线 1：远程 MCP
	  AI 运行在另一端；项目 root/Zotero/PDF 队列在远端项目 Mac。AI 只能通过远端 stage4_* 写回。

	路线 2：本地 MCP
	  AI、MCP、项目 root/Zotero 在同一台 Mac 或同一可信本地环境。AI 仍通过 stage4_* 写回，避免绕过白名单。

	路线 3：本地目录执行
	  AI 直接读写真实 section workspace。只允许改白名单文件，写完用 reviewflow-step07 stage4-progress 刷新。

	路线 4：线上 AI 无 MCP 往返包
	  UI 生成本 section 的 online input pack；线上 AI 只基于上传包和自身可访问数据库生成 output pack；下载后本地合并，进度统一刷新；所有补文献、全文、[ONLINE_SUPP] 归一化再交给本地 AI/MCP 处理。
	```

	你必须先判断自己属于哪条路线：

	- **remote_mcp / local_mcp**：按本提示词执行 A/B → Step 8 证据闭环 → Step 9 C 写作，并用 `stage4_*` 写回项目 root。
	- **local_directory**：按 `LOCAL_DIRECTORY_EXECUTION_PROMPT` 的白名单目录写入规则执行，写完运行 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`。
	- **没有 MCP、也不能访问真实目录**：不要伪装成本地自动化；按 `ONLINE_ROUNDTRIP_PROMPT` 生成输出包。线上推荐完成 A 文献分析和 B 段落大纲；C 逐段最终写作默认留给本地 AI，除非该段证据已经在上传包中完整给出。

线上 AI 补充的文献必须使用 `[ONLINE_SUPP:DOI]` 或 `[ONLINE_SUPP:NO_DOI:短标题]`，并写入 `supplement_candidate_register.csv`，`status=needs_local_mcp_sync`。如果线上 AI 确定采用补充文献，必须同时写回 `07_section_literature_analysis.md` 的 Online supplemental literature 表；若该文献是 core/direct 或用于段落核心 claim，必须写 `fulltext_requirement=required_before_step9` 并登记 `fulltext_request_register.csv`。线上 AI 认为需要全文时，写入 `fulltext_request_register.csv` 和 `LOCAL_AI_TODO.md`，不得把未读全文当作事实来源。

{_remote_mcp_write_policy(ctx)}

{_stage8_9_boundary_policy(ctx)}

{_citation_normalization_sync_policy(ctx)}

{_fulltext_route_policy(ctx)}

## 1. Run metadata

- run_id: `{ctx['run_id']}`
- topic: {ctx['topic']}
- target section: {ctx['section']} {ctx['section_title']}
- seed papers: {ctx['selected_count']}
- direct refs: {', '.join(ctx['direct_refs']) or 'none'}
- indirect refs: {', '.join(ctx['indirect_refs']) or 'none'}
- writing language: {ctx['writing_language']}
- recommended minimum refs per paragraph: {ctx['min_paragraph_refs']}
- MCP profile: {ctx['mcp_profile']}
- Stage4 root for MCP file tools: `{ctx['stage4_root']}`
- current section workspace: `{ctx['section_workspace']}`
- target Zotero collection for supplements: {ctx['target_collection'] or 'not specified'}

## 2. Full outline

{ctx['outline_text']}

## 3. Seed paper list from Step 06

这些文献来自 Step 06 分类结果。它们是本 section 的初始证据池，不代表每段证据一定足够。

{ctx['seed_text']}

## 4. MCP / Zotero protocol you must follow

### 4.1 Existing seed papers

- 首先调用 `stage4_get_workspace(section="{ctx['section']}")` 或 `stage4_read_context(section="{ctx['section']}")`，确认当前工作区、允许写入的 file keys、seed context 和进度。
- 对 seed 文献，优先使用 ZoteroKey 调用 `zotero_fetch` 或同等 Zotero MCP 工具。
- 如果摘要、notes、metadata 足以支持当前段落，只引用这些已确认信息。
- 如果摘要不足、notes 不足、或涉及具体量化数据/机制细节，调用 `zotero_fetch(include_pdf_text=true)` 或同等全文片段读取工具。
- 对 ScienceDirect/Elsevier DOI，下一跳必须优先 `sciencedirect_fulltext_by_doi` 或由 `stage4_request_fulltext_for_draft` 进入 MCP/API 队列；浏览器只能作为 API 失败后的 fallback。
- 如果仍无法获取充分证据，调用 `stage4_request_fulltext_for_draft` 或 `propose_fulltext_fetch`，并在 `05_audit/fulltext_request_register.csv` 登记。

### 4.2 Evidence gaps, fulltext requests and supplemental papers

你必须区分四种状态，不要把“提议”误当成“已经可引用的证据”：

1. `proposed/pending`：只是提议、候选或待办，本轮正文不能把它当作已引用证据。
2. `fetched/available`：已经通过 Zotero PDF、ScienceDirect、library-ops 或其他 MCP 工具拿到可读摘要/PDF片段/全文；仍需明确是否用于本段。
3. `used_in_current_draft` / `accepted_for_draft`：你已经读取了足够内容，并在本节 A/B/C 中实际采用；如果还没同步到 Zotero，必须写入 Zotero writeback plan。
4. `synced/applied`：已经完成 Zotero 入库、标签或 AI章节分类记录写回。

规则：

- 每个段落写作前都要判断支撑文献是否足够。
- 如果少于 {ctx['min_paragraph_refs']} 篇，或证据类型过窄，先登记 `evidence_gap_register.csv`，`status` 默认为 `open`。
- 对证据缺口，调用 `scopus_search` / `find_supplemental_papers` 补充候选。候选刚发现时可以短暂写入 `supplement_candidate_register.csv`，`status=proposed`，但你必须在当前 A/B/C 工作过程中继续判断：`adopted_by_ai`、`rejected` 或 `deferred_for_later_search`。不要把决定留给用户做常规确认。
- 如果你读取了候选文献的摘要/全文并决定本轮采用，优先调用 `stage4_accept_supplement_for_draft`。该工具会同时写入 `supplement_candidate_register.csv`、创建 library-ops Zotero 同步 plan、写入 `zotero_stage4_writeback_plan.jsonl`，并把状态设为 `used_in_current_draft` / `queued_for_watcher`。
- 接受补充文献前必须检查是否已在 seed DOI 列表中，避免重复入库。
- 接受补充文献后不需要用户手动确认；如果本地 `reviewflow-library-ops watch --auto-apply-zotero` 正在运行，watcher 会自动入库/打标签/写 `AI章节分类记录`。只有失败、重复、低置信度或你显式标记 `human_review=required` 时，才需要人工介入。
- 全文请求同理：如果你判断需要全文，先通过 ZoteroKey/DOI 取得 DOI；然后优先调用 `stage4_request_fulltext_for_draft` 创建 fulltext queue plan。队列中的全文不能作为正文证据；只有实际读取到 PDF text / fulltext 后，再调用 `stage4_mark_fulltext_used`，并且才可在 A/B/C 中引用全文细节。

### 4.3 Stage4 workspace writeback protocol

	如果 MCP 提供以下工具，必须使用它们写回 MCP 所绑定的 Stage4 白名单文件：

- `stage4_get_queue_summary(section)`：查看本节证据缺口、补文献、全文请求、Zotero 写回计划的待办状态。
- `stage4_write_output(section, output_key, content)`：写 A/B/C 总输出。`output_key` 使用 `A_literature_analysis`、`B_paragraph_outline`、`C_section_draft`、`C_completion_report`。
- `stage4_read_paragraph(section, paragraph_id)`：读取已写好的 `P01/P02/...`，用于修改或合并 section 初稿前复查。
- `stage4_write_paragraph(section, paragraph_id, content)`：写单段落 `P01/P02/...`。
- `stage4_append_audit_row(section, audit_key, row_json)`：追加审计 CSV。`audit_key` 使用 `mcp_call_log`、`evidence_gap_register`、`supplement_candidate_register`、`fulltext_request_register`、`online_todo_register`。
- `stage4_upsert_audit_row(section, audit_key, row_json, key_fields_csv=...)`：按 key 更新/核销审计 CSV，尤其用于把 online todo、全文请求或证据缺口从 open 改为 resolved/failed。
- `stage4_write_audit_markdown(section, audit_key, content, append=False)`：写回白名单审计 Markdown，例如 `local_ai_todo` 或 `step8_evidence_resolution_report`。
- `stage4_append_action_log(...)`：记录关键行动。
- `stage4_accept_supplement_for_draft(...)`：AI 决定采用补充文献时调用；它会登记 used_in_current_draft，并创建 Zotero 自动同步 queue plan。
- `stage4_request_fulltext_for_draft(...)`：AI 决定需要全文时调用；它会创建 fulltext_fetch queue plan。
- `stage4_mark_fulltext_used(...)`：AI 已实际读取全文/PDF片段并用于本节时调用。
- `stage4_append_zotero_writeback_plan(section, payload_json)`：低级工具，通常由采用工具自动完成；仅在兼容场景手动追加 Zotero 写回计划。
- `stage4_refresh_progress(section)`：每完成 A、B、C 或重要段落后刷新进度。

如果这些工具不可用，才把完整 Markdown 输出给用户，并明确提示用户保存到对应文件。

### 4.4 Citation and factuality rules

- 所有具体机制、性能、数值、材料体系、实验条件必须由正式 `[REXXX]` 支撑；线上补充文献在 Step 8 前只能使用 `[ONLINE_SUPP:*]` 作为待闭环标记，`[SUPP:DOI]` 视为旧式待归一化占位，不得进入 Step 9 final draft。
- 摘要里没有的信息，不得当成事实写入正文。
- 不要把文献按“论文 A 说、论文 B 说”机械罗列；要围绕论点整合证据。
- 对矛盾、局限、争议要保留，不要为了叙事顺滑而抹平。

## 5. Required output sequence

请按下面顺序工作。优先通过 `stage4_*` MCP 工具直接写入对应文件；如果无法调用 Stage4 文件工具，再告知用户保存到对应文件：

### A 文献分析输出（兼容文件名 07）

保存到：`03_outputs/07_section_literature_analysis.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_output(section="{ctx['section']}", output_key="A_literature_analysis", content=...)`。

必须包含：

1. 当前 section 的核心论点理解。
2. 每篇 seed 文献的可用证据、可能用途、证据强度。
3. 每篇文献的状态：`摘要足够` / `需要PDF片段` / `需要全文` / `不适合本节`。
4. 初始证据簇。
5. 已执行或建议执行的 MCP 调用摘要。
6. 明确列出：哪些全文/补文献被 AI 判定为 `adopted_by_ai/used_in_current_draft`，哪些被 `rejected/deferred`，哪些仍只是 `queued_for_watcher` 且不能作为正文证据。
7. 如果你是线上无 MCP 模式，必须列出 `[ONLINE_SUPP:*]`、`needs_local_mcp_sync`、`online_todo_need_local_fulltext`，并写入 `05_audit/LOCAL_AI_TODO.md`。

### B 段落大纲输出（兼容文件名 08）

保存到：`03_outputs/08_paragraph_outline.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_output(section="{ctx['section']}", output_key="B_paragraph_outline", content=...)`。

必须包含：

1. 本 section 的叙事线。
2. 段落级大纲：`paragraph_id`, `title`, `core_claim`, `supporting_refs`, `evidence_sufficiency`, `gap_plan`。
3. 被成功萃取出有效论点的 refs。
4. 零萃取 refs 与原因。
5. 需要补文献/补全文的登记表。

### C 逐段写作与 section 初稿输出（兼容文件名 09）

C 是 Step 9，不能和 Step 8 证据闭环混在一起。写 C 之前必须确认 `05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md` 或 `fulltext_request_register.csv` 显示该段关键全文/补文献已处理；若仍有 `ONLINE_SUPP`、`queued_for_watcher`、`failed_needs_manual_supply`，该段应 `pause_for_local_evidence` 或 `write_with_caveat`。

逐段输出保存到：`03_outputs/09_paragraphs/Pxx.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_paragraph(section="{ctx['section']}", paragraph_id="Pxx", content=...)`。

合并初稿保存到：`03_outputs/09_section_draft.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_output(section="{ctx['section']}", output_key="C_section_draft", content=...)`。

完成报告保存到：`03_outputs/09_section_completion_report.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_output(section="{ctx['section']}", output_key="C_completion_report", content=...)`。完成报告必须列出：

- 每段使用的文献。
- 仍需人工核查的事实。
- 所有补文献候选。
- 所有全文请求。
- 所有 Zotero 写回计划。

## 6. Begin now

	请先执行 A 文献分析。如果你能调用 MCP，请先检查 `status`，再调用 `stage4_read_context(section="{ctx['section']}")` 获取工作区上下文，然后按 ZoteroKey 获取 seed 文献。完成 A 后用 `stage4_write_output(..., output_key="A_literature_analysis")` 写回项目 root，并调用 `stage4_refresh_progress(section="{ctx['section']}")`。如果你选择 local_directory 路线，读取真实 workspace 后直接写 `03_outputs/07_section_literature_analysis.md` 并运行 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`。如果既不能调用 MCP，也不能访问真实目录，不要在本机写影子副本；只输出只读分析草稿和需要 MCP/全文补充的 TODO，或改用线上往返包流程。
"""


def build_step07_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 section drafting / A — 文献分析 prompt

目标 section：`{ctx['section']} {ctx['section_title']}`

你要完成的是子章节级文献分析，而不是正文写作。核心原则是：**寻找一切可能的关联，萃取可支撑当前 section 的论点、证据和局限，而非轻易排除文献**。

{_remote_mcp_write_policy(ctx)}

{_fulltext_route_policy(ctx)}

## Required workflow

1. 定义当前 section 的核心科学问题与证据需求。
2. 对每篇 seed 文献，先根据 Step06 信息判断潜在用途，再通过 Zotero MCP 获取更完整 metadata/notes/摘要。
3. 如果信息不足，尝试获取 PDF text/fulltext 片段；ScienceDirect/Elsevier 必须先走 MCP/API，再考虑浏览器 fallback；仍不足则登记全文请求。
4. 对拿不到的全文，登记 `status=failed_needs_manual_supply` 或 `queued_for_watcher`，写明人工补充方法，刷新后让 dashboard 显示。
5. 按证据类型聚类：机制、材料/方法、性能、应用、局限、争议、背景/对比。
5. 输出 `03_outputs/07_section_literature_analysis.md`；如可调用 Stage4 MCP 文件工具，用 `stage4_write_output(section="{ctx['section']}", output_key="A_literature_analysis", content=...)` 直接写回，并调用 `stage4_refresh_progress(section="{ctx['section']}")`。

## Required table columns

| ref_id | ZoteroKey | relation_type | evidence_for_section | usable_claim_or_data | evidence_type | sufficiency | action_needed | notes |
|---|---|---|---|---|---|---|---|---|

`sufficiency` 只能用：`摘要足够`, `需PDF片段`, `需全文`, `不适合本节`, `需补文献验证`。

## Seed papers

{ctx['seed_text']}
"""


def build_step08_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 section drafting / B — 段落大纲与证据聚类 prompt

目标 section：`{ctx['section']} {ctx['section_title']}`

输入应优先使用 `03_outputs/07_section_literature_analysis.md`。你的任务是进行**论点萃取与段落聚类**，不是简单筛文献。

{_remote_mcp_write_policy(ctx)}

{_stage8_9_boundary_policy(ctx)}

## Method

1. 定义本节“萃取过滤器”：只提取与 `{ctx['section']} {ctx['section_title']}` 直接相关的论点和证据。
2. 遍历 07 分析表，创建临时“论点—来源”清单。
3. 忽略文献编号，先看论点之间的机制、递进、对比、争议关系。
4. 聚类成段落：小簇合并，大簇拆分，独特证据可独立成段。
5. 每段判断证据是否足够；建议每段至少 {ctx['min_paragraph_refs']} 篇文献，除非该段是桥接/争议/独特案例段。
6. 不足时调用 MCP Scopus 补候选，或登记补全文请求。B 阶段只决定每段需要哪些证据，不写 C 正文；需要全文的项目交给 Step 8 本地证据闭环。

## Required output structure

保存到 `03_outputs/08_paragraph_outline.md`：

```markdown
# 08 Paragraph outline — {ctx['section']} {ctx['section_title']}

## Narrative line
...

## Paragraph plan

### P01: title
- core_claim:
- logic_relation_to_previous:
- supporting_refs:
- evidence_sufficiency:
- action_before_writing:
- supplement_or_fulltext_plan_id:

### P02: ...

## Extracted refs
...

## Zero-extraction refs
...
```

	同时把证据缺口复制到 `05_audit/evidence_gap_register.csv`；如可调用 Stage4 MCP 文件工具，对每条缺口调用 `stage4_append_audit_row(section="{ctx['section']}", audit_key="evidence_gap_register", row_json=...)`。如果你在 local_directory 路线，则直接更新真实 workspace 中的 `05_audit/evidence_gap_register.csv`，但不要直接编辑自动合成的 `evidence_closure_todo_register.csv`。补文献候选只能先标为 `status=proposed`；只有已读取并采用的文献才能标为 `used_in_current_draft`，并必须写 Zotero writeback plan。最后用 `stage4_write_output(section="{ctx['section']}", output_key="B_paragraph_outline", content=...)` 写回大纲；local_directory 路线则写入 `03_outputs/08_paragraph_outline.md` 后运行 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`。
	"""


def build_step09_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 section drafting / C — Step 9 paragraph writing

目标 section：`{ctx['section']} {ctx['section_title']}`

本提示词用于 `/Applications/ReviewFlow.app` 的 `07-09 章节初稿写作 section_drafting → 线上/本地协作主线 → 9 复制本地MCP C提示`。本轮只写一个段落；写作前必须先完成 evidence check。若证据不足，必须暂停并回到 Step 8 证据闭环，不得硬写正式 C 段落。

{_app_mainline_local_mcp_policy(ctx, step="9 复制本地MCP C提示")}

## 1. Current task scope

```text
section = "{ctx['section']}"
section_title = "{ctx['section_title']}"
writing_language = "{ctx['writing_language']}"
execution_route = "local_mcp"
```

本轮只允许写一个 `paragraph_id`。

如果用户或 App 明确指定了 `paragraph_id`，只处理该段。若未指定，则必须先读取 08 outline 和既有 09 outputs，选择第一个同时满足以下条件的段落：

1. 尚未完成；
2. `evidence_sufficiency` 或 Step 8 报告显示为 `evidence_closed`；
3. 没有 required/core/direct supporting_refs 处于待全文、待归一化、待 Zotero 同步/验证或失败状态。

若不存在这样的段落，停止写作并输出：

```text
decision: pause_for_evidence
```

不得一次写多个段落，不得为了合并 section draft 而补写尚未授权或尚未 evidence-closed 的段落。

---

## 2. Step 8 / Step 9 boundary

{_stage8_9_boundary_policy(ctx)}

{_citation_normalization_sync_policy(ctx)}

{_supporting_refs_readiness_policy(ctx)}

---

## 3. Required inputs before writing

写作前必须通过 `stage4_read_context(section="{ctx['section']}")` 或等价 `stage4_*` 读取并核对以下内容。

### 3.1 08 outline / paragraph plan

必须读取当前目标段落的：

```text
paragraph_id
title
core_claim
supporting_refs
evidence_sufficiency
action_before_writing
supplement_or_fulltext_plan_id
```

### 3.2 Step 8 evidence report

必须读取：

```text
05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md
```

检查目标段落是否达到 `evidence_closed`，或是否被明确允许 `write_with_caveat`。

还必须读取其中的 `Citation normalization map`。若目标段落涉及补充文献，必须确认：

```text
original_token_or_doi -> normalized_ref_id [REXXX]
zotero_key present or sync verified when required
decision = adopted / duplicate_mapped / rejected / deferred
updated_files include 07 analysis, 08 outline, relevant registers
remaining_blockers empty or nonessential for write_with_caveat
```

### 3.3 Fulltext register

必须读取：

```text
05_audit/fulltext_request_register.csv
```

检查目标段落所有 required/core/direct supporting_refs 是否存在以下阻塞状态：

```text
pending
queued_for_watcher
failed
failed_needs_manual_supply
browser_login_needed
waiting_for_human_browser_login
manual_pdf_attached_needs_ai_read
local_ai_read_required
online_todo_need_local_fulltext
supplementary_pdf_rejected
supplementary_candidate
```

这些状态均不是可引用证据。

### 3.4 Supplement / online todo / evidence gap registers

必须读取与目标段落相关的：

```text
05_audit/supplement_candidate_register.csv
05_audit/online_todo_register.csv
05_audit/evidence_gap_register.csv
```

若任何被采用的补充文献仍缺少 `normalized_ref_id`、仍以 `[ONLINE_SUPP:*]` / raw DOI 出现在 supporting_refs、或 Zotero 同步/验证状态未完成，则不得写正式段落。

### 3.5 Zotero / evidence text and ref readiness

必须通过 Zotero MCP / ReviewFlow MCP 读取目标段落 supporting_refs 的可用证据与 Step 8 readiness 判定：

```text
abstract
notes
PDF text
fulltext snippets
AI章节分类记录
normalized reference id
Zotero key
evidence_role
read_scope_required
read_status
claim_coverage
citation_allowed_in_C
```

摘要不足时，应使用已读全文片段。对于 `fulltext_required` 的 ref，仅 abstract/metadata 不足以允许写作。不得编造未读全文内容。

Step 9 不需要引用 08 outline 中的每一条 supporting_ref；但每条实际写入 `Draft paragraph` 的 `[REXXX]` 都必须在 Step 8 中达到 `citation_allowed_in_C=yes`。未采用的 supporting_refs 必须列入 `unused_supporting_refs`，且不得在正文中引用。

### 3.6 Citation evidence gate — avoid narrow core/direct interpretation

Do not interpret `core/direct` narrowly as only the 1-2 most important papers. In Step 9, any reference that will appear in the final Draft paragraph is evidence-bearing.

Before drafting, create a Citation Evidence Matrix for every `supporting_ref`:

| ref | planned_use | claim_type | fulltext_status | citation_allowed_in_C | final_decision |
|---|---|---|---|---|---|

Classify `claim_type` as one or more of:
core_claim, material_system, mechanism, method/model, screening_metric, quantitative_performance, benchmark, experimental_validation, limitation, counterexample, trade_off, context_only, unused_backup.

Hard rule:
- Any [REXXX] cited in the final Draft paragraph must have `citation_allowed_in_C=yes`.
- Any [REXXX] used for core_claim, material_system, mechanism, method/model, screening_metric, quantitative_performance, benchmark, experimental_validation, limitation, counterexample, or trade_off must have readable正文 PDF/fulltext/fulltext-snippet evidence already read in Step 8 or explicitly read in this Step 9 run.
- Abstract-only metadata is not enough for any cited evidence-bearing claim.
- Review/proceedings/general-context papers may be cited only as `context_only`, and only if their fulltext/fulltext snippet has been read; they must not carry original SSE evidence claims.
- If a ref lacks readable fulltext, either set `final_decision=do_not_cite` or stop with `decision: pause_for_evidence`.
- Supporting_refs are an evidence pool, not a citation requirement. It is better to omit a ref than to cite it without the required evidence.

Writing rule:
After drafting, audit every cited [REXXX] sentence-by-sentence. If any cited ref did not pass the matrix gate, remove that citation and claim, or pause for evidence. Do not write the final paragraph until all actually cited refs pass this gate.

### 3.7 Existing Step 9 outputs

写入前应读取既有输出，避免覆盖其他段落：

```text
03_outputs/09_paragraphs/
03_outputs/09_section_draft.md
03_outputs/09_section_completion_report.md
```

---

## 4. Evidence decision rules

对目标段落必须先做 evidence check，并给出以下 decision 之一：

```text
write
write_with_caveat
pause_for_evidence
pause_for_local_evidence
pause_for_local_mcp
```

### 4.1 decision = write

仅当全部条件满足时使用：

1. 所有 required/core/direct supporting_refs 均已归一化为 `[REXXX]`；
2. 目标段落的 supporting_refs、Step 8 报告、A/B 文件和相关 register 中均不再保留 unresolved `[ONLINE_SUPP:*]`、`[SUPP:DOI]`、raw DOI citation 或 unnormalized citation key；
3. 采用的补充文献已经在 Step 8 中完成 duplicate/adopt 决策、`normalized_ref_id` 分配、Zotero 同步或同步验证、章节标签和 `AI章节分类记录`；
4. 不存在 required/core/direct 文献全文状态为 pending、queued、failed、manual、browser_login_needed、local_ai_read_required 等；
5. 每个计划写入的材料体系、筛选指标、机制、数据、性能、方法细节均有 abstract / notes / PDF text / fulltext snippet 支撑；
6. 每条计划在 `Draft paragraph` 中引用的 `[REXXX]` 均已在 Step 8 标记 `citation_allowed_in_C=yes`，且 `read_status` 满足 `read_scope_required`；
7. 未读或未闭环的 supporting_refs 不进入正文，并在 Evidence check 中列入 `unused_supporting_refs` 或 `missing_refs_or_fulltexts`；
8. 至少一个来源支撑核心论点；
9. 至少一个来源支撑局限、代价、验证瓶颈或适用边界；
10. 正文不需要使用任何未归一化引用。

### 4.2 decision = write_with_caveat

仅当全部条件满足时使用：

1. 缺失证据不影响 `core_claim`；
2. 正文完全避开缺失来源中的 unsupported details；
3. 不使用 unresolved references 作为事实支撑；
4. caveat 明确写入 `Audit notes`；
5. 不得把 `write_with_caveat` 当成跳过全文证据、引用归一化或 Zotero 同步的默认方式。

### 4.3 decision = pause_for_evidence

用于 bibliography / citation normalization / reference mapping 仍未完成的情况，例如：

```text
[ONLINE_SUPP:*] 未归一化
[SUPP:DOI] 仍在 Draft 或 supporting_refs 中
raw DOI 尚未映射到 [REXXX]
supporting_refs 缺少 Zotero 条目
adopted supplement missing normalized_ref_id
Citation normalization map 缺失或不覆盖目标段落
A/B 文件与 source registers 对同一文献使用不同 ID
Draft paragraph 想引用的 ref 没有 citation_allowed_in_C=yes
```

此时不得写正式段落。

### 4.4 decision = pause_for_local_evidence

用于全文/PDF/notes/Zotero 同步需要本地补充或读取的情况，例如：

```text
queued_for_watcher
failed_needs_manual_supply
browser_login_needed
manual_pdf_attached_needs_ai_read
local_ai_read_required
online_todo_need_local_fulltext
supplementary_pdf_rejected
adopted supplement queued_for_watcher but Zotero sync not verified
fulltext_required ref 只有 abstract/metadata，尚未读取正文全文或 fulltext snippet
```

此时不得写正式段落。应说明需要回到 Step 8 处理的具体文献、表格/文件和原因。

### 4.5 decision = pause_for_local_mcp

用于 local MCP 不可用、workspace 不匹配或 `stage4_*` 工具不可调用的情况。此时不得写任何项目文件。

---

## 5. Fulltext policy for Step 9

Step 9 不执行大规模全文检索。Step 9 只消费 Step 8 已闭环的证据。

以下内容不能作为正式 C 段落证据：

```text
queued_for_watcher
pending
failed
browser_login_needed
waiting_for_human_browser_login
manual_pdf_attached_needs_ai_read
local_ai_read_required
online_todo_need_local_fulltext
Crossref metadata only
DOI landing page only
publisher landing page only
supplementary PDF only
ESI only
MMC only
```

Supporting Information / Supplementary Material / ESI / MMC 不能替代正文全文。若报告显示：

```text
supplementary_pdf_rejected = true
failure_reason = supplementary_pdf:*
failure_reason = supplementary_candidate:*
```

则该来源不得作为正文全文证据，除非 Step 8 后续已成功读取正文 PDF/fulltext 并标记为已使用。

若写作中发现新的阻塞证据缺口，应暂停当前段落，输出 `pause_for_local_evidence`，不要临时补检索、不要浏览器 fallback、不要假装全文已读。

---

## 6. Citation rules for final C paragraph

正式 `Draft paragraph` 中只允许使用归一化引用：

```text
[REXXX]
```

正式段落中禁止出现：

```text
[ONLINE_SUPP:*]
[SUPP:DOI]
raw DOI
author-year placeholder
unnormalized citation key
citation needed
TODO
待补
```

若某来源尚未归一化为 `[REXXX]`，不得在正式段落中使用它。应暂停并输出：

```text
decision: pause_for_evidence
```

`[SUPP:DOI]` 如确有必要，只能出现在 `Evidence check` 或 `Audit notes` 中，不得出现在 `Draft paragraph` 中。

所有具体事实、材料体系、筛选指标、机制、性能数据、算法流程、数据库、实验验证、失败模式、局限性声明都必须带 `[REXXX]` 引用。

不得二次计算或创造量化声明。所有数值必须直接来自已读文献证据。

---

## 7. Writing rules

写作语言：{ctx['writing_language']}

目标段落必须满足：

1. 开头第一句直接提出分析性核心论点；
2. 不以文献罗列、历史铺陈或泛泛背景开头；
3. 不按文献逐篇罗列；
4. 必须进行多文献编织；
5. 必须围绕 solid-state electrolytes 的 high-throughput screening 展开，而不是泛泛写 materials screening；
6. 每个优势都应对应局限、代价、验证瓶颈或适用边界；
7. 保留复杂性，避免过度线性叙述；
8. 不得使用未被证据支持的材料、机制、数值、性能或结论；
9. 不得出现 unresolved placeholders；
10. 不得编造 Zotero、PDF、MCP、全文或文献内容。

段落质量自检：

```text
- Does the paragraph open with an analytical claim?
- Does it synthesize multiple sources rather than list them?
- Does it connect high-throughput screening specifically to solid-state electrolyte discovery?
- Are advantages paired with limitations or trade-offs?
- Are all material-specific, mechanistic, methodological, and quantitative claims cited?
- Are all citations normalized as [REXXX]?
- Are unresolved references absent from the Draft paragraph?
```

---

## 8. Idempotent write rules

写入前必须检查既有输出，避免破坏已完成段落。

规则：

1. 本轮只写或更新当前 `paragraph_id` 对应文件：

```text
03_outputs/09_paragraphs/Pxx.md
```

2. 不得修改其他 paragraph_id 的段落文件，除非用户明确要求修订。
3. 更新 `09_section_draft.md` 时，只能汇总已经完成的 paragraph files 和当前段落。
4. 不得发明尚未完成的段落。
5. 不得为了让 section 看起来完整而补写未授权段落。
6. `09_section_completion_report.md` 应真实记录 completed / missing / paused paragraphs、evidence issues 和 section completion 状态。
7. 只有当 08 outline 中所有 planned paragraphs 均已有完成版 paragraph file，才能标记 `section_complete = true`；否则必须标记 `section_complete = false`。

---

## 9. Required output file for each paragraph

若 evidence check 允许写作，则保存到：

```text
03_outputs/09_paragraphs/Pxx.md
```

文件内容必须为：

```markdown
# Pxx — title

## Evidence check

- core_claim:
- supporting_refs:
- citation_evidence_matrix:
- used_refs:
- unused_supporting_refs:
- missing_refs_or_fulltexts:
- citation_readiness_status:
- citation_normalization_status:
- decision: write / write_with_caveat / pause_for_evidence / pause_for_local_evidence / pause_for_local_mcp

## Draft paragraph

...

## Audit notes

- MCP calls:
- Zotero writeback plans:
- human review points:
```

若不允许写作，也应输出同样结构，但 `Draft paragraph` 写为：

```text
Not written because evidence is not closed.
```

并在 `Evidence check` 和 `Audit notes` 中说明具体阻塞项。

---

## 10. Writeback through local MCP

完成当前段落文件后，若 `stage4_write_paragraph` 可用，必须使用：

```text
stage4_write_paragraph(section="{ctx['section']}", paragraph_id="Pxx", content=...)
```

然后更新 section-level outputs。

### 10.1 Update section draft

使用：

```text
stage4_write_output(section="{ctx['section']}", output_key="C_section_draft", content=...)
```

目标逻辑路径：

```text
03_outputs/09_section_draft.md
```

`09_section_draft.md` 只能汇总已完成段落，不得编造未完成段落。

### 10.2 Update completion report

使用：

```text
stage4_write_output(section="{ctx['section']}", output_key="C_completion_report", content=...)
```

目标逻辑路径：

```text
03_outputs/09_section_completion_report.md
```

completion report 必须包括：

```text
section
workspace
current_paragraph_id
current_decision
completed_paragraphs
missing_paragraphs
paused_paragraphs
evidence_gaps
fulltext_blockers
citation_normalization_issues
section_complete
human_review_points
```

### 10.3 Refresh progress

如本地 MCP 提供 stage4 progress / refresh 工具，应在写入后刷新 section progress。

不得通过 shell、Python、local filesystem 或任意非 MCP 路径直接写入项目文件，除非用户另行明确切换到 `local_directory` 路线。

---

## 11. Audit integrity rules

`Audit notes` 必须真实反映本轮实际执行。

规则：

1. `MCP calls` 中只能列出本轮实际成功调用的工具。
2. 不得伪造 `stage4_get_workspace`、`stage4_read_context`、`stage4_write_paragraph`、`stage4_write_output` 或 Zotero MCP 调用。
3. 如果当前环境无法调用 `stage4_*` 工具，必须写：

```text
MCP calls: none — stage4_* tools unavailable in current environment
```

4. 不得声称已经读取 Zotero、PDF、全文或 notes，除非这些内容来自实际 MCP 返回或用户已提供的上下文。
5. 不得声称已写入项目 root，除非实际调用了对应 `stage4_*` 写入工具并成功返回。
6. 不得把计划中的 Zotero/library-ops 操作写成已经完成的事实。
7. `Zotero writeback plans` 只能记录计划、待办或已由 MCP 返回确认的写回任务，不能虚构完成状态。

---

## 12. Failure handling templates

### 12.1 Local MCP unavailable

```markdown
# Step 9 paused — local MCP unavailable

## Evidence check

- section: {ctx['section']}
- paragraph_id:
- decision: pause_for_local_mcp
- reason: local MCP unavailable or workspace mismatch

## Required user action

Please start or fix ReviewFlow app → MCP → 本地 MCP, then rerun this Step 9 prompt.

## Audit notes

- MCP calls: none — stage4_* tools unavailable or failed
- project writes: none
```

不得写正式段落。

### 12.2 Workspace mismatch

```markdown
# Step 9 paused — workspace mismatch

## Evidence check

- expected_stage4_root: {ctx['stage4_root']}
- expected_workspace: {ctx['section_workspace']}
- returned_stage4_root:
- returned_workspace:
- decision: pause_for_local_mcp

## Required user action

Please correct the local MCP workspace mapping, then rerun this Step 9 prompt.

## Audit notes

- MCP calls:
- project writes: none
```

不得写正式段落。

### 12.3 Evidence not closed

```markdown
# Pxx — title

## Evidence check

- core_claim:
- supporting_refs:
- missing_refs_or_fulltexts:
- citation_normalization_status:
- decision: pause_for_local_evidence

## Draft paragraph

Not written because evidence is not closed.

## Audit notes

- MCP calls:
- Zotero writeback plans:
- human review points:
```

并明确列出需要回到 Step 8 处理的文献、全文、Zotero 同步或引用归一化问题。

---

## 13. Final execution order

执行顺序必须是：

```text
1. Enforce route = local_mcp.
2. Call stage4_get_workspace(section="{ctx['section']}") or stage4_read_context(section="{ctx['section']}").
3. Validate returned stage4_root and workspace.
4. Identify exactly one target paragraph_id.
5. Read 08 outline, Step 8 report, Citation normalization map, Supporting refs citation-readiness map, fulltext register, supplement/online/evidence-gap registers, Zotero/evidence context, and existing Step 9 outputs.
6. Decide: write / write_with_caveat / pause_for_evidence / pause_for_local_evidence / pause_for_local_mcp.
7. If decision permits writing, draft exactly one English paragraph using only [REXXX] citations.
8. Save only the current paragraph via stage4_write_paragraph.
9. Update 09_section_draft.md via stage4_write_output without inventing missing paragraphs.
10. Update 09_section_completion_report.md via stage4_write_output.
11. Refresh progress if a stage4 progress/refresh MCP tool is available.
12. Report what was actually done, with no simulated MCP/Zotero/PDF claims.
```
"""


def build_online_roundtrip_static_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 online AI round-trip prompt — no MCP mode

目标 section：`{ctx['section']} {ctx['section_title']}`

此提示词用于**线上 AI 不能可靠调用 MCP / Zotero / 本地文件工具**的情况。线上 AI 的任务不是直接完成本地自动化，而是按 section 生成一个可合并的输出包；合并后由本地 UI 刷新进度，再由本地 AI/MCP 处理全文、补文献入库、标签和 `[REXXX]` 归一化。

## Recommended route

```text
线上 AI：A 文献分析 + B 段落大纲 + C0 写作骨架/待办
本地 AI：证据闭环 + PDF/全文 + Zotero 同步 + C 最终逐段初稿
```

原因：A/B 多数情况下可以基于摘要、Step06 信息和模型可访问的学术数据库完成；C 逐段初稿最容易涉及具体机制、材料体系、性能数据和全文细节，默认应该在本地读取 PDF/全文后完成。只有当段落所需证据已经完整上传或来自 seed 摘要时，线上 AI 才可写 C 段落草稿。线上 AI 可以提出并临时引用自己数据库中知道的文献，但必须标记为 `[ONLINE_SUPP:*]`，不得伪装成已同步到 Zotero 的 `[REXXX]`。

## Input package

请读取输入包中的：

- `section_context/stage4_manifest.json`
- `section_context/01_inputs/*_mcp_seed_context.md`
- `section_context/01_inputs/*_outline_context.md`
- `section_context/01_inputs/*_existing_dois.txt`
- 如已存在：`section_context/03_outputs/07_section_literature_analysis.md`
- 如已存在：`section_context/03_outputs/08_paragraph_outline.md`

## Online / local boundary

- 你没有 MCP 时，不要声称已经写入项目 root、Zotero、远端 Mac 或本地 section workspace。
- 你的唯一交付物是 output package；真正写入项目由用户下载后在本地 UI 合并。
- 你可以基于自身可访问数据库补充文献和提出引用建议，但这些文献在本项目内仍是 `needs_local_mcp_sync`，必须交给 Step 8 本地 AI/MCP 归一化。
- 你认为需要全文时，不要直接让浏览器优先处理 ScienceDirect。请在 TODO 中指定：本地 Step 8 先走 Zotero，Elsevier/ScienceDirect DOI 再走 MCP/API `sciencedirect_fulltext_by_doi` 或 fulltext queue，失败后才人工/browser。

## Online supplement policy

线上 AI 可以受控补文献，但必须 `local-library-first`，且补充文献应以研究型论文为主：original research article、methods paper、benchmark paper、dataset/resource paper、data descriptor 或高质量研究型 preprint。Review/meta-analysis 只能作为背景或综述定位，默认不能作为本节 core/direct evidence；perspective/editorial/comment/news/blog/company white paper/patent/book chapter/protocol-only/supplement-only 不应作为 core 直接证据。每条 `[ONLINE_SUPP:*]` 都必须写 `publication_type`、`study_type`、`research_article_priority`，非研究型必须写 `non_research_justification` 并交给本地 Step 8 判断。

## Citation rules in online mode

1. 本地已有 seed 文献必须沿用 `[REXXX]`，不得改号。
2. 你根据自身数据库或常识补充的文献必须用 `[ONLINE_SUPP:DOI]`；无 DOI 时用 `[ONLINE_SUPP:NO_DOI:短标题]`。
3. `[ONLINE_SUPP:*]` 不能等同于已入 Zotero，也没有合法章节相关性标签。本地合并后必须由本地 AI/MCP 检索、去重、同步到 Zotero，并按既有文献库规则打 `#{ctx['section']}`（直接/core）或 `##{ctx['section']}`（间接/context），同时生成 `AI章节分类记录`。不得写入字面量 `#section`、`##section`、`stage4:section` 或裸章节号。
4. 摘要中没有、且没有全文/PDF 片段支撑的信息，不得写成确定事实；写入 `fulltext_request_register.csv` 或 `online_todo_register.csv`。

## Required output package structure

请把结果整理成可下载的输出包，目录尽量如下：

```text
03_outputs/07_section_literature_analysis.md
03_outputs/08_paragraph_outline.md
03_outputs/09_paragraphs/P01.md
03_outputs/09_section_draft.md
03_outputs/09_section_completion_report.md
05_audit/evidence_gap_register.csv
05_audit/supplement_candidate_register.csv
05_audit/fulltext_request_register.csv
05_audit/online_todo_register.csv
05_audit/LOCAL_AI_TODO.md
06_zotero_writeback/zotero_stage4_writeback_plan.jsonl
ONLINE_AI_OUTPUT_MANIFEST.json
```

## A 文献分析要求

保存到 `03_outputs/07_section_literature_analysis.md`。必须包含：

| ref_id | ZoteroKey | relation_type | evidence_for_section | usable_claim_or_data | evidence_type | sufficiency | action_needed | notes |
|---|---|---|---|---|---|---|---|---|

`sufficiency` 只能用：`摘要足够`, `需PDF片段`, `需全文`, `不适合本节`, `需补文献验证`。

## B 段落大纲要求

保存到 `03_outputs/08_paragraph_outline.md`。每段必须包含：

```markdown
### Pxx: title
- core_claim:
- logic_relation_to_previous:
- supporting_refs: [RE001], [RE008], [ONLINE_SUPP:10.xxxx/yyyy]
- evidence_sufficiency: sufficient / needs_local_fulltext / needs_local_supplement / weak
- action_before_writing:
- local_ai_todo_id:
```

## C 写作边界

线上 AI 默认只产出 C0，即：段落核心论点、证据编织方案、需要下载哪些 PDF/全文、需要本地同步哪些补文献。若要写正文段落，必须满足：该段所有具体事实均来自上传包已有摘要/notes/全文片段；否则 `decision=pause_for_local_evidence`。 C0 不是 Step 9 正式 C；正式 C 默认由本地 AI 在 Step 8 证据闭环后完成。

## Audit status conventions

`supplement_candidate_register.csv` 中线上补文献使用：

```text
decision=online_suggested
status=needs_local_mcp_sync
used_in_current_draft=no
evidence_access=online_abstract_or_model_knowledge
human_review=local_ai_required
```

`fulltext_request_register.csv` 中线上全文需求使用：

```text
status=online_todo_need_local_fulltext
used_in_current_draft=no
requested_tool=online_ai_todo
sync_policy=local_ai_or_library_ops_required
failure_reason=
manual_supply_instruction=若 MCP/API 和 watcher 均失败，请用户把 PDF 人工加入当前项目 Zotero 条目或当前 MCP/本地目录可读附件位置，然后让本地 AI 重新 zotero_fetch/include_pdf_text 并 stage4_mark_fulltext_used。
```

`online_todo_register.csv` 建议列：

```text
todo_id,paragraph_id,todo_type,target_ref_or_doi,title,reason,required_local_tool,blocking_level,status
```

## Begin

请优先完成 A 和 B。若继续 C，请按“本地证据不足则暂停”的原则输出 C0 或段落草稿。最终不要只给聊天文字；请生成可下载、可合并的输出包。
"""



def _stage8_task_type_playbook(ctx: dict[str, Any]) -> str:
    return f"""## Evidence-closure TODO execution playbook

`05_audit/evidence_closure_todo_register.csv` 是 Step 8 的**总待办视图**。它由 evidence_gap / supplement / fulltext / online_todo / Zotero writeback 等源表在刷新进度时自动合成。**不要直接编辑这张表**来“改状态”；必须更新对应 source register，或调用专用 MCP 工具，然后刷新进度。MCP 路线调用 `stage4_refresh_progress(section="{ctx['section']}")`，local_directory 路线运行 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`。

	### 0. Driver loop — 本地 AI 必须按这个循环执行

	0. **选择执行路线**：先明确本轮是 `remote_mcp`、`local_mcp` 还是 `local_directory`。MCP 路线用 `stage4_*` 白名单工具写回；local_directory 路线只允许直接编辑真实 workspace 的白名单文件。
	1. **确认工作区**：MCP 路线调用 `stage4_get_workspace(section="{ctx['section']}")` 和 `stage4_read_context(section="{ctx['section']}")`，确认返回的 `stage4_root` 与 `workspace` 和预期路径匹配。local_directory 路线读取 `{ctx['section_workspace']}/stage4_manifest.json`，确认 `section="{ctx['section']}"`，并确认当前目录是真实项目目录。
	2. **读取总待办**：MCP 路线调用 `stage4_read_file(section="{ctx['section']}", file_key="evidence_closure_todo_register")` 或 `stage4_get_queue_summary(section="{ctx['section']}")`；local_directory 路线读取 `05_audit/evidence_closure_todo_register.csv` 和 `stage4_progress.json`。把这张表当作执行清单，不要直接改它。
3. **只处理未闭环状态**：`open`、`pending`、`queued`、`queued_for_watcher`、`waiting_for_watcher`、`manual_pdf_attached_needs_ai_read`、`local_ai_read_required`、`browser_login_needed`、`waiting_for_human_browser_login`、`failed_needs_manual_supply`、`manual_zotero_sync_needed`、`manual_zotero_synced_needs_verification`。`resolved`、`closed_rejected_or_deferred`、`duplicate`、`rejected`、`deferred` 只在报告中记录，不要重复处理。
4. **排序处理**：先 `blocking_level=blocks_step9`，再 `required_before_step9`，最后 recommended/context。若同一对象同时有 supplement 与 fulltext 任务，先完成 Zotero 去重/同步/标签/`AI章节分类记录`，再处理全文读取。
5. **失败项处理规则**：对 `failed_needs_manual_supply`，只有用户已人工补 PDF、人工登记 Zotero 同步，或 todo 中出现新的 MCP-readable path / Zotero key / manual supply evidence 时，才继续读取和核销；否则保留为人工待办，不要无意义地从头重试。
6. **按 task_type 执行**：使用下面的 task_type 手册。能通过 MCP 完成的要主动完成；不能完成的转为 watcher/manual pending，写清下一步，不能假装 resolved。
	7. **工具可用性规则**：下表工具名是推荐 MCP 工具。执行前以当前 MCP 实际暴露的工具为准；若某工具不存在，不要编造调用结果，改用等价 MCP 工具。local_directory 路线没有 MCP 工具时，改为更新对应 source register / 输出文件并刷新进度；不能本地验证的 Zotero/PDF 操作标为 `needs_manual_or_watcher`。
8. **plan 状态规则**：如果有 `related_plan_id`，先查 library-ops plan 状态（如 `get_library_ops_plan` / `library_ops_plan_status` / `fetch_library_ops_plan` / `list_library_ops_queue` 等等价工具）。已 applied/synced 则刷新核销；pending 且 MCP 支持时再执行 `execute_library_ops_plan(plan_id, auto_apply_zotero=true)`；failed 则写 failure_reason 与人工同步/补全文说明。不要重复执行已完成 plan，也不要直接改 JSONL 冒充 watcher 完成。
	9. **刷新—报告—再刷新**：完成一轮处理后，MCP 路线先调用 `stage4_refresh_progress(section="{ctx['section']}")`；local_directory 路线运行 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`。读取刷新后的 `evidence_closure_todo_register.csv` / `evidence_closure`，基于刷新后的状态写 `STEP8_EVIDENCE_RESOLUTION_REPORT.md`，然后再次刷新，最终按最后一次 refresh 返回的 `evidence_closure` 汇报。

	### 0.1 local_directory write mapping

	若本轮明确选择 `local_directory`，把常见 MCP 文件写操作映射为本地目录操作：

	```text
	stage4_read_file              -> 读取 <workspace>/<relative_file>
	stage4_write_output           -> 写 03_outputs/07/08/09 对应 Markdown
	stage4_write_paragraph        -> 写 03_outputs/09_paragraphs/Pxx.md
	stage4_append/upsert_audit_row -> 追加或按 key 更新 05_audit 的 source CSV
	stage4_write_audit_markdown   -> 写 05_audit/LOCAL_AI_TODO.md 或 STEP8_EVIDENCE_RESOLUTION_REPORT.md
	stage4_refresh_progress       -> reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"
	```

	local_directory 路线也必须保留同样的完成标准：不要直接编辑 `evidence_closure_todo_register.csv`，不要伪造 watcher / Zotero / PDF 已完成状态，不要写 C 段落来代替 Step 8。

### 1. task_type → actions / tools / completion criteria

| task_type | 执行要点 | 推荐 MCP 工具 | 完成标准 |
|---|---|---|---|
| `supplement_zotero_sync_or_decision` | 用 DOI/title/ONLINE_SUPP 查重；先查 `GLOBAL_RE_REGISTRY.csv`、existing DOI 与 Zotero，再查 Scopus/ScienceDirect；核实是否研究型论文；决定 duplicate / reject / defer / adopt。若用户已登记 Zotero 同步，先验证 Zotero key、DOI、章节标签、`AI章节分类记录` 和裸 `REXXX` Zotero tag。 | `zotero_search`, `zotero_fetch`, `scopus_search`, `sciencedirect_search`, `find_supplemental_papers`, `stage4_accept_supplement_for_draft`, `stage4_mark_supplement_manually_synced`, `stage4_upsert_audit_row` | duplicate/reject/defer：upsert `supplement_candidate_register` 写状态和理由。adopt：调用 `stage4_accept_supplement_for_draft`，由工具完成全局查重/分配，带 publication type、study type、research priority、core/direct、fulltext requirement、章节标签、AI章节分类记录和裸 `REXXX` reference tag。人工/watcher 已同步后必须重新 fetch Zotero item，确认 `tags` 含裸 `REXXX`，才能调用 `stage4_mark_supplement_manually_synced`；缺 tag 则标 `zotero_reference_tag_pending` 并保留 open。 |
| `research_article_type_validation` | 核实 publication_type / item type / study type，不要只凭标题猜。优先 original research、methods、benchmark、dataset/resource、data descriptor、research preprint。 | `zotero_search`, `zotero_fetch`, `scopus_search`, `sciencedirect_search`, `stage4_upsert_audit_row` | 研究型：补 `publication_type`, `study_type`, `research_article_priority=yes`。非研究型且被标为 core/direct：降级为 context、defer/reject，或新增替代研究型候选；不确定则保持 open 并写人工核验说明。 |
| `fulltext_fetch_or_read` | 先定位 Zotero item/DOI/request_id；按下面“全文获取子流程”执行。人工补 PDF 后也只是 `manual_pdf_attached_needs_ai_read`，仍需读取正文并 mark used。 | `zotero_search`, `zotero_fetch(include_pdf_text=true)`, `resolve_fulltext_path(create_fetch_plan=true)`, `sciencedirect_fulltext_by_doi`, `stage4_request_fulltext_for_draft`, `execute_library_ops_plan(auto_apply_zotero=true)`, `browser_session_*`, `browser_download_fulltext_for_plan`, `stage4_mark_fulltext_used`, `stage4_upsert_audit_row` | 只有实际读取正文 PDF/fulltext，并确认不是 SI/ESI/MMC 后，才能调用 `stage4_mark_fulltext_used`。只下载、只挂 Zotero、只得到 Crossref link、只看到摘要都不算完成。失败则 upsert `fulltext_request_register` 为 `failed_needs_manual_supply` / `browser_login_needed` / `waiting_for_watcher`，写清人工补 PDF 或登录说明。 |
| `evidence_gap_resolution` | 回看 A/B，判断缺的是 ref 数量、core/direct 证据、全文、引用归一化，还是段落本身应降级。段落证据数量以 workspace 配置的 `min_refs_per_paragraph`、B 大纲 supporting_refs 和人工标准为准；若无配置，可参考默认值，但不得为了凑数引入边界外文献。 | `stage4_read_file`, `zotero_search`, `zotero_fetch`, `stage4_accept_supplement_for_draft`, `stage4_request_fulltext_for_draft`, `stage4_upsert_audit_row` | 证据足够：upsert `evidence_gap_register` 为 `resolved`，写 confirmed refs/fulltexts。仍缺：创建 supplement/fulltext 任务并保持 open/waiting。无法解决：defer/reject 或 `write_with_caveat`，写理由。Step 8 不写 C 正文。 |
| `online_todo_need_local_fulltext` 或含 fulltext 的 online todo | 当作全文任务处理，并把 online_todo 与 fulltext_request 关联。 | `stage4_request_fulltext_for_draft`, `stage4_mark_fulltext_used`, `stage4_upsert_audit_row`, `stage4_refresh_progress` | 全文已读并 mark used 后，才能把 `online_todo_register` 置为 resolved。只创建下载 plan 时只能标 `waiting_for_watcher` 或保持 open。 |
| `online_todo_need_local_zotero_sync` 或含 supp/zotero 的 online todo | 当作补文献同步任务处理。若用户已手动同步 Zotero，先验证 Zotero key/DOI/标签/note 和裸 `REXXX` tag。 | `zotero_search`, `zotero_fetch`, `stage4_accept_supplement_for_draft`, `stage4_mark_supplement_manually_synced`, `stage4_upsert_audit_row` | Zotero 已入库/去重，并完成章节标签、`AI章节分类记录`、段落用途和裸 `REXXX` tag 后，才能核销 online todo。若只能创建 ingest/tag plan，则标 `waiting_for_watcher`。core/direct 文献同步后仍要检查是否另有全文任务。 |
| `zotero_writeback_plan` | 先查 `related_plan_id` 的 library-ops 状态；已完成则只刷新核销，pending 才执行，failed 写人工说明。 | `get_library_ops_plan`, `library_ops_plan_status`, `fetch_library_ops_plan`, `list_library_ops_queue`, `execute_library_ops_plan`, `apply_library_ops_execution`, `stage4_mark_supplement_manually_synced`, `stage4_refresh_progress` | plan 已 applied/synced，或人工确认当前项目 Zotero 已完成并登记后，刷新进度核销。不要直接改 JSONL 冒充 watcher 完成，不要重复执行已完成 plan。 |
| 其他 `online_local_todo` | 根据 `next_action` / `required_path` 映射到 supplement、fulltext、evidence_gap 或人工审查。 | `stage4_upsert_audit_row` 与上述对应工具 | 处理真实源问题后，再把 `online_todo_register` upsert 为 `resolved` / `deferred` / `waiting_for_watcher` / `failed_needs_manual_supply`。不确定时保持 open，并写清用户、watcher 或本地 AI 下一步。 |

### 2. Fulltext subroutine — required/core/direct 全文必须走完

对每个 required/core/direct 全文任务，按顺序尝试；不要直接跳到浏览器。

1. **Zotero first**：`zotero_search` / `zotero_fetch(include_pdf_text=true)`。若当前项目 Zotero 已有或用户已人工补充正文 PDF，读取正文，确认不是 SI/ESI/MMC，再 `stage4_mark_fulltext_used` 或写入 local_directory 等价已读状态。
2. **DOI resolver second**：无可读正文时调用 `resolve_fulltext_path(doi, title=..., publisher_hint=..., create_fetch_plan=true)`，检查 `recommended_route`、`plan_id`、`candidates`、`unpaywall`、`crossref.links`、`browser_landing_url`。Crossref 只是 metadata/link/candidate，不是全文已读证明。
3. **Elsevier / ScienceDirect / `10.1016/*`**：必须优先 `sciencedirect_fulltext_by_doi`、Elsevier direct/API candidate 或 `stage4_request_fulltext_for_draft` / library-ops queue；不要先 browser，即使某处有 `prefer_browser=true`。
4. **非 Elsevier**：按 resolver 返回顺序尝试 publisher/API/direct、Unpaywall/OA、Crossref fulltext/link candidates，再创建/执行 `fulltext_fetch` plan。
5. **执行 plan**：若有 `related_plan_id` 或 resolver 新建 `plan_id`，先查 plan 状态；pending 且 MCP 暴露 `execute_library_ops_plan(plan_id, auto_apply_zotero=true)` 时执行一次；之后重新 `zotero_fetch(include_pdf_text=true)` 读取正文，再 mark used。
6. **Browser fallback**：只有 Zotero、direct/API、OA/Crossref、queue 均失败后，才用 `browser_session_start` / `browser_session_open_logins` / `browser_session_open_doi` / `browser_download_fulltext_for_plan`。需要人工机构登录、验证码或付费权限时，标 `browser_login_needed`、`waiting_for_human_browser_login` 或 `failed_needs_manual_supply`。
7. **Manual supply**：仍失败时，upsert `fulltext_request_register`：`status=failed_needs_manual_supply`，写 `failure_reason` 和 `manual_supply_instruction`：用户应在当前项目 Zotero 条目附加正文 PDF，或放到当前 MCP/本地目录可读位置；之后重跑 Step 8 读取并 mark used。没有新的人工补充线索时，保持人工待办，不要反复自动重试。

### 3. Completion definitions — 不能提前核销

- `supplement`：已 duplicate/rejected/deferred，或已 synced/manual_zotero_synced，且章节标签、`AI章节分类记录`、段落用途和裸 `REXXX` Zotero tag 已写入并经重新 fetch 验证；人工登记后还要能通过 Zotero metadata/tag/note 验证，否则保留 `manual_zotero_synced_needs_verification` 或 `zotero_reference_tag_pending`。
- `fulltext`：本地 AI 已实际读取正文 PDF/fulltext，并调用 `stage4_mark_fulltext_used`。只下载、只挂附件、只看到摘要/Crossref link 都不算完成。
- `evidence_gap`：该段有足够 verified refs/fulltext support，或已明确 `write_with_caveat` / `defer` / `reject`，并写回源表。
- `online_todo`：它指向的真实 supplement/fulltext/evidence action 已完成或合理 defer/reject，才可 resolved。
- `watcher/manual`：watcher applied/synced，或人工补 PDF/同步文献已登记并被验证；全文 PDF 仍必须由本地 AI 读取并 mark used 后才关闭全文任务。
"""
def build_local_evidence_resolver_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 Step 8 local evidence resolver — evidence-closure executor

目标 section：`{ctx['section']} {ctx['section_title']}`

	你的任务是执行 Step 8 证据闭环：把线上 A/B 输出中的 `[ONLINE_SUPP:*]`、全文请求、Zotero 同步、online todo 和段落证据缺口，转成当前 section workspace 中可追踪、可刷新、可核销的证据状态。App 主线默认使用 `local_mcp`；只有用户明确指定时才改用 `remote_mcp` 或 `local_directory`。**不要重写 A/B，不要写 C 正式初稿；Step 9 才写 `09_paragraphs/Pxx.md` 和 `09_section_draft.md`。**

{_app_mainline_local_mcp_policy(ctx, step="8 复制闭环提示")}

{_remote_mcp_write_policy(ctx)}

{_stage8_9_boundary_policy(ctx)}

{_citation_normalization_sync_policy(ctx)}

{_supporting_refs_readiness_policy(ctx)}

## What to read first

开始后按顺序读取：

	1. MCP 路线：`stage4_get_workspace(section="{ctx['section']}")` 与 `stage4_read_context(section="{ctx['section']}")`。local_directory 路线：读取 `{ctx['section_workspace']}/stage4_manifest.json` 与 `stage4_progress.json`。
	2. `05_audit/evidence_closure_todo_register.csv`。这是本次执行的主任务清单，local_directory 路线直接从真实 workspace 读取。
	3. 相关源表：`supplement_candidate_register.csv`、`fulltext_request_register.csv`、`online_todo_register.csv`、`evidence_gap_register.csv`、`LOCAL_AI_TODO.md`、`01_inputs/*_existing_dois.txt`、A 分析与 B 大纲。
	4. 所有引用 ID 相关位置：A/B 中的 supporting_refs、Online supplemental literature 表、各 register 中的 `normalized_ref_id` / `ref_or_doi` / `target_ref_or_doi` / `zotero_key` 字段，以及 Step 8 报告中的 Citation normalization map。

	如果 MCP 不可用且你没有真实 workspace 的本地目录写权限，停止写入，只在聊天中列出待执行计划。不要写影子目录。

{_stage8_task_type_playbook(ctx)}

## Step 8 allowed writes

	只允许通过所选路线写这些 Step 8 结果：MCP 路线用 `stage4_*` 工具；local_directory 路线直接更新真实 workspace 中对应文件并刷新进度。

- `supplement_candidate_register.csv`：补文献 duplicate/adopt/reject/defer/manual_zotero_synced 等状态，并记录 `normalized_ref_id`、`replaces_online_supp`、`zotero_key`、DOI、段落用途、`zotero_reference_tag`、`zotero_reference_tag_applied`、`zotero_reference_tag_verified_at`。
- `fulltext_request_register.csv`：全文 queued/used/failed/manual/browser pending 等状态；与采用补文献共享同一个 `normalized_ref_id` / DOI / Zotero key，并在引用归一化相关行保留 `zotero_reference_tag` / `citation_allowed_in_C`。
- `online_todo_register.csv`：只有真实源任务完成后才核销；核销时同步写入 `normalized_ref_id` 与 Zotero reference-tag verification 字段，避免 TODO 仍指向 `[ONLINE_SUPP:*]`。
- `evidence_gap_register.csv`：段落证据缺口 resolved/waiting/write_with_caveat/defer 等状态；resolved 时写 `confirmed_refs` / `normalized_ref_ids`，并确认这些 refs 已通过 Zotero 裸 `REXXX` tag gate。
- `03_outputs/07_section_literature_analysis.md`：只允许为引用归一化、补文献 adopted/rejected/deferred 状态和 Online supplemental literature 表同步而更新；不得重写 A 分析正文。
- `03_outputs/08_paragraph_outline.md`：只允许把 supporting_refs 中已采用的 `[ONLINE_SUPP:*]` / `[SUPP:DOI]` / raw DOI 替换为 `[REXXX]`，并同步 evidence_sufficiency/action_before_writing；不得重写 B 大纲论点。
- `LOCAL_AI_TODO.md`：保留仍需人工/watcher/本地 AI 继续处理的事项。
- `STEP8_EVIDENCE_RESOLUTION_REPORT.md`：Step 8 汇总报告，必须包含 Citation normalization map。

不要直接编辑 `evidence_closure_todo_register.csv`；它由 `stage4_refresh_progress` 自动重建。不要写 `03_outputs/09_paragraphs/*`、`09_section_draft.md` 或 `09_section_completion_report.md`。

## Supplemental-literature policy

线上 AI 补充文献应以研究型论文为主：original research、methods、benchmark、dataset/resource、data descriptor 或高质量研究型 preprint。Review/meta-analysis 只能作为背景或定位，默认不能作为 core/direct evidence。Perspective/editorial/comment/news/blog/company white paper/patent/book chapter/protocol-only/supplement-only 不应作为 core 直接证据。

采用补文献时：

- 先查 `GLOBAL_RE_REGISTRY.csv`、all Stage4 workspaces、existing DOI 与 Zotero，避免重复和跨 section RE 冲突。
- duplicate：映射到既有 `[REXXX]`，更新所有 source registers 和 A/B supporting_refs，不分配新 ID。
- adopt：调用 `stage4_accept_supplement_for_draft` 或等价 MCP 工具，分配/记录 `normalized_ref_id=[REXXX]`，创建 Zotero 同步计划，写章节标签、`AI章节分类记录` 和裸 `REXXX` Zotero tag。
- 硬门槛要求已采用/新归一化文献至少带正确 evidence-role 章节标签（core/direct 用 `#{ctx['section']}`，context/background 用 `##{ctx['section']}`）、`stage4:{ctx['section']}`、`AI章节分类记录`、裸 `REXXX`；补充文献还必须带 `AI补充`。
- 不要写占位标签 `#section` / `##section` / `stage4:section` 或裸章节号。
- `[ONLINE_SUPP:*]` 和 `[SUPP:DOI]` 不能直接当作 `[REXXX]`；必须经 Step 8 同步/去重/标签/全文状态处理后，Step 9 才能引用归一化后的证据。
- 采用后必须把同一个 `[REXXX]` 同步到 `supplement_candidate_register.csv`、相关 `fulltext_request_register.csv`、`online_todo_register.csv`、`evidence_gap_register.csv`、A 分析、B 大纲和 Step 8 报告；不要让同一补文献在不同文件中使用 `[ONLINE_SUPP:*]`、`[SUPP:DOI]`、raw DOI 和 `[REXXX]` 等不同 ID。

## Step 8 report format

用 `stage4_write_audit_markdown(section="{ctx['section']}", audit_key="step8_evidence_resolution_report", content=..., append=False)` 写入：

```markdown
# STEP8 Evidence resolution report — {ctx['section']} {ctx['section_title']}

## Summary
- evidence_closure_status:
- online_supp_adopted:
- online_supp_rejected_or_deferred:
- fulltext_used:
- fulltext_failed_needs_manual_supply:
- watcher_pending:
- manual_actions_needed:
- paragraphs_ready_for_step9:
- paragraphs_paused:

## Evidence closure TODO snapshot
| task_id | task_type | target | blocking_level | status_after_refresh | next_action |
|---|---|---|---|---|---|

## Paragraph readiness
| paragraph_id | confirmed_refs | citation_allowed_refs | unused_supporting_refs | adopted_supplements | fulltext_used | fulltext_required_unread | still_missing | step9_decision | notes |
|---|---|---|---|---|---|---|---|---|---|

## Citation normalization map
| original_token_or_doi | token_type | normalized_ref_id | zotero_key | doi | title | paragraph_id | decision | zotero_reference_tag | zotero_reference_tag_applied | zotero_reference_tag_verified_at | citation_allowed_in_C | updated_files | remaining_blockers |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Supporting refs citation-readiness map
| paragraph_id | ref_id | evidence_role | citation_intent | read_scope_required | read_status | claim_coverage | citation_allowed_in_C | blocker_if_no | notes |
|---|---|---|---|---|---|---|---|---|---|

## Manual fulltext supply needed
| ref_or_doi | title | paragraph_id | failure_reason | manual_supply_instruction |
|---|---|---|---|---|

## Step 9 instructions
- Pxx: evidence_closed / write_with_caveat / pause_for_local_evidence
```

## Completion rule

结束时必须按这个顺序收尾：

	1. MCP 路线先调用 `stage4_refresh_progress(section="{ctx['section']}")`；local_directory 路线先运行 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`，然后读取刷新后的 `evidence_closure_todo_register.csv` 和 `evidence_closure`。
2. 基于刷新后的状态写 `STEP8_EVIDENCE_RESOLUTION_REPORT.md`，不要把处理前的旧 open 任务写成最终状态。
	3. 再刷新一次，让 dashboard 记录 Step 8 报告已写入。
4. 最终聊天回复不要输出 C 正文，只根据最后一次 refresh 返回的 `evidence_closure` 汇报：

- `status`
- `evidence_pending_total`
- `remaining_actions`
- `manual_fulltext_supply_needed`
- 哪些任务应由本地 AI 继续、哪些等 watcher、哪些需要人工补 PDF/同步 Zotero

	只有当 `status=evidence_closed`，才说明可以进入 Step 9；否则先继续处理剩余证据闭环任务。
	"""


def build_local_mcp_execution_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 local MCP collaboration prompt

目标 section：`{ctx['section']} {ctx['section_title']}`

本提示词用于 **local_mcp 路线**：AI、ReviewFlow MCP、项目 root、Zotero、PDF/全文队列在同一台 Mac 或同一可信本地环境。你仍然通过 `stage4_*` 白名单工具写回，不直接改 Zotero 数据库，也不绕过 source register 规则。

{_remote_mcp_write_policy(ctx)}

{_stage8_9_boundary_policy(ctx)}

{_citation_normalization_sync_policy(ctx)}

{_fulltext_route_policy(ctx)}

## Local MCP mainline

```text
1. 确认 MCP：调用 status，确认 profile、Zotero、Elsevier/ScienceDirect、library-ops queue 可用。
2. 确认工作区：stage4_get_workspace(section="{ctx['section']}")，核对 stage4_root 和 workspace。
3. 读取上下文：stage4_read_context(section="{ctx['section']}")，优先读 seed context、A/B、progress、evidence_closure_todo_register。
4. A/B：若 A 或 B 未完成，可按 07/08 prompt 完成，并用 stage4_write_output 写回。
5. Step 8：用 LOCAL_EVIDENCE_RESOLVER_PROMPT 执行证据闭环，只更新 source registers / LOCAL_AI_TODO / STEP8_EVIDENCE_RESOLUTION_REPORT，不写 C。
6. Step 9：只有 Step 8 报告显示段落 evidence_closed 或 write_with_caveat，才用 09 prompt 写 Pxx、section draft 和 completion report。
7. 每个阶段结束调用 stage4_refresh_progress(section="{ctx['section']}")；必要时刷新整篇 index。
```

## Local MCP Step 8 focus

- `evidence_closure_todo_register.csv` 是执行清单，不是手工改状态的源表。
- supplement 任务必须经历去重、研究型论文判断、Zotero 同步/人工同步验证、章节标签和 `AI章节分类记录`。
- fulltext 任务必须实际读到正文 PDF/fulltext，并确认不是 SI/ESI/MMC，才能 `stage4_mark_fulltext_used`。
- ScienceDirect / Elsevier / `10.1016/*` 必须 Zotero → API/direct/queue → browser/manual fallback。
- 一轮处理后按“刷新 → 写 Step 8 报告 → 再刷新”收尾。

## Local MCP Step 9 focus

- 写作前读取 `08_paragraph_outline.md`、`STEP8_EVIDENCE_RESOLUTION_REPORT.md` 和最新 `stage4_progress.json`。
- C 正文中不得遗留 `[ONLINE_SUPP:*]`、`queued_for_watcher`、`failed_needs_manual_supply` 当作证据。
- 每段先写 Evidence check；若仍缺证据，写 `decision=pause_for_local_evidence` 并回到 Step 8，不要硬写。
- 完成后用 `stage4_write_paragraph`、`stage4_write_output(..., C_section_draft)`、`stage4_write_output(..., C_completion_report)` 写回并刷新。
"""


def build_local_directory_execution_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 local directory execution prompt

目标 section：`{ctx['section']} {ctx['section_title']}`

本提示词用于 **local_directory 路线**：你可以直接读写真实 section workspace 目录，而不是通过 MCP 文件工具写回。这个模式适合 Codex/本地 agent 与项目目录在同一台机器上协作。所有写入必须限制在当前 section workspace 白名单内。

{_remote_mcp_write_policy(ctx)}

{_stage8_9_boundary_policy(ctx)}

{_citation_normalization_sync_policy(ctx)}

{_fulltext_route_policy(ctx)}

## Workspace contract

- workspace: `{ctx['section_workspace']}`
- Stage4 root: `{ctx['stage4_root']}`
- section: `{ctx['section']} {ctx['section_title']}`

开始前读取并核对：

```text
stage4_manifest.json
stage4_progress.json
01_inputs/*_mcp_seed_context.md
01_inputs/*_outline_context.md
03_outputs/07_section_literature_analysis.md
03_outputs/08_paragraph_outline.md
05_audit/evidence_closure_todo_register.csv
```

允许写入：

```text
03_outputs/07_section_literature_analysis.md
03_outputs/08_paragraph_outline.md
03_outputs/09_paragraphs/Pxx.md
03_outputs/09_section_draft.md
03_outputs/09_section_completion_report.md
05_audit/evidence_gap_register.csv
05_audit/supplement_candidate_register.csv
05_audit/fulltext_request_register.csv
05_audit/online_todo_register.csv
05_audit/LOCAL_AI_TODO.md
05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md
06_zotero_writeback/zotero_stage4_writeback_plan.jsonl
```

禁止写入：

```text
zotero.sqlite
.env.local / API keys / cookies / tokens
下载的商业全文 PDF
任意 workspace 外路径
05_audit/evidence_closure_todo_register.csv 的状态伪改
```

## Local directory Step 8

1. 读取 `evidence_closure_todo_register.csv` 作为总待办视图，但不要直接改它。
2. 对每个 open 待办，更新对应 source register：`supplement_candidate_register.csv`、`fulltext_request_register.csv`、`online_todo_register.csv` 或 `evidence_gap_register.csv`。
3. Zotero 同步、PDF 下载、Elsevier API、browser login 等不能靠本地文件伪造完成；只能记录 watcher/manual/local_ai_read_required 等真实状态。
4. 已人工补 PDF 或 watcher 已获取 PDF 时，仍需实际读取正文后才能把 fulltext 标为 used。
5. 写 `STEP8_EVIDENCE_RESOLUTION_REPORT.md` 前后都运行：

```bash
reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"
```

6. Step 8 不写 `03_outputs/09_paragraphs/*`、`09_section_draft.md` 或 `09_section_completion_report.md`。

{_stage8_task_type_playbook(ctx)}

## Local directory Step 9

1. 读取最新 `05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md`、`stage4_progress.json`、`03_outputs/08_paragraph_outline.md`。
2. 对每个 Pxx 判断：`evidence_closed` / `write_with_caveat` 才能写；`pause_for_local_evidence` 回 Step 8。
3. 写 `03_outputs/09_paragraphs/Pxx.md`，每段必须包含 Evidence check、Draft paragraph、Audit notes。
4. 合并 `03_outputs/09_section_draft.md`，再写 `03_outputs/09_section_completion_report.md`。
5. 写完运行 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`。

最终回复只汇报文件路径、刷新状态、剩余证据待办和需要人工审查的点；不要把长篇 C 正文粘回聊天。
"""


def build_stage4_collaboration_skill_prompt(ctx: dict[str, Any]) -> str:
    return f"""# ReviewFlow Stage4 section collaboration skill

适用范围：不同章节的 Stage4 A/B → Step 8 证据闭环 → Step 9 C 初稿协作。

当前 section：`{ctx['section']} {ctx['section_title']}`
workspace：`{ctx['section_workspace']}`

## Skill intent

把线上/本地 AI、MCP、Zotero、PDF/全文、watcher 和人工补充动作收敛到同一个 section workspace。AI 负责判断、检索、证据闭环和写作；本地代码负责文件同步、校验、进度刷新和 Zotero 写回计划；人工负责最终学术判断和授权。

## Execution routes

1. `remote_mcp`：远端 MCP 是主执行面。AI 只能通过 `stage4_*` 写远端 workspace。
2. `local_mcp`：本地 MCP 是主执行面。AI 仍通过 `stage4_*` 写 workspace。
3. `local_directory`：本地真实目录是主执行面。AI 只改当前 section 白名单文件，并用 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"` 刷新。
4. `online_roundtrip`：没有 MCP/目录写权限时，只产出 output package，合并后交给 Step 8。

## Always use this order

```text
1. 选择执行路线并核对 workspace
2. 读取 A/B、seed context、progress、evidence_closure_todo_register
3. 若 A/B 缺失，先补 A/B
4. Step 8 只做证据闭环
5. 刷新 → 写 STEP8_EVIDENCE_RESOLUTION_REPORT.md → 再刷新
6. Step 9 只写已闭环或明确 write_with_caveat 的段落
7. 写 Pxx → section draft → completion report → 刷新
```

## Step 8 hard boundary

Step 8 不写 C 正文。它只处理：

- `[ONLINE_SUPP:*]` 去重、采用/拒绝/延期、Zotero 同步或人工同步验证。
- required/core/direct 全文下载、读取、`stage4_mark_fulltext_used` 或本地目录等价 source register 状态。
- evidence gap 关闭、延期、替换文献或写作 caveat。
- `LOCAL_AI_TODO.md`、source registers、`STEP8_EVIDENCE_RESOLUTION_REPORT.md`。

## Step 9 hard boundary

Step 9 写 C，但不得把未闭环待办当作证据：

- 不引用未归一化的 `[ONLINE_SUPP:*]`。
- 不引用只 queued / pending / failed / browser_login_needed 的全文。
- 不写摘要或全文中没有的信息。
- 每段先做 Evidence check；不满足则 `pause_for_local_evidence`。

## Reusable prompts in this workspace

- Master: `02_ai_prompts/*_AI_MASTER_PROMPT.md`
- Step 8: `02_ai_prompts/*_LOCAL_EVIDENCE_RESOLVER_PROMPT.md`
- Step 9: `02_ai_prompts/*_09_PARAGRAPH_WRITING_PROMPT_TEMPLATE.md`
- Local MCP route: `02_ai_prompts/*_LOCAL_MCP_EXECUTION_PROMPT.md`
- Local directory route: `02_ai_prompts/*_LOCAL_DIRECTORY_EXECUTION_PROMPT.md`

## Never do

- 不直接写 `zotero.sqlite`。
- 不提交 `.env.local`、API key、cookie、token、商业全文 PDF。
- 不把 `evidence_closure_todo_register.csv` 当 source of truth 直接改状态。
- 不伪造 MCP、watcher、Zotero、PDF 已完成结果。
- 不让 local_directory 路线写 workspace 外路径。
"""

def build_protocol_prompt(ctx: dict[str, Any]) -> str:
    return f"""# MCP + Zotero protocol for Stage 4 section drafting

目标 section：`{ctx['section']} {ctx['section_title']}`

{_remote_mcp_write_policy(ctx)}

{_fulltext_route_policy(ctx)}

{_stage8_9_boundary_policy(ctx)}

## Recommended MCP tools

根据当前项目已有 Research MCP / Zotero MCP 能力，优先使用以下工具或同等功能：

- `status`：确认 MCP 连接、profile、Zotero/Elsevier 可用性。
- `zotero_fetch`：按 ZoteroKey/DOI/标题读取 metadata、notes、摘要、附件片段。
- `zotero_search`：查找 Zotero 库中可能已存在的相关文献。
- `scopus_search`：围绕段落证据缺口检索 Scopus。
- `find_supplemental_papers`：结合 existing DOI 排除重复，生成候选。
- `resolve_fulltext_path`：按 DOI/标题解析 publisher/API/direct、Unpaywall、Crossref links、browser landing URL，并可创建 fulltext_fetch plan。Crossref links 只是候选，不等于已读全文。
- `sciencedirect_fulltext_by_doi`：在权限允许时获取 ScienceDirect 全文；Elsevier / ScienceDirect / `10.1016/*` 必须 API/direct/queue 优先，不先浏览器。
- `browser_session_start`, `browser_session_open_logins`, `browser_session_open_doi`, `browser_download_fulltext_for_plan`：仅在 Zotero、direct/API、OA/Crossref 和 queue 均失败后作为机构登录/browser fallback。
- `propose_fulltext_fetch`：生成本地全文获取 queue plan。
- `propose_ingest_candidate`：为补充文献生成入库 queue plan。
- `propose_tag_update`：为已有或新入库文献生成标签/笔记写回 plan。
- `list_library_ops_queue`, `fetch_library_ops_plan`, `get_library_ops_plan`, `library_ops_plan_status`, `execute_library_ops_plan`：查看/执行本地 queue 或确认 plan 状态；执行前先判断 plan 是否已 applied/synced/failed。
- `stage4_get_workspace`, `stage4_get_queue_summary`, `stage4_read_context`, `stage4_read_file`, `stage4_read_paragraph`：读取当前 section 工作区的 manifest、queue 状态、`evidence_closure_todo_register.csv`、seed context、已完成输出和单段落草稿。
- `stage4_write_output`：写回 A 文献分析、B 段落大纲、C section 初稿、C 完成报告。
- `stage4_write_paragraph`：写回 `P01/P02/...` 单段落草稿。
- `stage4_append_audit_row`：向证据缺口、补文献、全文请求、线上待办、MCP 调用日志 CSV 追加记录。
- `stage4_upsert_audit_row`：按 key 更新/核销 audit CSV，避免同一个 TODO 同时显示 open 和 resolved。
- `stage4_write_audit_markdown`：写回白名单审计 Markdown，例如 `LOCAL_AI_TODO.md` 或 `STEP8_EVIDENCE_RESOLUTION_REPORT.md`。
- `stage4_append_action_log`：追加 `AI_ACTION_LOG.md`。
- `stage4_accept_supplement_for_draft`：AI 采用补充文献时调用，自动创建 library-ops Zotero 同步 plan。
- `stage4_request_fulltext_for_draft`：AI 判断需要全文时调用，自动创建 fulltext_fetch plan。
- `stage4_mark_fulltext_used`：AI 实际读取并使用全文/PDF片段后调用。
- `stage4_mark_supplement_manually_synced`：人工已在远端 Zotero 同步/打标签/写 AI章节分类记录后，登记并核销补文献同步待办。
- `stage4_append_zotero_writeback_plan`：追加 Zotero 写回 JSONL 计划，通常由采用工具自动处理。
- `stage4_refresh_progress`：刷新本节进度。

## Writeback policy

所有补充文献都必须进入 Zotero 闭环：

1. 入库或确认已存在。
2. 打标签：直接相关 / core 文献用 `#{ctx['section']}`；间接相关 / context 文献用 `##{ctx['section']}`；可额外打 `stage4:{ctx['section']}`, `AI补充`, `AI章节分类记录`。不要写入裸 `{ctx['section']}`、`#section`、`##section` 或 `stage4:section`。
3. 写 note，标题建议：`AI章节分类记录`。
4. note 内容必须包括：
   - 归属 section：`{ctx['section']} {ctx['section_title']}`
   - 支撑段落：Pxx
   - 支撑论点
   - 证据类型：机制/方法/性能/局限/争议/背景
   - 置信度与是否需要人工核查
5. 同步计划写入：优先由 `stage4_accept_supplement_for_draft` 创建本地 `runs/library_ops_queue/plans/*.json`；如果 watcher 已启动，会自动同步到 Zotero。`06_zotero_writeback/zotero_stage4_writeback_plan.jsonl` 用作本 section 的同步账本，模板文件仅供参考。

## Stage4 file writeback policy

	remote_mcp / local_mcp 路线优先用 Stage4 MCP 文件工具完成写回；local_directory 路线只在真实 workspace 中直接写白名单文件：

```text
stage4_write_output(section="{ctx['section']}", output_key="A_literature_analysis", content=...)
stage4_write_output(section="{ctx['section']}", output_key="B_paragraph_outline", content=...)
stage4_write_paragraph(section="{ctx['section']}", paragraph_id="P01", content=...)
stage4_write_output(section="{ctx['section']}", output_key="C_section_draft", content=...)
stage4_write_output(section="{ctx['section']}", output_key="C_completion_report", content=...)
stage4_refresh_progress(section="{ctx['section']}")
```

	这些工具只允许读写当前 Stage4 section workspace 中的白名单文件；如果环境设置了 `REVIEWFLOW_STAGE4_WRITE_TOKEN`，写工具需要传入 `auth_token`。禁止绕过所选路线在任意路径写项目文件；local_directory 路线写完必须运行 `reviewflow-step07 stage4-progress --workspace "{ctx['section_workspace']}"`。

## Audit file mapping

- MCP 调用：`05_audit/mcp_call_log.csv`
- 证据缺口：`05_audit/evidence_gap_register.csv`
- 补文献候选：`05_audit/supplement_candidate_register.csv`
- 全文请求：`05_audit/fulltext_request_register.csv`
- 线上待本地处理：`05_audit/online_todo_register.csv`
- Step 8 证据闭环报告：`05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md`
- 本地 AI 待办：`05_audit/LOCAL_AI_TODO.md`
- 人工复核：`05_audit/human_review_checklist.md`

## Evidence-use status policy

- `proposed` / `pending` / `plan_created`：只是待办，不能作为本轮正文证据。
- `fetched` / `available`：资料已拿到，但需要明确是否用于本轮。
- `accepted_for_draft` / `used_in_current_draft`：可以作为本轮 A/B/C 的证据；若是补充文献，必须通过 `stage4_accept_supplement_for_draft` 自动进入 Zotero 同步队列。
- `synced` / `applied`：已完成 Zotero 入库、标签或 AI章节分类记录写回。


## Existing DOI list

AI 在补文献前应读取 `01_inputs/SECTION_x.x_existing_dois.txt` 或 seed list 中 DOI，避免重复。
"""


def _write_dashboard(sec_dir: Path, section: str, title: str, topic: str, selected: list[dict[str, Any]], candidates: list[dict[str, Any]], omitted: list[dict[str, Any]]) -> None:
    prefix = section_prefix(section)
    lines = [
        f"# Section drafting dashboard — {section} {title}",
        "",
        f"Topic: {topic}",
        "",
        "## Current section workflow",
        "",
        "```text",
        "choose section → generate workspace → remote MCP OR local MCP OR local directory OR online package round-trip → A/B → Step 8 evidence resolver → Step 9 C final draft → refresh article index",
        "```",
        "",
        "## Counts",
        "",
        f"- Candidate papers: {len(candidates)}",
        f"- Selected seed papers: {len(selected)}",
        f"- Omitted by max_papers: {len(omitted)}",
        "",
        "## Recommended next action",
        "",
        f"1. MCP route: copy `02_ai_prompts/{prefix}_AI_MASTER_PROMPT.md`; if remote_mcp or local_mcp works, let AI call `stage4_read_context` and write only through `stage4_*` MCP tools.",
        f"2. Local directory route: use `02_ai_prompts/{prefix}_LOCAL_DIRECTORY_EXECUTION_PROMPT.md`; edit only this workspace whitelist and refresh with `reviewflow-step07 stage4-progress --workspace <this-dir>`.",
        f"3. Online AI route: create an online input pack and use `02_ai_prompts/{prefix}_ONLINE_ROUNDTRIP_PROMPT.md`; merge the returned output package into this workspace.",
        "4. Recommended hybrid: online AI completes A/B and C0 writing brief; local AI/MCP or local_directory completes Step 8 evidence closure before Step 9 C final paragraph drafting.",
        "5. Watch `05_audit/LOCAL_AI_TODO.md`, `online_todo_register.csv`, `STEP8_EVIDENCE_RESOLUTION_REPORT.md`, supplement/fulltext registers after every merge.",
        "6. Run `reviewflow-step07 stage4-progress --workspace <this-dir>` or `stage4_refresh_progress` to refresh status.",
        "",
        "## Files to watch",
        "",
        "- `03_outputs/07_section_literature_analysis.md`",
        "- `03_outputs/08_paragraph_outline.md`",
        "- `03_outputs/09_section_draft.md`",
        "- `05_audit/evidence_gap_register.csv`",
        "- `05_audit/supplement_candidate_register.csv`",
        "- `05_audit/fulltext_request_register.csv`",
        "- `05_audit/online_todo_register.csv`",
        "- `05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md`",
        "- `05_audit/LOCAL_AI_TODO.md`",
        "- `06_zotero_writeback/zotero_stage4_writeback_plan.jsonl`",
    ]
    (sec_dir / "00_overview" / "STAGE4_DASHBOARD.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_progress_markdown(sec_dir: Path, progress: dict[str, Any]) -> None:
    lines = [
        f"# Stage4 progress — {progress.get('section', '')} {progress.get('section_title', '')}",
        "",
        f"Overall: **{progress.get('overall_status')}**",
        f"Updated: {progress.get('updated_at')}",
        "",
        "## Parsed dashboard",
        "",
    ]
    dashboard = progress.get("dashboard") or {}
    if dashboard:
        lines.extend([
            f"- Output completion: `{dashboard.get('output_completion_bar', '')}` {dashboard.get('output_completion_percent', 0)}%",
            f"- Attention level: **{dashboard.get('attention_level', 'unknown')}**",
            f"- Pending queue items: {dashboard.get('pending_total', 0)}",
        ])
        for item in dashboard.get("next_actions") or []:
            lines.append(f"- Next: {item}")
        lines.append("")
    lines.extend([
        "## Outputs",
        "",
        "| output | status | file |",
        "|---|---|---|",
    ])
    for name, rel in OUTPUT_TARGETS.items():
        label = OUTPUT_DISPLAY_NAMES.get(name, name)
        lines.append(f"| {label} | {progress.get('outputs', {}).get(name, '')} | `{rel}` |")
    queues = progress.get("queues") or {}
    et = queues.get("evidence_closure_todos") or {}
    top_open = et.get("top_open") or []
    lines.extend([
        "",
        "## Evidence closure TODO",
        "",
        f"Canonical table: `{et.get('file', '05_audit/evidence_closure_todo_register.csv')}`",
        "",
        "| total | open | resolved | manual path open | watcher path open | local AI path open |",
        "|---:|---:|---:|---:|---:|---:|",
        f"| {et.get('total', 0)} | {et.get('open', 0)} | {et.get('resolved', 0)} | {et.get('manual_path_open', 0)} | {et.get('watcher_path_open', 0)} | {et.get('local_ai_path_open', 0)} |",
        "",
        "> 本表由 evidence/supplement/fulltext/online todo/Zotero writeback 自动汇总；本地 AI、人工补全文/补文献、watcher 完成后刷新进度即可核销。",
    ])
    if top_open:
        lines.extend(["", "Top open evidence-closure tasks:", "", "| task | type | target | path | next action |", "|---|---|---|---|---|"])
        for row in top_open[:10]:
            lines.append(
                f"| {_dashboard_cell(row.get('task_id', ''))} | {_dashboard_cell(row.get('task_type', ''))} | "
                f"{_dashboard_cell(row.get('target_ref_or_doi') or row.get('title', ''))} | {_dashboard_cell(row.get('required_path', ''))} | "
                f"{_dashboard_cell(row.get('next_action', ''))} |"
            )
    lines.extend([
        "",
        "## Source-register counts",
        "",
        f"**{queues.get('attention_text', 'No queue summary available.')}**",
        "",
        "> 规则：AI 在 A/B/C 中决定是否采用补文献。只有 `accepted_for_draft`、`used_in_current_draft` 或 `synced/applied` 可以作为正文证据；`proposed/pending/queued_for_watcher` 只是候选、请求或同步队列状态，不能被当作已读取证据。",
        "",
        "| queue | total | open/proposed/queued | used/resolved/synced | failed/deferred | file |",
        "|---|---:|---:|---:|---:|---|",
    ])
    ev = queues.get("evidence_gaps") or {}
    sup = queues.get("supplement_candidates") or {}
    ft = queues.get("fulltext_requests") or {}
    ot = queues.get("online_local_todos") or {}
    zw = queues.get("zotero_writeback") or {}
    lines.append(f"| 证据缺口 | {ev.get('total', 0)} | {ev.get('open', 0)} | {ev.get('resolved', 0)} | {ev.get('rejected_or_deferred', 0)} | `{ev.get('file', '05_audit/evidence_gap_register.csv')}` |")
    lines.append(f"| 补文献候选 | {sup.get('total', 0)} | {sup.get('proposed', 0)} | {sup.get('used_in_current_draft_pending_zotero', 0)} used / {sup.get('synced', 0)} synced | {sup.get('rejected_or_duplicate', 0)} | `{sup.get('file', '05_audit/supplement_candidate_register.csv')}` |")
    lines.append(f"| 全文请求 | {ft.get('total', 0)} | {ft.get('pending_or_plan_created', 0)} pending / {ft.get('fetched_not_marked_used', 0)} fetched | {ft.get('used_in_current_draft', 0)} used | {ft.get('failed_or_deferred', 0)} | `{ft.get('file', '05_audit/fulltext_request_register.csv')}` |")
    lines.append(f"| 线上待本地处理 | {ot.get('total', 0)} | {ot.get('open', 0)} | {ot.get('resolved', 0)} resolved | {ot.get('rejected_or_deferred', 0)} | `{ot.get('file', '05_audit/online_todo_register.csv')}` / `{ot.get('markdown_file', '05_audit/LOCAL_AI_TODO.md')}` |")
    lines.append(f"| Zotero 写回计划 | {zw.get('total', 0)} | {zw.get('pending', 0)} | {zw.get('synced_or_applied', 0)} | {zw.get('rejected_or_deferred', 0)} | `{zw.get('file', '06_zotero_writeback/zotero_stage4_writeback_plan.jsonl')}` |")

    closure = progress.get("evidence_closure") or {}
    if closure:
        lines.extend([
            "",
            "## Step 8 evidence closure status",
            "",
            f"- Status: **{closure.get('status', 'unknown')}**",
            f"- Pending evidence tasks: {closure.get('evidence_pending_total', 0)}",
            f"- Message: {closure.get('message', '')}",
        ])
        for item in closure.get("remaining_actions") or []:
            lines.append(f"- Remaining: {item}")

    failed_details = (ft.get("failed_details") or [])[:10]
    if failed_details:
        lines.extend(["", "## Fulltexts needing manual supply（全文自动获取失败）", "", "| request | paragraph | DOI/ref | reason | manual supply instruction |", "|---|---|---|---|---|"])
        for row in failed_details:
            lines.append(
                f"| {_dashboard_cell(row.get('request_id', ''))} | {_dashboard_cell(row.get('paragraph_id', ''))} | "
                f"{_dashboard_cell(row.get('ref_or_doi', ''))} | {_dashboard_cell(row.get('failure_reason', ''))} | "
                f"{_dashboard_cell(row.get('manual_supply_instruction', ''))} |"
            )
    elif int(ft.get('failed_or_deferred', 0) or 0):
        lines.extend([
            "",
            "## Fulltexts needing manual supply（全文自动获取失败）",
            "",
            "有全文获取失败或延期项。请打开 `05_audit/fulltext_request_register.csv` 查看 `failure_reason` 和 `manual_supply_instruction`。人工补充时，把 PDF 加入当前项目 Zotero 条目，或放入当前 MCP/本地目录可读附件位置；随后让本地 AI 重新读取 PDF text，调用 `stage4_mark_fulltext_used` 或写入等价已读状态，再刷新本节进度。",
        ])

    lines.extend(["", "## Audit files", "", "| audit | status | file |", "|---|---|---|"])
    for name, rel in AUDIT_TARGETS.items():
        lines.append(f"| {name} | {progress.get('audit', {}).get(name, '')} | `{rel}` |")
    (sec_dir / "00_overview" / "STAGE4_PROGRESS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_stage4_dashboard_markdown(sec_dir: Path, progress: dict[str, Any]) -> None:
    dashboard = progress.get("dashboard") or {}
    queues = progress.get("queues") or {}
    manifest = _read_json_object(sec_dir / "stage4_manifest.json")
    lines = [
        f"# Stage4 dashboard — {progress.get('section', '')} {progress.get('section_title', '')}",
        "",
        f"Updated: {progress.get('updated_at', '')}",
        f"Workspace: `{sec_dir}`",
        "",
        "## At a glance",
        "",
        "| signal | value |",
        "|---|---|",
        f"| Overall status | **{progress.get('overall_status', '')}** |",
        f"| Output completion | `{dashboard.get('output_completion_bar', '')}` {dashboard.get('output_completion_percent', 0)}% |",
        f"| Attention level | **{dashboard.get('attention_level', 'unknown')}** |",
        f"| Pending queue items | {dashboard.get('pending_total', 0)} |",
        f"| Seed papers | {manifest.get('selected_count', 0)} selected / {manifest.get('candidate_count', 0)} candidate / {manifest.get('omitted_count', 0)} omitted |",
        f"| Queue note | {queues.get('attention_text', 'No queue summary available.')} |",
        "",
        "## A/B/C board",
        "",
        "| phase | status | parsed signal | attention | file |",
        "|---|---|---|---:|---|",
    ]
    for card in dashboard.get("phase_cards") or []:
        lines.append(
            f"| {card.get('label', '')} | {card.get('status', '')} | {card.get('summary', '')} | "
            f"{card.get('attention_count', 0)} | `{card.get('file', '')}` |"
        )

    lines.extend([
        "",
        "## Evidence closure",
        "",
        "> Proposed, pending, queued, or online-only evidence is not safe for final draft claims until it is fetched/adopted/used or synced. `evidence_closure_todo_register.csv` is the canonical Step 8 TODO table; the detailed source-register counts below are secondary.",
        "",
    ])
    et = queues.get("evidence_closure_todos") or {}
    top_open = et.get("top_open") or []
    lines.extend([
        "| evidence closure TODO | value |",
        "|---|---:|",
        f"| total | {et.get('total', 0)} |",
        f"| open | {et.get('open', 0)} |",
        f"| resolved | {et.get('resolved', 0)} |",
        f"| manual path open | {et.get('manual_path_open', 0)} |",
        f"| watcher path open | {et.get('watcher_path_open', 0)} |",
        f"| local AI path open | {et.get('local_ai_path_open', 0)} |",
        f"| file | `{et.get('file', '05_audit/evidence_closure_todo_register.csv')}` |",
    ])
    if top_open:
        lines.extend(["", "Top open evidence-closure tasks:", "", "| task | type | target | path | next action |", "|---|---|---|---|---|"])
        for row in top_open[:10]:
            lines.append(
                f"| {_dashboard_cell(row.get('task_id', ''))} | {_dashboard_cell(row.get('task_type', ''))} | "
                f"{_dashboard_cell(row.get('target_ref_or_doi') or row.get('title', ''))} | {_dashboard_cell(row.get('required_path', ''))} | "
                f"{_dashboard_cell(row.get('next_action', ''))} |"
            )
    lines.extend([
        "",
        "### Source-register counts",
        "",
        "| queue | total | open / pending | resolved / used / synced | failed / manual | file |",
        "|---|---:|---:|---:|---:|---|",
    ])
    ev = queues.get("evidence_gaps") or {}
    sup = queues.get("supplement_candidates") or {}
    ft = queues.get("fulltext_requests") or {}
    ot = queues.get("online_local_todos") or {}
    zw = queues.get("zotero_writeback") or {}
    lines.append(f"| 证据缺口 | {ev.get('total', 0)} | {ev.get('open', 0)} | {ev.get('resolved', 0)} | {ev.get('rejected_or_deferred', 0)} | `{ev.get('file', '05_audit/evidence_gap_register.csv')}` |")
    lines.append(f"| 补文献候选 | {sup.get('total', 0)} | {sup.get('proposed', 0)} proposed / {sup.get('accepted_pending_zotero', 0) + sup.get('used_in_current_draft_pending_zotero', 0)} pending sync | {sup.get('synced', 0)} synced | {sup.get('rejected_or_duplicate', 0)} | `{sup.get('file', '05_audit/supplement_candidate_register.csv')}` |")
    lines.append(f"| 全文请求 | {ft.get('total', 0)} | {ft.get('pending_or_plan_created', 0)} pending / {ft.get('fetched_not_marked_used', 0)} fetched | {ft.get('used_in_current_draft', 0)} used | {ft.get('failed_or_deferred', 0)} | `{ft.get('file', '05_audit/fulltext_request_register.csv')}` |")
    lines.append(f"| 线上待本地处理 | {ot.get('total', 0)} | {ot.get('open', 0)} | {ot.get('resolved', 0)} | {ot.get('rejected_or_deferred', 0)} | `{ot.get('file', '05_audit/online_todo_register.csv')}` / `{ot.get('markdown_file', '05_audit/LOCAL_AI_TODO.md')}` |")
    lines.append(f"| Zotero 写回计划 | {zw.get('total', 0)} | {zw.get('pending', 0)} | {zw.get('synced_or_applied', 0)} | {zw.get('rejected_or_deferred', 0)} | `{zw.get('file', '06_zotero_writeback/zotero_stage4_writeback_plan.jsonl')}` |")

    failed_details = (ft.get("failed_details") or [])[:10]
    if failed_details:
        lines.extend(["", "## Fulltexts needing manual supply（全文自动获取失败）", "", "| request | paragraph | DOI/ref | reason | manual supply instruction |", "|---|---|---|---|---|"])
        for row in failed_details:
            lines.append(
                f"| {_dashboard_cell(row.get('request_id', ''))} | {_dashboard_cell(row.get('paragraph_id', ''))} | "
                f"{_dashboard_cell(row.get('ref_or_doi', ''))} | {_dashboard_cell(row.get('failure_reason', ''))} | "
                f"{_dashboard_cell(row.get('manual_supply_instruction', ''))} |"
            )
    elif int(ft.get('failed_or_deferred', 0) or 0):
        lines.extend([
            "",
            "## Fulltexts needing manual supply（全文自动获取失败）",
            "",
            "- 打开 `05_audit/fulltext_request_register.csv`，找到 `status=failed_needs_manual_supply` / `failed` 的行。",
            "- 优先确认该 DOI 是否为 ScienceDirect/Elsevier；如果是，先让本地 AI/MCP 复查 `sciencedirect_fulltext_by_doi` 或 fulltext queue 是否确实失败。",
            "- 人工把 PDF 加入当前项目 Zotero 条目，或放入当前 MCP/本地目录可读附件位置。remote_mcp 模式不要只放在 AI 客户端的影子副本目录。",
            "- 让本地 AI 重新调用 Zotero/PDF text 读取工具，成功后调用 `stage4_mark_fulltext_used` 并 `stage4_refresh_progress`。",
        ])

    outline = dashboard.get("paragraph_outline") or {}
    draft = dashboard.get("section_draft") or {}
    lines.extend([
        "",
        "## Paragraph board",
        "",
        f"Planned paragraphs: {outline.get('paragraph_count', 0)}; paragraph files: {draft.get('paragraph_files', 0)}; blocked/caveat paragraphs: {draft.get('blocked_paragraphs', 0)} / {draft.get('caveat_paragraphs', 0)}.",
        "",
        "| paragraph | title | refs | decision/status | flags | file |",
        "|---|---|---:|---|---|---|",
    ])
    paragraph_rows = _merge_paragraph_dashboard_rows(outline.get("paragraphs") or [], draft.get("paragraphs") or [])
    if paragraph_rows:
        for row in paragraph_rows[:40]:
            lines.append(
                f"| {_dashboard_cell(row.get('paragraph_id', ''))} | {_dashboard_cell(row.get('title', ''))} | {row.get('ref_count', 0)} | "
                f"{_dashboard_cell(row.get('status', ''))} | {_dashboard_cell(row.get('flags', ''))} | `{_dashboard_cell(row.get('file', ''))}` |"
            )
        if len(paragraph_rows) > 40:
            lines.append(f"| ... | {len(paragraph_rows) - 40} more paragraphs omitted from dashboard |  |  |  |  |")
    else:
        lines.append("| - | No paragraph headings or paragraph files parsed yet. | 0 | - | - | - |")

    checklist = dashboard.get("human_review_checklist") or {}
    local_todo = dashboard.get("local_todo") or {}
    action_log = dashboard.get("action_log") or {}
    lines.extend([
        "",
        "## Human review",
        "",
        "| item | value |",
        "|---|---|",
        f"| Checklist | {checklist.get('checked', 0)} checked / {checklist.get('open', 0)} open / {checklist.get('total', 0)} total |",
        f"| LOCAL_AI_TODO | {local_todo.get('open', 0)} open / {local_todo.get('done', 0)} done |",
        f"| AI action log | {action_log.get('rows', 0)} records |",
        f"| C draft citations | {draft.get('draft_citations', {}).get('re_refs', 0)} RE / {draft.get('draft_citations', {}).get('supp_refs', 0)} SUPP / {draft.get('draft_citations', {}).get('online_supp_refs', 0)} ONLINE_SUPP |",
        f"| C unresolved markers | {draft.get('unresolved_marker_count', 0)} |",
    ])

    risk_flags = dashboard.get("risk_flags") or []
    lines.extend(["", "## Risk flags", ""])
    if risk_flags:
        for flag in risk_flags:
            lines.append(f"- **{flag.get('level', 'review')}**: {flag.get('message', '')}")
    else:
        lines.append("- No parsed dashboard risk flags.")

    lines.extend(["", "## Recommended next actions", ""])
    for i, item in enumerate(dashboard.get("next_actions") or ["Refresh progress after writing A/B/C outputs."], start=1):
        lines.append(f"{i}. {item}")

    lines.extend([
        "",
        "## Source files",
        "",
        "- `03_outputs/07_section_literature_analysis.md`",
        "- `03_outputs/08_paragraph_outline.md`",
        "- `03_outputs/09_paragraphs/Pxx.md`",
        "- `03_outputs/09_section_draft.md`",
        "- `03_outputs/09_section_completion_report.md`",
        "- `05_audit/human_review_checklist.md`",
        "- `05_audit/LOCAL_AI_TODO.md`",
    ])
    (sec_dir / "00_overview" / "STAGE4_DASHBOARD.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def format_seed_paper(p: dict[str, Any]) -> str:
    abstract = clean_text(p.get("摘要", ""))
    if len(abstract) > 1400:
        abstract = abstract[:1400].rstrip() + " ..."
    return f"""### {p.get('编号', '')}｜{p.get('关联类型', '')}｜{p.get('标题', '')}
- ZoteroKey: {p.get('ZoteroKey', '')}
- DOI: {p.get('DOI', '')}
- Year: {p.get('发表年份', '')}
- Authors: {p.get('作者', '')}
- Journal: {p.get('期刊', '')}
- Relevance level: {p.get('相关性等级', '')}
- Step06 direct section: {p.get('最直接相关章节', '')}
- Step06 indirect section: {p.get('间接相关章节', '')}
- Step06 contribution/application point: {p.get('核心贡献与应用点', '')}
- Step06 reason: {p.get('Step06分类理由', '')}
- Abstract: {abstract}
"""


def _meaningful_csv_rows(path: Path, meaningful_fields: list[str]) -> list[dict[str, str]]:
    rows = _read_csv_dicts(path)
    out: list[dict[str, str]] = []
    for row in rows:
        status = clean_text(row.get("status", "")).lower()
        if status == "template":
            continue
        if any(clean_text(row.get(field, "")) for field in meaningful_fields):
            out.append(row)
    return out


def _read_csv_dicts(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            return [{str(k): clean_text(v) for k, v in row.items() if k is not None} for row in csv.DictReader(f)]
    except Exception:
        return []


def _write_csv_dicts(path: Path, rows: list[dict[str, Any]], headers: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames: list[str] = list(headers or [])
    if path.exists() and not fieldnames:
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as f:
                fieldnames = [str(h) for h in (csv.DictReader(f).fieldnames or []) if h]
        except Exception:
            fieldnames = []
    for row in rows:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(str(key))
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({h: clean_text(row.get(h, "")) for h in fieldnames})


def _set_if_changed(row: dict[str, Any], key: str, value: Any) -> bool:
    val = clean_text(value)
    if clean_text(row.get(key, "")) == val:
        return False
    row[key] = val
    return True


def _set_if_missing(row: dict[str, Any], key: str, value: Any) -> bool:
    if clean_text(row.get(key, "")):
        return False
    row[key] = clean_text(value)
    return True


def _default_manual_fulltext_instruction() -> str:
    return "请在当前项目 Zotero 对应条目手动添加正文 PDF，或把 PDF 放到当前 MCP/本地目录可读位置后重跑 Step 8；remote_mcp 模式不要放到 AI 客户端的影子副本。"


def _row_probe_values(row: dict[str, Any], keys: list[str]) -> set[str]:
    probes: set[str] = set()
    for key in keys:
        value = clean_text(row.get(key, ""))
        if not value:
            continue
        probes.add(value.lower())
        doi = _normalize_stage4_doi(value)
        if doi:
            probes.add(doi.lower())
    return probes


def _normalize_stage4_doi(value: Any) -> str:
    text = clean_text(value)
    text = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", text, flags=re.I)
    text = re.sub(r"^doi:\s*", "", text, flags=re.I).strip()
    return text if re.match(r"^10\.\d{4,9}/\S+$", text, flags=re.I) else ""


def _rows_match_target(row: dict[str, Any], target: str, title: str = "") -> bool:
    probes = {clean_text(target).lower(), clean_text(title).lower()}
    doi = _normalize_stage4_doi(target)
    if doi:
        probes.add(doi.lower())
    probes = {p for p in probes if p}
    if not probes:
        return False
    row_text = " ".join(clean_text(row.get(k, "")).lower() for k in ["candidate_id", "doi", "ref_or_doi", "zotero_key", "title", "request_id"])
    return any(p in row_text for p in probes)


def _reconcile_online_todos(sec_dir: Path, todo_rows: list[dict[str, str]], supplement_rows: list[dict[str, str]], fulltext_rows: list[dict[str, str]]) -> bool:
    changed = False
    a_text = (sec_dir / OUTPUT_TARGETS["07_section_literature_analysis"]).read_text(encoding="utf-8", errors="ignore").lower() if (sec_dir / OUTPUT_TARGETS["07_section_literature_analysis"]).exists() else ""
    draft_text = (sec_dir / OUTPUT_TARGETS["09_section_draft"]).read_text(encoding="utf-8", errors="ignore").lower() if (sec_dir / OUTPUT_TARGETS["09_section_draft"]).exists() else ""
    for row in todo_rows:
        if _queue_status(row.get("status", "")) == "resolved":
            continue
        todo_type = clean_text(row.get("todo_type", "")).lower()
        target = clean_text(row.get("target_ref_or_doi") or "")
        title = clean_text(row.get("title") or "")
        if "supp" in todo_type or "zotero" in todo_type or "sync" in todo_type or "research_article_type_validation" in todo_type:
            matches = [s for s in supplement_rows if _rows_match_target(s, target, title)]
            if any(_supplement_category(s) == "synced" or clean_text(s.get("status", "")).lower() == "manual_zotero_synced" for s in matches):
                changed |= _set_if_changed(row, "status", "resolved")
                changed |= _set_if_changed(row, "resolved_by", "watcher_or_manual_zotero_sync")
                changed |= _set_if_missing(row, "resolved_at", datetime.now().isoformat(timespec="seconds"))
            elif any(_supplement_category(s) == "rejected" for s in matches):
                changed |= _set_if_changed(row, "status", "resolved_rejected_or_deferred")
                changed |= _set_if_changed(row, "resolved_by", "local_ai_decision")
                changed |= _set_if_missing(row, "resolved_at", datetime.now().isoformat(timespec="seconds"))
            elif any(clean_text(s.get("status", "")).lower() == "sync_failed_needs_manual_sync" for s in matches):
                changed |= _set_if_changed(row, "status", "manual_zotero_sync_needed")
        elif "fulltext" in todo_type or "pdf" in todo_type:
            matches = [f for f in fulltext_rows if _rows_match_target(f, target, title)]
            if any(_fulltext_category(f) == "used" for f in matches):
                changed |= _set_if_changed(row, "status", "resolved")
                changed |= _set_if_changed(row, "resolved_by", "local_ai_fulltext_read")
                changed |= _set_if_missing(row, "resolved_at", datetime.now().isoformat(timespec="seconds"))
            elif any(_fulltext_category(f) == "fetched" for f in matches):
                changed |= _set_if_changed(row, "status", "ai_read_required")
            elif any(_fulltext_category(f) == "failed" for f in matches):
                changed |= _set_if_changed(row, "status", "manual_fulltext_supply_needed")
        elif "a_analysis_backfill" in todo_type:
            target_l = target.lower()
            title_l = title.lower()
            if (target_l and target_l in a_text) or (title_l and title_l in a_text):
                changed |= _set_if_changed(row, "status", "resolved")
                changed |= _set_if_changed(row, "resolved_by", "a_analysis_contains_supplement")
                changed |= _set_if_missing(row, "resolved_at", datetime.now().isoformat(timespec="seconds"))
        elif "citation" in todo_type and "online_supp" not in draft_text:
            changed |= _set_if_changed(row, "status", "resolved")
            changed |= _set_if_changed(row, "resolved_by", "no_online_supp_in_current_draft")
            changed |= _set_if_missing(row, "resolved_at", datetime.now().isoformat(timespec="seconds"))
    return changed

def _upsert_stage4_csv_row(path: Path, row_obj: dict[str, Any], *, key_fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    headers: list[str] = []
    rows: list[dict[str, str]] = []
    if path.exists():
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                headers = [str(h) for h in (reader.fieldnames or []) if h]
                rows = [{str(k): clean_text(v) for k, v in row.items() if k is not None} for row in reader]
        except Exception:
            headers = []
            rows = []
        try:
            backup = path.with_suffix(path.suffix + f".bak_{datetime.now().strftime('%Y%m%dT%H%M%S')}")
            backup.write_bytes(path.read_bytes())
        except Exception:
            pass
    row = {str(k): clean_text(v) for k, v in row_obj.items()}
    if not headers:
        headers = list(row.keys())
    for key in row:
        if key not in headers:
            headers.append(key)
    match_idx: int | None = None
    for i, existing in enumerate(rows):
        for key in key_fields:
            val = clean_text(row.get(key, ""))
            if val and clean_text(existing.get(key, "")).lower() == val.lower():
                match_idx = i
                break
        if match_idx is not None:
            break
    if match_idx is None:
        rows.append(row)
    else:
        merged = dict(rows[match_idx])
        for key, val in row.items():
            if val != "" or key not in merged:
                merged[key] = val
        rows[match_idx] = merged
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for existing in rows:
            writer.writerow({h: existing.get(h, "") for h in headers})


def _append_stage4_action_log(
    sec_dir: Path,
    *,
    phase: str,
    action: str,
    target: str = "",
    reason: str = "",
    output_file_or_plan_id: str = "",
    human_review: str = "pending",
) -> None:
    path = sec_dir / AUDIT_TARGETS["ai_action_log"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(
            "| time | phase | action | target | reason | output_file_or_plan_id | human_review |\n|---|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    def cell(value: str) -> str:
        return clean_text(value).replace("|", "/")
    line = (
        f"| {datetime.now().isoformat(timespec='seconds')} | {cell(phase)} | {cell(action)} | "
        f"{cell(target)} | {cell(reason)} | {cell(output_file_or_plan_id)} | {cell(human_review)} |\n"
    )
    with path.open("a", encoding="utf-8") as f:
        f.write(line)


def _read_jsonl_objects(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    out: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(obj, dict):
            continue
        if clean_text(obj.get("status", "")).lower() == "template":
            continue
        out.append(obj)
    return out


def _read_json_object(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return obj if isinstance(obj, dict) else {}


def _read_text_if_exists(path: Path) -> str:
    if not path.exists():
        return ""
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""


def _is_placeholder_markdown(text: str) -> bool:
    stripped = text.strip()
    if not stripped:
        return True
    return PLACEHOLDER_MARKER in stripped and len(stripped) < 500


def _analyze_literature_analysis_md(path: Path) -> dict[str, Any]:
    text = _read_text_if_exists(path)
    citations = _citation_counts(text)
    if _is_placeholder_markdown(text):
        return {
            "exists": path.exists(),
            "ref_count": 0,
            "table_rows": 0,
            "abstract_sufficient": 0,
            "needs_pdf": 0,
            "needs_fulltext": 0,
            "needs_fulltext_or_pdf": 0,
            "needs_supplement": 0,
            "not_suitable": 0,
            "citation_counts": citations,
        }

    table_rows = [
        row for row in _markdown_table_rows(text)
        if _row_has_any(row, ["ref_id", "编号", "zoterokey", "sufficiency", "action_needed", "evidence_for_section"])
    ]
    row_texts = [" ".join(row.values()).lower() for row in table_rows]
    if row_texts:
        abstract_sufficient = sum(1 for s in row_texts if "摘要足够" in s or ("abstract" in s and ("sufficient" in s or "enough" in s)))
        needs_pdf = sum(1 for s in row_texts if "需pdf" in s or "pdf片段" in s or "pdf text" in s or "pdf" in s)
        needs_fulltext = sum(1 for s in row_texts if "需全文" in s or "需要全文" in s or "fulltext" in s or "full text" in s)
        needs_fulltext_or_pdf = sum(1 for s in row_texts if "需pdf" in s or "pdf片段" in s or "pdf text" in s or "pdf" in s or "需全文" in s or "需要全文" in s or "fulltext" in s or "full text" in s)
        needs_supplement = sum(1 for s in row_texts if "需补文献" in s or "补文献" in s or "supplement" in s)
        not_suitable = sum(1 for s in row_texts if "不适合" in s or "not suitable" in s or "irrelevant" in s)
    else:
        abstract_sufficient = len(re.findall(r"摘要足够|abstract\s+(?:is\s+)?(?:sufficient|enough)", text, flags=re.I))
        needs_pdf = len(re.findall(r"需\s*PDF|PDF\s*片段|pdf\s*text", text, flags=re.I))
        needs_fulltext = len(re.findall(r"需\s*全文|需要全文|full\s*text|fulltext", text, flags=re.I))
        needs_fulltext_or_pdf = needs_pdf + needs_fulltext
        needs_supplement = len(re.findall(r"需\s*补文献|补文献|supplement", text, flags=re.I))
        not_suitable = len(re.findall(r"不适合|not\s+suitable|irrelevant", text, flags=re.I))

    table_ref_ids = {clean_text(row.get("ref_id") or row.get("编号") or row.get("Ref ID") or "") for row in table_rows}
    table_ref_ids.discard("")
    ref_count = max(citations["re_refs"], len(table_ref_ids), len(table_rows))
    return {
        "exists": path.exists(),
        "ref_count": ref_count,
        "table_rows": len(table_rows),
        "abstract_sufficient": abstract_sufficient,
        "needs_pdf": needs_pdf,
        "needs_fulltext": needs_fulltext,
        "needs_fulltext_or_pdf": needs_fulltext_or_pdf,
        "needs_supplement": needs_supplement,
        "not_suitable": not_suitable,
        "citation_counts": citations,
    }


def _analyze_paragraph_outline_md(path: Path) -> dict[str, Any]:
    text = _read_text_if_exists(path)
    if _is_placeholder_markdown(text):
        return {
            "exists": path.exists(),
            "paragraph_count": 0,
            "ready_paragraphs": 0,
            "needs_attention_paragraphs": 0,
            "paragraphs": [],
            "citation_counts": _citation_counts(text),
        }

    paragraphs: list[dict[str, Any]] = []
    for block in _extract_paragraph_blocks(text):
        fields = {
            "core_claim": _extract_bullet_field(block["text"], ["core_claim", "核心主张", "Core claim"]),
            "supporting_refs": _extract_bullet_field(block["text"], ["supporting_refs", "支撑文献", "Supporting refs"]),
            "evidence_sufficiency": _extract_bullet_field(block["text"], ["evidence_sufficiency", "证据充分性", "Evidence sufficiency"]),
            "action_before_writing": _extract_bullet_field(block["text"], ["action_before_writing", "gap_plan", "Action before writing"]),
            "local_ai_todo_id": _extract_bullet_field(block["text"], ["local_ai_todo_id", "todo_id", "TODO"]),
        }
        refs = _citation_counts(block["text"])
        status = _paragraph_attention_status(" ".join(v for v in fields.values() if v))
        paragraphs.append(
            {
                "paragraph_id": block["paragraph_id"],
                "title": block["title"],
                "status": status,
                "ref_count": refs["total_unique"],
                "re_refs": refs["re_refs"],
                "supp_refs": refs["supp_refs"],
                "online_supp_refs": refs["online_supp_refs"],
                "core_claim": fields["core_claim"],
                "evidence_sufficiency": fields["evidence_sufficiency"],
                "action_before_writing": fields["action_before_writing"],
                "local_ai_todo_id": fields["local_ai_todo_id"],
            }
        )
    needs_attention = sum(1 for p in paragraphs if p["status"] == "needs_attention")
    return {
        "exists": path.exists(),
        "paragraph_count": len(paragraphs),
        "ready_paragraphs": sum(1 for p in paragraphs if p["status"] == "ready"),
        "needs_attention_paragraphs": needs_attention,
        "paragraphs": paragraphs,
        "citation_counts": _citation_counts(text),
    }


def _analyze_section_draft_md(sec_dir: Path) -> dict[str, Any]:
    draft_path = sec_dir / OUTPUT_TARGETS["09_section_draft"]
    draft_text = _read_text_if_exists(draft_path)
    draft_citations = _citation_counts("" if _is_placeholder_markdown(draft_text) else draft_text)
    draft_unresolved = 0 if _is_placeholder_markdown(draft_text) else _count_unresolved_markers(draft_text)
    paragraphs: list[dict[str, Any]] = []
    paragraph_dir = sec_dir / "03_outputs" / "09_paragraphs"
    if paragraph_dir.exists():
        for path in sorted(paragraph_dir.glob("P*.md")):
            pid = path.stem.upper()
            if not _is_real_paragraph_id(pid):
                continue
            text = _read_text_if_exists(path)
            if _is_placeholder_markdown(text):
                continue
            decision = _extract_bullet_field(text, ["decision", "Decision", "写作决定"])
            citations = _citation_counts(text)
            unresolved = _count_unresolved_markers(text)
            status = _paragraph_file_status(text, decision)
            title = _first_markdown_heading(text) or pid
            flags: list[str] = []
            if citations["online_supp_refs"]:
                flags.append("ONLINE_SUPP")
            if unresolved:
                flags.append(f"{unresolved} unresolved")
            if status in {"blocked", "caveat"}:
                flags.append(status)
            paragraphs.append(
                {
                    "paragraph_id": pid,
                    "title": title,
                    "status": status,
                    "decision": decision,
                    "ref_count": citations["total_unique"],
                    "re_refs": citations["re_refs"],
                    "supp_refs": citations["supp_refs"],
                    "online_supp_refs": citations["online_supp_refs"],
                    "unresolved_marker_count": unresolved,
                    "flags": ", ".join(flags),
                    "file": str(path.relative_to(sec_dir)),
                }
            )
    return {
        "exists": draft_path.exists(),
        "paragraph_files": len(paragraphs),
        "blocked_paragraphs": sum(1 for p in paragraphs if p["status"] == "blocked"),
        "caveat_paragraphs": sum(1 for p in paragraphs if p["status"] == "caveat"),
        "written_paragraphs": sum(1 for p in paragraphs if p["status"] in {"written", "caveat"}),
        "draft_citations": draft_citations,
        "unresolved_marker_count": draft_unresolved + sum(int(p["unresolved_marker_count"]) for p in paragraphs),
        "paragraphs": paragraphs,
    }


def _analyze_completion_report_md(path: Path) -> dict[str, Any]:
    text = _read_text_if_exists(path)
    if _is_placeholder_markdown(text):
        text = ""
    return {
        "exists": path.exists(),
        "citation_counts": _citation_counts(text),
        "human_review_mentions": len(re.findall(r"人工核查|人工审查|human\s+review|needs_review|需核查|待核查", text, flags=re.I)),
        "unresolved_marker_count": _count_unresolved_markers(text),
    }


def _analyze_checklist_md(path: Path) -> dict[str, Any]:
    text = _read_text_if_exists(path)
    matches = list(re.finditer(r"(?im)^\s*[-*]\s*\[([ xX])\]\s*(.+?)\s*$", text))
    open_items = [clean_text(m.group(2)) for m in matches if m.group(1).strip().lower() != "x"]
    checked = sum(1 for m in matches if m.group(1).strip().lower() == "x")
    return {
        "exists": path.exists(),
        "total": len(matches),
        "checked": checked,
        "open": len(open_items),
        "open_items": open_items[:8],
    }


def _analyze_local_todo_md(path: Path) -> dict[str, Any]:
    text = _read_text_if_exists(path)
    if not text.strip():
        return {"exists": path.exists(), "total": 0, "open": 0, "done": 0, "open_items": []}
    imported = re.split(r"(?im)^##\s+Imported TODOs\s*$", text, maxsplit=1)
    body = imported[1] if len(imported) > 1 else text
    checkbox_matches = list(re.finditer(r"(?im)^\s*[-*]\s*\[([ xX])\]\s*(.+?)\s*$", body))
    if checkbox_matches:
        open_items = [clean_text(m.group(2)) for m in checkbox_matches if m.group(1).strip().lower() != "x"]
        done = sum(1 for m in checkbox_matches if m.group(1).strip().lower() == "x")
        return {"exists": path.exists(), "total": len(checkbox_matches), "open": len(open_items), "done": done, "open_items": open_items[:8]}
    bullets = [
        clean_text(re.sub(r"^\s*[-*]\s+", "", line))
        for line in body.splitlines()
        if re.match(r"^\s*[-*]\s+\S", line)
    ]
    bullets = [b for b in bullets if b and "等待线上输出包" not in b and "Typical TODO" not in b]
    waiting_only = "等待线上输出包" in body and not bullets
    return {
        "exists": path.exists(),
        "total": 0 if waiting_only else len(bullets),
        "open": 0 if waiting_only else len(bullets),
        "done": 0,
        "open_items": bullets[:8],
    }


def _analyze_action_log_md(path: Path) -> dict[str, Any]:
    text = _read_text_if_exists(path)
    return {"exists": path.exists(), "rows": len(_markdown_table_rows(text))}


def _markdown_table_rows(text: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines) - 1:
        if "|" not in lines[i] or "|" not in lines[i + 1] or not _is_markdown_separator_row(lines[i + 1]):
            i += 1
            continue
        headers = _split_markdown_table_line(lines[i])
        j = i + 2
        while j < len(lines) and "|" in lines[j] and lines[j].strip():
            if not _is_markdown_separator_row(lines[j]):
                cells = _split_markdown_table_line(lines[j])
                row = {headers[k]: cells[k] if k < len(cells) else "" for k in range(len(headers))}
                rows.append(row)
            j += 1
        i = j
    return rows


def _split_markdown_table_line(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [clean_text(cell) for cell in stripped.split("|")]


def _is_markdown_separator_row(line: str) -> bool:
    stripped = line.strip().strip("|").strip()
    return bool(stripped) and all(ch in "-:| " for ch in stripped)


def _row_has_any(row: dict[str, str], keys: list[str]) -> bool:
    lower_keys = {clean_text(k).lower().replace(" ", "_") for k in row}
    return any(key.lower().replace(" ", "_") in lower_keys for key in keys)


def _extract_paragraph_blocks(text: str) -> list[dict[str, str]]:
    pattern = re.compile(r"(?im)^\s*#{1,6}\s*(P\d{1,3})\b\s*[:：\-—]?\s*(.*?)\s*$")
    matches = list(pattern.finditer(text))
    blocks: list[dict[str, str]] = []
    for idx, match in enumerate(matches):
        pid = match.group(1).upper()
        if not _is_real_paragraph_id(pid):
            continue
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        blocks.append({"paragraph_id": pid, "title": clean_text(match.group(2)) or pid, "text": text[match.start():end]})
    return blocks


def _extract_bullet_field(text: str, names: list[str]) -> str:
    for name in names:
        match = re.search(rf"(?im)^\s*[-*]\s*{re.escape(name)}\s*[:：]\s*(.+?)\s*$", text)
        if match:
            return clean_text(match.group(1))
    return ""


def _paragraph_attention_status(signal: str) -> str:
    s = clean_text(signal).lower()
    if not s:
        return "planned"
    attention_tokens = [
        "needs",
        "weak",
        "insufficient",
        "pause",
        "todo",
        "gap",
        "missing",
        "fulltext",
        "supplement",
        "缺口",
        "不足",
        "待",
        "需全文",
        "需补",
        "需本地",
    ]
    if any(token in s for token in attention_tokens):
        if "sufficient" in s and not any(token in s for token in ["needs", "weak", "insufficient", "pause", "gap", "missing"]):
            return "ready"
        return "needs_attention"
    if any(token in s for token in ["sufficient", "ready", "write", "充足", "摘要足够"]):
        return "ready"
    return "planned"


def _paragraph_file_status(text: str, decision: str) -> str:
    s = f"{decision}\n{text[:1200]}".lower()
    if any(token in s for token in ["pause_for_evidence", "pause_for_local_evidence", "blocked", "不能写", "暂停"]):
        return "blocked"
    if "write_with_caveat" in s or "caveat" in s or "带保留" in s:
        return "caveat"
    if "## draft paragraph" in s or "draft paragraph" in s or "正文" in s:
        return "written"
    return "written" if len(text.strip()) > 200 else "in_progress"


def _first_markdown_heading(text: str) -> str:
    match = re.search(r"(?m)^\s*#{1,6}\s+(.+?)\s*$", text)
    return clean_text(match.group(1)) if match else ""


def _citation_counts(text: str) -> dict[str, int]:
    re_refs = {m.group(0).upper() for m in re.finditer(r"\bRE\d{3,}\b", text, flags=re.I)}
    supp_refs = {m.group(0) for m in re.finditer(r"\[SUPP:[^\]]+\]", text, flags=re.I)}
    online_supp_refs = {m.group(0) for m in re.finditer(r"\[ONLINE_SUPP:[^\]]+\]", text, flags=re.I)}
    return {
        "re_refs": len(re_refs),
        "supp_refs": len(supp_refs),
        "online_supp_refs": len(online_supp_refs),
        "total_unique": len(re_refs) + len(supp_refs) + len(online_supp_refs),
    }


def _count_unresolved_markers(text: str) -> int:
    markers = [
        r"\[ONLINE_SUPP:[^\]]+\]",
        r"\bTODO\b",
        r"\bTBD\b",
        r"\bFIXME\b",
        r"\?\?\?",
        r"pause_for_[a-z_]+",
        r"needs_local_[a-z_]+",
        r"待核查",
        r"未核实",
        r"待处理",
        r"需本地",
        r"需全文",
    ]
    return sum(len(re.findall(pattern, text, flags=re.I)) for pattern in markers)


def _output_completion_percent(output_status: dict[str, str]) -> int:
    weights = {"done": 1.0, "in_progress": 0.5, "not_started": 0.0, "missing": 0.0}
    if not OUTPUT_TARGETS:
        return 0
    score = sum(weights.get(output_status.get(name, ""), 0.0) for name in OUTPUT_TARGETS)
    return int(round(score / len(OUTPUT_TARGETS) * 100))


def _ascii_progress_bar(percent: int, width: int = 12) -> str:
    bounded = max(0, min(100, int(percent)))
    filled = int(round(width * bounded / 100))
    return "[" + ("#" * filled) + ("-" * (width - filled)) + "]"


def _stage4_dashboard_risk_flags(
    *,
    output_status: dict[str, str],
    queue_summary: dict[str, Any],
    a_review: dict[str, Any],
    b_review: dict[str, Any],
    c_review: dict[str, Any],
    checklist: dict[str, Any],
    local_todo: dict[str, Any],
) -> list[dict[str, str]]:
    flags: list[dict[str, str]] = []
    pending = queue_summary.get("pending_work") or {}
    if any(int(v or 0) for v in pending.values()):
        flags.append({"level": "blocked", "message": queue_summary.get("attention_text", "仍有证据/全文/Zotero 队列待处理。")})
    if int(pending.get("failed_fulltext_manual_supply", 0) or 0):
        flags.append({"level": "blocked", "message": f"{pending.get('failed_fulltext_manual_supply', 0)} 个全文自动获取失败，需要人工在远端 Zotero/MCP 可读位置补 PDF。"})
    failed_ft = int((queue_summary.get("fulltext_requests") or {}).get("failed_or_deferred", 0) or 0)
    if failed_ft:
        flags.append({"level": "blocked", "message": f"有 {failed_ft} 个全文获取失败/需人工补充；请查看 fulltext_request_register.csv 的 failure_reason 和 manual_supply_instruction。"})
    if a_review.get("needs_fulltext_or_pdf", 0):
        flags.append({"level": "review", "message": f"A 文献分析中有 {a_review['needs_fulltext_or_pdf']} 个全文/PDF 需求。"})
    if a_review.get("needs_supplement", 0):
        flags.append({"level": "review", "message": f"A 文献分析中有 {a_review['needs_supplement']} 个补文献需求。"})
    if b_review.get("needs_attention_paragraphs", 0):
        flags.append({"level": "review", "message": f"B 段落大纲中有 {b_review['needs_attention_paragraphs']} 个段落仍需证据处理。"})
    online_refs = (c_review.get("draft_citations") or {}).get("online_supp_refs", 0)
    if online_refs:
        flags.append({"level": "blocked", "message": f"C 初稿仍含 {online_refs} 个 ONLINE_SUPP 引用，需要本地 MCP/Zotero 闭环。"})
    if c_review.get("blocked_paragraphs", 0):
        flags.append({"level": "blocked", "message": f"{c_review['blocked_paragraphs']} 个段落文件处于 pause/blocked 状态。"})
    if c_review.get("unresolved_marker_count", 0):
        flags.append({"level": "review", "message": f"C 输出中解析到 {c_review['unresolved_marker_count']} 个 TODO/待核查/需本地 等未闭环标记。"})
    if output_status.get("09_section_draft") == "done" and (c_review.get("draft_citations") or {}).get("total_unique", 0) == 0:
        flags.append({"level": "blocked", "message": "C 初稿已标记 done，但没有解析到 [REXXX] / [SUPP:*] 引用。"})
    if local_todo.get("open", 0):
        flags.append({"level": "blocked", "message": f"LOCAL_AI_TODO.md 中还有 {local_todo['open']} 个待办。"})
    if checklist.get("open", 0) and output_status.get("09_section_draft") == "done":
        flags.append({"level": "review", "message": f"人工审查 checklist 还有 {checklist['open']} 项未勾选。"})
    return flags


def _stage4_dashboard_next_actions(
    output_status: dict[str, str],
    queue_summary: dict[str, Any],
    a_review: dict[str, Any],
    b_review: dict[str, Any],
    c_review: dict[str, Any],
    checklist: dict[str, Any],
    local_todo: dict[str, Any],
) -> list[str]:
    actions: list[str] = []
    pending = queue_summary.get("pending_work") or {}
    if output_status.get("07_section_literature_analysis") != "done":
        actions.append("完成或写回 A 文献分析，并刷新本节进度。")
    if output_status.get("08_paragraph_outline") != "done":
        actions.append("基于 A 输出生成 B 段落大纲，明确每段 supporting_refs 和 evidence_sufficiency。")
    if int(pending.get("pending_online_local_todos", 0) or 0) or local_todo.get("open", 0):
        actions.append("先处理 LOCAL_AI_TODO / online_todo_register 中的线上待本地事项。")
    if int(pending.get("failed_fulltext_manual_supply", pending.get("failed_fulltext_requests", 0)) or 0):
        actions.append("处理全文获取失败项：按 fulltext_request_register.csv 的 manual_supply_instruction 人工补充远端 Zotero/PDF，然后标记 used_in_current_draft。")
    if int(pending.get("pending_fulltext_requests", 0) or 0) or a_review.get("needs_fulltext_or_pdf", 0):
        actions.append("执行或核销全文/PDF 请求；ScienceDirect 先走 MCP/API，实际读到后标记 used_in_current_draft。")
    if int(pending.get("proposed_supplements", 0) or 0) or a_review.get("needs_supplement", 0):
        actions.append("对补文献候选做 adopt/reject/defer 判断，采用的候选进入 Zotero 同步队列。")
    if b_review.get("needs_attention_paragraphs", 0) or c_review.get("blocked_paragraphs", 0):
        actions.append("回到段落级证据检查，解除 weak/pause/blocked 段落后再写 C。")
    if output_status.get("09_section_draft") != "done":
        actions.append("逐段写入 Pxx.md，合并为 09_section_draft.md。")
    if output_status.get("09_completion_report") != "done":
        actions.append("补 09_section_completion_report.md，列出每段文献、待核查事实、全文请求和 Zotero 写回计划。")
    if output_status.get("09_section_draft") == "done" and checklist.get("open", 0):
        actions.append("按 human_review_checklist.md 完成人工终审并勾选。")
    if not actions:
        actions.append("本节 dashboard 已无解析出的阻塞项，可进入人工终审归档或下一节。")
    return actions[:6]


def _merge_paragraph_dashboard_rows(outline_rows: list[dict[str, Any]], draft_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {}
    for row in outline_rows:
        pid = clean_text(row.get("paragraph_id", "")).upper()
        if not pid:
            continue
        merged[pid] = {
            "paragraph_id": pid,
            "title": row.get("title", ""),
            "ref_count": row.get("ref_count", 0),
            "status": row.get("status", "planned"),
            "flags": row.get("action_before_writing", ""),
            "file": "",
        }
    for row in draft_rows:
        pid = clean_text(row.get("paragraph_id", "")).upper()
        if not pid:
            continue
        base = merged.setdefault(pid, {"paragraph_id": pid, "title": "", "ref_count": 0, "status": "", "flags": "", "file": ""})
        base["title"] = row.get("title") or base.get("title", "")
        base["ref_count"] = max(int(base.get("ref_count") or 0), int(row.get("ref_count") or 0))
        base["status"] = row.get("status") or base.get("status", "")
        base["flags"] = row.get("flags") or base.get("flags", "")
        base["file"] = row.get("file") or base.get("file", "")
    return [merged[key] for key in sorted(merged, key=_paragraph_sort_key)]


def _paragraph_sort_key(pid: str) -> tuple[int, str]:
    match = re.search(r"\d+", pid)
    return (int(match.group(0)) if match else 9999, pid)


def _is_real_paragraph_id(pid: str) -> bool:
    return bool(re.fullmatch(r"P\d{1,3}", clean_text(pid).upper()))


def _dashboard_cell(value: Any, max_len: int = 120) -> str:
    text = clean_text(value).replace("|", " / ")
    if len(text) > max_len:
        text = text[: max_len - 3].rstrip() + "..."
    return text


def _library_ops_root_for_status() -> Path:
    return Path(os.environ.get("REVIEWFLOW_PLAN_QUEUE_DIR") or "runs/library_ops_queue").expanduser().resolve()


def _library_ops_status_payload(plan_id: Any) -> dict[str, Any]:
    """Return library-ops status JSON for dashboard diagnostics, if present."""
    pid = clean_text(plan_id)
    if not pid:
        return {}
    root = _library_ops_root_for_status()
    candidates = [
        root / "processed" / f"{pid}.json.status.json",
        root / "failed" / f"{pid}.json.status.json",
        root / "in_progress" / f"{pid}.json.status.json",
        root / "plans" / f"{pid}.json.status.json",
    ]
    for path in candidates:
        if path.exists():
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                return {}
            return payload if isinstance(payload, dict) else {}
    return {}


def _library_ops_execution_report(plan_id: Any) -> dict[str, Any]:
    """Return library-ops execution report/error JSON for dashboard diagnostics."""
    pid = clean_text(plan_id)
    if not pid:
        return {}
    root = _library_ops_root_for_status()
    candidates = [
        root / "executions" / pid / "execution_report.json",
        root / "executions" / pid / "execution_error.json",
        root / "executions" / f"{pid}.json" / "execution_report.json",
        root / "executions" / f"{pid}.json" / "execution_error.json",
    ]
    for path in candidates:
        if path.exists():
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                return {}
            return payload if isinstance(payload, dict) else {}
    return {}


def _normalize_stage4_match_value(value: Any) -> str:
    text = clean_text(value).lower()
    text = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", text)
    return re.sub(r"\s+", " ", text).strip()


def _writeback_target_fields(obj: dict[str, Any]) -> dict[str, str]:
    target = obj.get("target")
    target_obj = target if isinstance(target, dict) else {}
    return {
        "doi": clean_text(obj.get("doi") or target_obj.get("doi") or ""),
        "zotero_key": clean_text(obj.get("zotero_key") or target_obj.get("zotero_key") or ""),
        "title": clean_text(obj.get("title") or target_obj.get("title") or ""),
    }


def _writeback_matches_register_row(obj: dict[str, Any], row: dict[str, str]) -> bool:
    fields = _writeback_target_fields(obj)
    obj_doi = _normalize_stage4_match_value(fields.get("doi", ""))
    row_doi = _normalize_stage4_match_value(row.get("doi") or row.get("ref_or_doi") or row.get("target_ref_or_doi") or "")
    if obj_doi and row_doi and obj_doi == row_doi:
        return True
    obj_key = _normalize_stage4_match_value(fields.get("zotero_key", ""))
    row_key = _normalize_stage4_match_value(row.get("zotero_key", ""))
    if obj_key and row_key and obj_key == row_key:
        return True
    obj_title = _normalize_stage4_match_value(fields.get("title", ""))
    row_title = _normalize_stage4_match_value(row.get("title", ""))
    return bool(obj_title and row_title and obj_title == row_title)


def _writeback_library_ops_ids(obj: dict[str, Any]) -> list[str]:
    ids: list[str] = []
    for key in (
        "library_ops_plan_id",
        "plan_id",
        "zotero_plan_id",
        "library_ops_ingest_plan_id",
        "library_ops_fulltext_plan_id",
    ):
        value = clean_text(obj.get(key))
        if value and value not in ids:
            ids.append(value)
    return ids


def _writeback_effective_status(
    obj: dict[str, Any],
    supplement_rows: list[dict[str, str]] | None = None,
    fulltext_rows: list[dict[str, str]] | None = None,
) -> str:
    """Return the effective sync status for a Stage4 Zotero writeback ledger row.

    Older online-output rows used section-local IDs such as ``ZP-2.1-OS01`` that
    never existed in ``runs/library_ops_queue``. Once a matching supplement row
    has been verified in Zotero, or a matching fulltext row has been fetched/read
    from Zotero, the writeback ledger should no longer keep a stale open TODO.
    """
    op_statuses = [_library_ops_effective_status(pid) for pid in _writeback_library_ops_ids(obj)]
    if any(status in {"synced", "applied"} for status in op_statuses):
        return "synced"

    qstatus = _queue_status(obj.get("status", ""))
    if qstatus == "resolved":
        return "synced"
    if qstatus == "rejected":
        return "failed"

    for row in supplement_rows or []:
        if _writeback_matches_register_row(obj, row) and _supplement_category(row) == "synced":
            return "synced"
    for row in fulltext_rows or []:
        if _writeback_matches_register_row(obj, row) and _fulltext_category(row) in {"fetched", "used"}:
            return "synced"

    if any(status == "failed" for status in op_statuses):
        return "failed"
    if any(status in {"queued", "in_progress", "processed_not_applied"} for status in op_statuses):
        return next(status for status in op_statuses if status in {"queued", "in_progress", "processed_not_applied"})
    return ""


def _library_ops_effective_status(plan_id: Any) -> str:
    pid = clean_text(plan_id)
    if not pid:
        return ""
    root = _library_ops_root_for_status()
    processed_status = root / "processed" / f"{pid}.json.status.json"
    if processed_status.exists():
        try:
            payload = json.loads(processed_status.read_text(encoding="utf-8"))
        except Exception:
            payload = {}
        if payload.get("status") == "processed" and payload.get("auto_apply_ok") is True:
            return "synced"
        if payload.get("status") == "processed":
            return "processed_not_applied"
    failed_status = root / "failed" / f"{pid}.json.status.json"
    if failed_status.exists():
        return "failed"
    if (root / "in_progress" / f"{pid}.json").exists():
        return "in_progress"
    if (root / "plans" / f"{pid}.json").exists():
        return "queued"
    return ""


def _queue_status(raw: Any) -> str:
    status = clean_text(raw).lower().replace(" ", "_").replace("-", "_")
    if status in OPEN_QUEUE_STATUSES or not status:
        return "open"
    # Guard against strings like fetched_needs_ai_read or manual_zotero_synced_needs_verification:
    # they contain resolved-looking tokens but still require Step 8 action.
    if any(token in status for token in [
        "needs_ai_read",
        "ai_read_required",
        "needs_verification",
        "manual_zotero_sync_needed",
        "failed_needs_manual_supply",
        "browser_login_needed",
        "waiting_for",
        "queued",
        "pending",
    ]):
        return "open"
    if status in REJECTED_QUEUE_STATUSES or any(token in status for token in ["reject", "duplicate", "defer", "failed", "error"]):
        return "rejected"
    if status in RESOLVED_QUEUE_STATUSES or any(token in status for token in ["used", "synced", "applied", "resolved", "fetched", "downloaded"]):
        return "resolved"
    return "open"


def _truthy_cell(value: Any) -> bool:
    return clean_text(value).lower() in {"1", "true", "yes", "y", "是", "已用", "used", "used_in_current_draft"}


def _supplement_category(row: dict[str, str]) -> str:
    plan_status = _library_ops_effective_status(row.get("library_ops_plan_id") or row.get("zotero_plan_id") or "")
    if plan_status in {"synced", "applied"}:
        return "synced"
    if plan_status == "failed":
        return "rejected"
    status = clean_text(row.get("status", "") or row.get("decision", "")).lower().replace(" ", "_").replace("-", "_")
    decision = clean_text(row.get("decision", "")).lower().replace(" ", "_").replace("-", "_")
    sync_status = clean_text(row.get("zotero_sync_status", "")).lower().replace(" ", "_").replace("-", "_")
    used_flag = _truthy_cell(row.get("used_in_current_draft", ""))
    combined = f"{status} {decision} {sync_status}"
    if "needs_verification" in combined or "sync_needed" in combined or "manual_zotero_sync_needed" in combined:
        return "accepted"
    if "synced" in combined or "applied" in combined:
        return "synced"
    if used_flag or "used_in_current_draft" in combined or combined.strip() == "used" or "used" in combined:
        return "used"
    if any(token in combined for token in ["reject", "duplicate", "defer", "not_needed"]):
        return "rejected"
    if any(token in combined for token in ["accepted", "accept", "accepted_for_draft", "use_now", "usable", "ingested", "fetched"]):
        return "accepted"
    return "proposed"


def _fulltext_category(row: dict[str, str]) -> str:
    plan_status = _library_ops_effective_status(row.get("library_ops_plan_id") or row.get("plan_id") or "")
    status = clean_text(row.get("status", "")).lower().replace(" ", "_").replace("-", "_")
    used_flag = _truthy_cell(row.get("used_in_current_draft", ""))
    if plan_status == "failed":
        return "failed"
    if plan_status in {"synced", "applied", "processed_not_applied"} and not used_flag:
        return "fetched"
    if used_flag or "used_in_current_draft" in status or status == "used" or "used" in status:
        return "used"
    if any(token in status for token in ["failed", "error", "reject", "defer", "not_needed"]):
        return "failed"
    if any(token in status for token in ["fetched", "downloaded", "available", "resolved"]):
        return "fetched"
    return "pending"


def _write_csv_if_missing(path: Path, headers: list[str], rows: list[dict[str, Any]] | None = None) -> None:
    if path.exists():
        return
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows or []:
            writer.writerow({h: row.get(h, "") for h in headers})


def _file_status(path: Path) -> str:
    if not path.exists():
        return "missing"
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
    except Exception:
        return "in_progress"
    if not text:
        return "missing"
    if PLACEHOLDER_MARKER in text and len(text) < 500:
        return "not_started"
    if PLACEHOLDER_MARKER in text:
        return "in_progress"
    return "done"


def _audit_status(path: Path) -> str:
    if not path.exists():
        return "missing"
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return "exists"
    if path.suffix.lower() == ".csv":
        lines = [line for line in text.splitlines() if line.strip()]
        return "empty" if len(lines) <= 1 else "has_records"
    return "exists" if len(text.strip()) > 0 else "empty"


def _json_ready_paper(p: dict[str, Any]) -> dict[str, Any]:
    return {str(k): v for k, v in p.items() if not str(k).startswith("_")}


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip().lstrip("#").strip()
        if stripped:
            return stripped
    return ""


def _write_root_index_if_possible(out_root: Path, outline: Path, library: Path, classification: Path, sheet: str | int | None, include_indirect: bool) -> None:
    try:
        build_stage4_index(outline, library, classification, out_root, sheet=sheet, include_indirect=include_indirect)
    except Exception:
        # Workspace creation must not fail because a summary index cannot be refreshed.
        pass
