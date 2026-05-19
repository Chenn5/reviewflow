from __future__ import annotations

import csv
import json
import os
import re
import shutil
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from reviewflow.connectors.zotero_fulltext import fetch_item_context, find_item_by_doi
from reviewflow.elsevier.client import ElsevierClient
from reviewflow.library_ops.queue import create_plan
from reviewflow.step10.common import clean_text, parse_outline
from reviewflow.zotero.index import zotero_index_path

from .section_pack import section_prefix, section_slug
from .stage4_introduction import (
    REVIEW_LIBRARY_HEADERS,
    TOP_REVIEW_JOURNALS,
    build_top_review_scopus_query,
    _dedupe_review_entries,
    _enrich_review_entry_metadata,
    _match_review_row,
    _md_cell,
    _metadata_from_entry,
    _normalize_doi,
    _parse_exemplar_selection_requests,
    _publisher_hint_for_exemplar,
    _review_rank_key,
    _review_row_key,
    _stage4_root_env,
    _strip_pdf_extraction_noise,
)
from .stage4_mcp_io import _allocate_stage4_global_ref_id, _stage4_target_tags
from .stage4_workspace import (
    AUDIT_TARGETS,
    OUTPUT_TARGETS,
    PLACEHOLDER_MARKER,
    PROMPT_TARGETS,
    STAGE4_WORKFLOW_STEP,
    Stage4WorkspaceResult,
    _write_audit_placeholders,
    _write_dashboard,
    _write_output_placeholders,
    _write_prompts,
    _write_zotero_writeback_template,
    refresh_stage4_progress,
)


CONCLUSION_SECTION_TYPE = "conclusion_outlook"
CONCLUSION_PREP_SUMMARY = "01_inputs/CONCLUSION_PREP_SUMMARY.json"
CONCLUSION_MERGED_BODY_MD = "01_inputs/CONCLUSION_merged_body_sections.md"
CONCLUSION_BODY_SOURCE_INDEX_CSV = "01_inputs/CONCLUSION_body_source_index.csv"
CONCLUSION_BODY_SOURCE_INDEX_JSONL = "01_inputs/CONCLUSION_body_source_index.jsonl"
CONCLUSION_EXEMPLAR_DIR = "01_inputs/CONCLUSION_exemplar_conclusions"
CONCLUSION_REVIEW_QUEUE_SUMMARY = "01_inputs/CONCLUSION_REVIEW_QUEUE_SUMMARY.json"
CONCLUSION_REVIEW_LIBRARY_CSV = "01_inputs/CONCLUSION_review_library.csv"
CONCLUSION_REVIEW_LIBRARY_JSONL = "01_inputs/CONCLUSION_review_library.jsonl"
CONCLUSION_REVIEW_LIBRARY_MD = "01_inputs/CONCLUSION_review_library.md"
CONCLUSION_EXEMPLAR_SELECTION_JSON = "01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json"
CONCLUSION_REVIEW_QUEUE_PROMPT_MARKER = "CONCLUSION_REVIEW_QUEUE_MCP_PROMPT"
CONCLUSION_REVIEW_SEARCH_PROMPT_MARKER = "CONCLUSION_REVIEW_SEARCH_PROMPT"
CONCLUSION_EXEMPLAR_RESELECT_PROMPT_MARKER = "CONCLUSION_EXEMPLAR_RESELECT_MCP_PROMPT"


@dataclass(frozen=True)
class Stage4ConclusionPrepResult:
    workspace: Path
    merged_body_file: Path
    body_source_index_csv: Path
    body_source_index_jsonl: Path
    exemplar_dir: Path
    exemplar_files: list[Path]
    body_section_count: int
    summary_file: Path


@dataclass(frozen=True)
class Stage4ConclusionReviewQueueResult:
    workspace: Path
    query: str
    review_count: int
    review_library_csv: Path
    review_library_jsonl: Path
    review_library_md: Path
    library_ops_plan_ids: list[str]
    summary_file: Path


@dataclass(frozen=True)
class Stage4ConclusionExemplarSelectionResult:
    workspace: Path
    selection_file: Path
    selected_count: int
    selected_rows: list[dict[str, str]]


def is_conclusion_manifest(manifest: dict[str, Any]) -> bool:
    section_type = clean_text(manifest.get("special_section_type") or manifest.get("section_type")).lower()
    section = clean_text(manifest.get("section")).lower()
    title = clean_text(manifest.get("section_title")).lower()
    return (
        section_type == CONCLUSION_SECTION_TYPE
        or section in {"conclusion", "outlook", "conclusion_outlook"}
        or ("conclusion" in title and "outlook" in title)
        or ("结论" in title and "展望" in title)
    )


def make_stage4_conclusion_workspace(
    outline_path: str | Path,
    outdir: str | Path,
    *,
    section: str = "conclusion",
    section_title: str = "Conclusion and outlook",
    topic: str | None = None,
    writing_language: str = "English",
    min_paragraph_refs: int = 0,
    mcp_profile: str = "local_or_public",
    target_collection: str | None = None,
) -> Stage4WorkspaceResult:
    """Create a Stage4-compatible workspace for conclusion/outlook drafting.

    Conclusion/outlook is treated as a special 07/08/09 section. Unlike normal
    body sections, it is grounded primarily in completed manuscript sections and
    exemplar conclusion/outlook structure rather than a fresh section-specific
    seed literature set.
    """
    outline_path = Path(outline_path)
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

    outline_text = outline_path.read_text(encoding="utf-8")
    topic_text = topic or _first_nonempty_line(outline_text) or "未指定综述题目"
    try:
        sections = parse_outline(outline_path)
    except Exception:
        sections = {}
    prefix = section_prefix(section)
    run_id = f"STAGE4_{section_slug(section)}_CONCLUSION_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    _write_conclusion_inputs(
        sec_dir=sec_dir,
        prefix=prefix,
        outline_text=outline_text,
        section=section,
        section_title=section_title,
        sections=sections,
    )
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
        [],
        include_indirect=True,
        writing_language=writing_language,
        min_paragraph_refs=min_paragraph_refs,
        mcp_profile=mcp_profile,
        target_collection=target_collection,
    )
    _write_conclusion_static_prompts(
        sec_dir,
        prefix,
        section,
        section_title,
        topic_text=topic_text,
        writing_language=writing_language,
    )

    manifest = {
        "workflow_step": STAGE4_WORKFLOW_STEP,
        "special_section_type": CONCLUSION_SECTION_TYPE,
        "run_id": run_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "topic": topic_text,
        "section": section,
        "section_title": section_title,
        "outline_file": str(outline_path),
        "writing_language": writing_language,
        "min_paragraph_refs": min_paragraph_refs,
        "mcp_profile": mcp_profile,
        "target_collection": target_collection or "",
        "candidate_count": 0,
        "selected_count": 0,
        "omitted_count": 0,
        "selected_refs": [],
        "selected_zotero_keys": {},
        "selected_dois": [],
        "prompts": {k: str(v) for k, v in prompt_paths.items()},
        "outputs": OUTPUT_TARGETS,
        "audit_files": AUDIT_TARGETS,
        "conclusion_prep": {
            "required_before_online_pack": True,
            "merged_body_file": CONCLUSION_MERGED_BODY_MD,
            "body_source_index_csv": CONCLUSION_BODY_SOURCE_INDEX_CSV,
            "body_source_index_jsonl": CONCLUSION_BODY_SOURCE_INDEX_JSONL,
            "review_library_csv": CONCLUSION_REVIEW_LIBRARY_CSV,
            "review_library_jsonl": CONCLUSION_REVIEW_LIBRARY_JSONL,
            "review_library_md": CONCLUSION_REVIEW_LIBRARY_MD,
            "exemplar_selection_file": CONCLUSION_EXEMPLAR_SELECTION_JSON,
            "exemplar_conclusion_dir": CONCLUSION_EXEMPLAR_DIR,
            "source_priority": [
                "10_factcheck_polish/03_outputs/revised_sections/section_polished.md",
                "10_factcheck_polish/03_outputs/fact_checks/section_factchecked_for_polish.md",
                "03_outputs/09_section_draft.md",
                "03_outputs/09_paragraphs/P*.md",
            ],
            "evidence_policy": "Conclusion/outlook must be traceable to completed body sections; new facts, new data, and new literature are local TODOs unless already grounded in the body.",
        },
    }
    manifest_file = sec_dir / "stage4_manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    _write_dashboard(sec_dir, section, section_title, topic_text, [], [], [])
    progress = refresh_stage4_progress(sec_dir)
    progress_file = sec_dir / "stage4_progress.json"
    return Stage4WorkspaceResult(
        section=section,
        section_title=section_title,
        section_dir=sec_dir,
        master_prompt_file=prompt_paths["master"],
        manifest_file=manifest_file,
        progress_file=progress_file if progress_file.exists() else sec_dir / "stage4_progress.json",
        selected_count=0,
        candidate_count=0,
        omitted_count=0,
    )


def prepare_stage4_conclusion_inputs(
    workspace: str | Path,
    *,
    body_root: str | Path | None = None,
    exemplar_dir: str | Path | None = None,
    prefer_stage5: bool = True,
    fetch_exemplar_fulltext: bool = True,
    client: Any | None = None,
) -> Stage4ConclusionPrepResult:
    """Prepare conclusion/outlook context files before online packaging."""
    ws = Path(workspace).expanduser().resolve()
    manifest = _load_manifest(ws)
    if not is_conclusion_manifest(manifest):
        raise ValueError("Conclusion preparation can only run for a Stage4 conclusion/outlook workspace.")
    root = Path(body_root).expanduser().resolve() if body_root else ws.parent
    merged_file, body_rows = _write_merged_body_sections(ws, body_root=root, prefer_stage5=prefer_stage5)
    review_rows = _read_conclusion_review_library_rows(ws)
    selected_rows = _selected_conclusion_exemplar_rows(ws, review_rows)
    exemplar_client = client
    if selected_rows and exemplar_client is None:
        try:
            exemplar_client = ElsevierClient()
        except Exception:
            exemplar_client = None
    exemplar_files = _prepare_exemplar_conclusions(
        ws,
        exemplar_dir=exemplar_dir,
        selected_rows=selected_rows,
        client=exemplar_client,
        fetch_fulltext=fetch_exemplar_fulltext,
    )
    _upsert_exemplar_todo(ws, exemplar_files)
    summary = {
        "prepared_at": datetime.now().isoformat(timespec="seconds"),
        "section": manifest.get("section") or ws.name,
        "section_title": manifest.get("section_title", ""),
        "body_root": str(root),
        "prefer_stage5": prefer_stage5,
        "body_section_count": len(body_rows),
        "body_source_index_csv": CONCLUSION_BODY_SOURCE_INDEX_CSV,
        "body_source_index_jsonl": CONCLUSION_BODY_SOURCE_INDEX_JSONL,
        "merged_body_file": CONCLUSION_MERGED_BODY_MD,
        "exemplar_dir": CONCLUSION_EXEMPLAR_DIR,
        "exemplar_count": len(exemplar_files),
        "exemplar_files": [str(path.relative_to(ws)) for path in exemplar_files],
        "review_library_csv": CONCLUSION_REVIEW_LIBRARY_CSV if (ws / CONCLUSION_REVIEW_LIBRARY_CSV).exists() else "",
        "exemplar_selection_file": CONCLUSION_EXEMPLAR_SELECTION_JSON if (ws / CONCLUSION_EXEMPLAR_SELECTION_JSON).exists() else "",
        "selected_auto_exemplar_count": len(selected_rows),
        "policy": "Use the merged body as the truth source. Summary claims must map to body content; outlook claims must map to body challenges, gaps, or limitations.",
    }
    summary_file = ws / CONCLUSION_PREP_SUMMARY
    summary_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_conclusion_action_log(
        ws,
        "conclusion_prep",
        "prepare_conclusion_online_inputs",
        target=str(root),
        reason=f"body_sections={len(body_rows)}, exemplars={len(exemplar_files)}",
        output_file_or_plan_id=str(summary_file.relative_to(ws)),
    )
    refresh_stage4_progress(ws)
    return Stage4ConclusionPrepResult(
        workspace=ws,
        merged_body_file=merged_file,
        body_source_index_csv=ws / CONCLUSION_BODY_SOURCE_INDEX_CSV,
        body_source_index_jsonl=ws / CONCLUSION_BODY_SOURCE_INDEX_JSONL,
        exemplar_dir=ws / CONCLUSION_EXEMPLAR_DIR,
        exemplar_files=exemplar_files,
        body_section_count=len(body_rows),
        summary_file=summary_file,
    )


def collect_stage4_conclusion_review_candidates(
    workspace: str | Path,
    *,
    zotero_query: str = "",
    max_reviews: int = 80,
    collection: str | None = None,
    index_path: str | Path | None = None,
) -> Stage4ConclusionReviewQueueResult:
    """Collect conclusion/outlook exemplar candidates from the existing Zotero index."""
    ws = Path(workspace).expanduser().resolve()
    manifest = _load_manifest(ws)
    if not is_conclusion_manifest(manifest):
        raise ValueError("Conclusion review collection can only run for a Stage4 conclusion/outlook workspace.")
    max_reviews = max(1, min(int(max_reviews or 80), 200))
    topic = clean_text(zotero_query or manifest.get("topic") or manifest.get("section_title") or "")
    collection_filter = collection or clean_text(manifest.get("target_collection")) or os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or ""
    rows = _collect_existing_zotero_review_rows(
        ws,
        topic=topic,
        max_reviews=max_reviews,
        collection=collection_filter,
        index_path=index_path,
    )
    csv_path, jsonl_path, md_path = _write_conclusion_review_library(ws, rows)
    summary = {
        "collected_at": datetime.now().isoformat(timespec="seconds"),
        "workspace": str(ws),
        "query": topic,
        "collection": collection_filter,
        "review_count": len(rows),
        "review_library_csv": str(csv_path.relative_to(ws)),
        "review_library_jsonl": str(jsonl_path.relative_to(ws)),
        "review_library_md": str(md_path.relative_to(ws)),
        "library_ops_plan_ids": [],
        "zotero_sync_policy": "existing_zotero_items_only; no new Zotero ingest plans were created",
        "next_app_action": "Ask local AI to select exactly two rows with stage4_select_conclusion_exemplars, then run stage4_prepare_conclusion_inputs and validate exemplar files.",
    }
    summary_file = ws / CONCLUSION_REVIEW_QUEUE_SUMMARY
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_conclusion_action_log(ws, "conclusion_review_collect", "collect_existing_zotero_review_candidates", target=topic, reason=f"reviews={len(rows)}", output_file_or_plan_id=str(summary_file.relative_to(ws)))
    refresh_stage4_progress(ws)
    return Stage4ConclusionReviewQueueResult(
        workspace=ws,
        query=topic,
        review_count=len(rows),
        review_library_csv=csv_path,
        review_library_jsonl=jsonl_path,
        review_library_md=md_path,
        library_ops_plan_ids=[],
        summary_file=summary_file,
    )


def queue_stage4_conclusion_reviews(
    workspace: str | Path,
    *,
    scopus_query: str = "",
    max_reviews: int = 80,
    target_collection: str | None = None,
    client: Any | None = None,
) -> Stage4ConclusionReviewQueueResult:
    """Search top review literature and queue Zotero/library-ops plans for conclusion exemplars."""
    ws = Path(workspace).expanduser().resolve()
    manifest = _load_manifest(ws)
    if not is_conclusion_manifest(manifest):
        raise ValueError("Conclusion review queueing can only run for a Stage4 conclusion/outlook workspace.")
    max_reviews = max(1, min(int(max_reviews or 80), 100))
    topic = clean_text(manifest.get("topic") or manifest.get("section_title") or "")
    query = scopus_query.strip() or build_top_review_scopus_query(topic)
    client = client or ElsevierClient()
    raw = client.scopus_search(query, count=max_reviews)
    entries = _dedupe_review_entries(raw.get("entries", []))
    ranked = sorted(entries, key=lambda item: _review_rank_key(item, topic))
    selected_entries = [_enrich_review_entry_metadata(client, entry) for entry in ranked[:max_reviews]]

    rows: list[dict[str, str]] = []
    plan_ids: list[str] = []
    section = clean_text(manifest.get("section") or ws.name)
    section_title = clean_text(manifest.get("section_title") or "Conclusion and outlook")
    collection = target_collection or clean_text(manifest.get("target_collection")) or os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or ""
    for entry in selected_entries:
        row, plan_id = _adopt_review_entry_for_conclusion(
            ws,
            manifest,
            entry,
            section=section,
            section_title=section_title,
            query=query,
            target_collection=collection,
        )
        rows.append(row)
        if plan_id:
            plan_ids.append(plan_id)

    csv_path, jsonl_path, md_path = _write_conclusion_review_library(ws, rows)
    summary = {
        "queued_at": datetime.now().isoformat(timespec="seconds"),
        "workspace": str(ws),
        "query": query,
        "review_count": len(rows),
        "review_library_csv": str(csv_path.relative_to(ws)),
        "review_library_jsonl": str(jsonl_path.relative_to(ws)),
        "review_library_md": str(md_path.relative_to(ws)),
        "library_ops_plan_ids": plan_ids,
        "zotero_sync_policy": "queued_for_library_ops_watcher_only; AI must not execute or directly write Zotero",
        "next_app_action": "Let library-ops watcher auto-apply queued plans, then run stage4_prepare_conclusion_inputs and validate selected conclusion/outlook exemplars.",
    }
    summary_file = ws / CONCLUSION_REVIEW_QUEUE_SUMMARY
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_conclusion_action_log(ws, "conclusion_review_queue", "queue_conclusion_review_sync_plans", target=query, reason=f"reviews={len(rows)}", output_file_or_plan_id=str(summary_file.relative_to(ws)))
    refresh_stage4_progress(ws)
    return Stage4ConclusionReviewQueueResult(
        workspace=ws,
        query=query,
        review_count=len(rows),
        review_library_csv=csv_path,
        review_library_jsonl=jsonl_path,
        review_library_md=md_path,
        library_ops_plan_ids=plan_ids,
        summary_file=summary_file,
    )


def select_stage4_conclusion_exemplars(
    workspace: str | Path,
    *,
    selections_json: str = "",
    dois_csv: str = "",
    rationale: str = "",
    selector: str = "AI",
) -> Stage4ConclusionExemplarSelectionResult:
    """Record the two review articles AI selected as conclusion/outlook exemplars."""
    ws = Path(workspace).expanduser().resolve()
    manifest = _load_manifest(ws)
    if not is_conclusion_manifest(manifest):
        raise ValueError("Conclusion exemplar selection can only run for a Stage4 conclusion/outlook workspace.")
    rows = _read_conclusion_review_library_rows(ws)
    if not rows:
        raise ValueError("No conclusion review library found. Run stage4_collect_conclusion_reviews first.")

    requested = _parse_exemplar_selection_requests(selections_json=selections_json, dois_csv=dois_csv)
    selected: list[dict[str, str]] = []
    seen: set[str] = set()
    for req in requested:
        row = _match_review_row(rows, req)
        if not row:
            raise ValueError(f"Selected exemplar not found in CONCLUSION_review_library: {req}")
        key = _review_row_key(row)
        if key in seen:
            continue
        merged = dict(row)
        if clean_text(req.get("reason")):
            merged["exemplar_selection_reason"] = clean_text(req.get("reason"))
        if clean_text(req.get("narrative_function")):
            merged["exemplar_narrative_function"] = clean_text(req.get("narrative_function"))
        selected.append(merged)
        seen.add(key)
        if len(selected) == 2:
            break
    if len(selected) != 2:
        raise ValueError("Exactly two conclusion/outlook exemplar reviews must be selected.")

    payload = {
        "selected_at": datetime.now().isoformat(timespec="seconds"),
        "selector": clean_text(selector) or "AI",
        "workspace": str(ws),
        "section": clean_text(manifest.get("section") or ws.name),
        "rationale": clean_text(rationale),
        "selection_policy": "AI selected exactly two top-review articles whose ending sections best model conclusion/outlook structure; local AI or app prepares and validates their conclusion/outlook sections before online packaging.",
        "selected_exemplars": [
            {
                "rank": i,
                "ref_id": row.get("ref_id", ""),
                "doi": row.get("doi", ""),
                "title": row.get("title", ""),
                "publication": row.get("publication", ""),
                "year": row.get("year", ""),
                "library_ops_plan_id": row.get("library_ops_plan_id", ""),
                "reason": row.get("exemplar_selection_reason", ""),
                "narrative_function": row.get("exemplar_narrative_function", ""),
            }
            for i, row in enumerate(selected, start=1)
        ],
    }
    out = ws / CONCLUSION_EXEMPLAR_SELECTION_JSON
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_conclusion_action_log(ws, "conclusion_exemplar_selection", "select_conclusion_exemplars", target=", ".join(row.get("ref_id", "") for row in selected), reason=clean_text(rationale), output_file_or_plan_id=str(out.relative_to(ws)))
    refresh_stage4_progress(ws)
    return Stage4ConclusionExemplarSelectionResult(workspace=ws, selection_file=out, selected_count=len(selected), selected_rows=selected)


def build_conclusion_online_roundtrip_prompt(manifest: dict[str, Any], *, phase: str) -> str:
    section = clean_text(manifest.get("section") or "conclusion")
    title = clean_text(manifest.get("section_title") or "Conclusion and outlook")
    language = clean_text(manifest.get("writing_language") or "English")
    return f"""# ReviewFlow online AI round-trip prompt — Conclusion/outlook special section

你正在处理 ReviewFlow Stage4 的**结论与展望特殊章节**。它在底层仍使用 07/08/09 输出文件，但证据来源不是重新分章节筛文献，而是已完成正文与范文结论结构。

## 0. 当前任务模式

- section: `{section} {title}`
- special_section_type: `conclusion_outlook`
- phase: `{phase}`
- writing language: `{language}`
- 你不能调用 MCP / Zotero / 本地文件工具，只能使用上传包中的 `section_context/` 材料。
- 不要新增未在正文中出现的新事实、实验数据、工业标准、政策目标或未经正文铺垫的未来方向。
- 范文文件只作为**结构、语气、段落功能和抽象层次**参考；绝不能把范文中的事实、材料体系、数据或结论当作当前综述证据。
- 若 phase 为 `AB`，你只做 A/B：结论材料分析与段落蓝图。不要撰写正式结论段落，不要伪装完成 Step 9。

## 1. 必读输入文件

请先读取：

1. `section_context/01_inputs/CONCLUSION_merged_body_sections.md`：结论与展望的唯一事实母体，按 section 合并已完成正文；优先包含 Step10 精修稿或事实核查稿。
2. `section_context/01_inputs/CONCLUSION_body_source_index.csv` 或 `.jsonl`：每个正文来源的 section、标题、文件来源和状态。
3. `section_context/01_inputs/CONCLUSION_PREP_SUMMARY.json`：确认正文与范文材料准备状态。
4. `section_context/01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json`：确认范文来源、选择理由和 narrative function。
5. `section_context/01_inputs/CONCLUSION_exemplar_conclusions/`：用户提供或本地流程准备好的高质量范文结论/展望部分。若目录只有 README、文件包含 `NEEDS_MANUAL_EXEMPLAR_CONCLUSION` / TODO、或片段明显过短，不得假装已分析范文；必须登记到 `LOCAL_AI_TODO.md`。
   - 范文截取/清洗已由本地流程完成；线上 AB 阶段不要重新从 PDF 截取范文，不要改写范文原文，也不要把范文内容扩写成“看似原文”的段落。
   - 如果范文文件标注 `extracted_from_mineru_markdown`，说明它来自本地 MinerU 转 Markdown 后的结尾部分抽取；你只需要基于该文件做结构解构。
6. `section_context/01_inputs/*outline_context.md`：删除旧结论后的完整大纲和已解析 body sections。
7. `section_context/03_outputs/07_section_literature_analysis.md`、`08_paragraph_outline.md`：如果已有 A/B 输出，继续完善，不要无故重写已完成且合理的结构。

## 2. AB contract：对齐 guidance Step 18 的结论写作流程

phase `{phase}` 若包含 A/B，你必须严格执行 guidance Step 18 的“结构解构与写作蓝图”逻辑，但输出到 ReviewFlow 的 A/B 文件中：

1. 先做范文结构解构，禁止简单摘要范文内容。每篇范文至少分析：
   - `functional_modules`: retrospective_summary / transition / outlook / closing_synthesis 等功能模块；
   - `physical_paragraph_count`: 每个模块对应的物理段落数量；
   - `outlook_internal_organization`: 展望模块内部如何分点、并列、递进或收束；
   - `abstraction_level`: 范文如何避免具体文献和数据罗列，保持概念层、方法论层或领域层表达；
   - `future_language`: could be explored / may provide / remains to be investigated / future studies could focus on 等建议性表达，以及是否避免 must / should / need to 这类强制口吻；
   - `specificity_control`: 总结段是否可概括性提及性能或现象，展望段是否避免具体实验数据；
   - `voice_and_tone`: 第一/第三人称、总结与展望的语气差异；
   - `transition_strategy`: 从总结过渡到挑战、再过渡到未来方向的关键转折方式。
2. 再做当前综述的正文事实归纳。`CONCLUSION_merged_body_sections.md` 是唯一事实母体：
   - 按正文 section 提炼当前综述已经支持的核心总结，不要从范文或常识补事实；
   - 把分散技术点整合为更高层次科学概念，不要写成正文式文献综述或 RE-by-RE 罗列；
   - 每个未来展望方向必须能映射到正文中出现过的 challenge / limitation / unresolved question / method boundary。
3. 最后生成模块化结论/展望大纲：
   - 严格对齐范文提炼出的功能模块，而不是照搬范文事实；
   - 提升概括层次，避免具体材料、具体数据、具体性能参数堆砌；
   - 明确哪里可以使用概括性数据，数据必须来自正文；展望段默认不得使用具体实验数据；
   - 章节号继承正文最后一章编号，每个末级段落必须标注所属模块、核心论点、论证逻辑链、前瞻性表达指令、内容要点、建议句式与段落长度。

## 3. A 输出：`03_outputs/07_section_literature_analysis.md`

这里的 A 不是普通文献分析，而是**结论材料分析**。必须包含以下小节：

1. `Input QA`
   - merged body 是否有真实正文；
   - source index 中纳入了哪些 section、source_type 与 char_count；
   - 范文文件是否可用，是否存在 TODO / NEEDS_MANUAL_EXEMPLAR_CONCLUSION / 过短片段。
2. `Exemplar Blueprint Table`
   - 每篇范文一行或多行，列出功能模块、段落数量、抽象层次、前瞻性语言、具体性控制、转折方式、可借鉴写法。
   - 明确写一句：范文只用于结构和语气，不能作为当前综述事实证据。
3. `Body-Supported Core Conclusions Table`
   - 按正文 section 提炼当前综述可支持的高层结论；
   - 每条都标注 body_basis，即来自哪个 section 或正文关键句群。
4. `Summary-to-Outlook Bridge`
   - 把“已完成正文支持的总结”转化为“仍需解决的问题/局限/边界”，再转化为“可写入结论的未来方向”。
5. `Outlook Basis Matrix`
   - 每个展望方向必须列出：outlook_claim, body_challenge_or_limitation, supporting_body_section, allowed_specificity, suggested_future_language, risk_level。
6. `Forbidden Claims / Risk Register`
   - 列出正文没有铺垫、范文中出现但不能搬入当前综述、或需要本地人工确认的方向。

## 4. B 输出：`03_outputs/08_paragraph_outline.md`

生成模块化段落大纲，而不是正式正文。每个段落必须包含：

- `paragraph_id`
- `heading_or_role`
- `module`: retrospective_summary / transition / outlook / closing_synthesis
- `core_claim`
- `body_basis`: 对应正文 section、正文关键句群或 source index 条目
- `reasoning_chain`: 从正文事实到结论/展望的逻辑链
- `abstraction_level`: conceptual / methodological / field-level
- `allowed_specificity`: 可否概括提及数据；如果可以，数据必须来自正文
- `future_tense_instruction`: 仅对展望段使用 could / may / remains to be investigated / future studies could focus on 等建议性表达
- `exemplar_blueprint_used`: 使用了哪篇范文的哪类结构技巧
- `forbidden_content`: 不允许加入的新事实、新数据、新文献、未铺垫方向或范文事实
- `step8_traceability_requirement`: Step 8/事实核查时必须验证的正文依据

AB 阶段不要在 `09_paragraphs/P*.md` 或 `09_section_draft.md` 写正式结论段落；如模板必须保留，可只写 `C0 brief / not started because phase=AB`。

## 5. Step 8 / Step 9 边界

- Step 8 不是补文献主线，而是**正文溯源闭环**：每个总结句必须能映射到正文；每个展望句必须能映射到正文中的挑战、局限或未解问题。
- Step 9 才写正式结论段落。写作时避免正文式文献综述、避免具体文献罗列、避免在展望段使用具体实验数据。
- 结论/展望通常不需要新增 `[ONLINE_SUPP:*]`。如你确实认为需要新增文献，只能登记为本地 TODO，不得在结论草稿中当作已闭环证据使用。
- `05_audit/evidence_gap_register.csv`：记录正文依据不足或展望无铺垫的段落。
- `05_audit/online_todo_register.csv` 和 `05_audit/LOCAL_AI_TODO.md`：记录缺范文、缺正文、需要人工确认的结论范围。

## 6. 输出包要求

请把结果写入 `OUTPUT_PACKAGE_TEMPLATE/`：

```text
03_outputs/07_section_literature_analysis.md
03_outputs/08_paragraph_outline.md
03_outputs/09_paragraphs/P01.md
03_outputs/09_section_draft.md
03_outputs/09_section_completion_report.md
05_audit/evidence_gap_register.csv
05_audit/online_todo_register.csv
05_audit/LOCAL_AI_TODO.md
ONLINE_AI_OUTPUT_MANIFEST.json
```

如果 phase 为 AB，`09_*` 不写正式段落，只写 C0 brief 或保持模板占位；如果 phase 为 C/PARAGRAPH，必须先确认对应段落正文依据已经闭环。
"""


def build_conclusion_review_prep_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str = "English",
    max_reviews: int = 80,
) -> str:
    return f"""# ReviewFlow local AI prompt — Conclusion/outlook existing Zotero review selection and material preparation

你正在为 ReviewFlow Stage4 的**结论与展望特殊章节**准备范文来源。用户明确要求：**只从现有 Zotero 文献库里的综述文献中选取**，不要为了范文重新检索 Scopus，不要新增 Zotero 条目，不要生成 ingest_candidate/library-ops 同步计划。

你的任务是：基于论文主题、完整大纲、已完成正文合并稿，从本地 Zotero metadata index 中收集已有 review 候选；从候选中挑出**正好两篇**最适合作为结论/展望写作范文的综述，写入范文选择文件；然后在同一轮尽可能直接准备并校验结论材料。只有当 MCP 或本地文件访问不可用时，才把 `准备结论材料` 交回 app 按钮。

## 0. 当前上下文

- section: `{section} {section_title}`
- topic hint: `{topic}`
- writing language: `{writing_language}`
- target review count: no more than `{max_reviews}` existing Zotero records.

## 1. 必读材料

如果你能调用 ReviewFlow MCP，请先调用：

```text
stage4_get_workspace(section="{section}")
stage4_read_context(section="{section}", max_chars=70000)
```

如果你不能调用 ReviewFlow MCP，只能访问本地目录，请读取当前结论 workspace 中这些文件，并在最后停在 `NEEDS_MCP_OR_APP_ACTION`，不要假装已经读取 Zotero：

```text
stage4_manifest.json
01_inputs/*_outline_context.md
01_inputs/CONCLUSION_merged_body_sections.md  # 若已经存在
01_inputs/CONCLUSION_body_source_index.csv    # 若已经存在
```

## 2. AI 候选收集目标

请从现有 Zotero 文献库中收集**与本综述主题相关且结论/展望写法值得模仿的综述文献**。候选应优先覆盖：

1. 已在 Zotero 中存在、且 metadata/tag/title/abstract 显示为 review / survey / perspective / 综述 的条目；
2. 主题和正文主线高度相关的领域综述；
3. 结尾部分可能包含清晰的 summary-to-outlook 转折；
4. 明确讨论 limitations / challenges / future perspectives / outlook 的综述；
5. 能提供“总结已知 → 提炼瓶颈 → 展望未来方向 → 收束领域意义”的结构范式。

不要只按期刊名或年份机械选择范文；最终两篇应在结论结构上互补。

## 4. 执行流程

请先从大纲和合并正文中提取 5-12 个核心概念，作为 Zotero 候选排序/筛选的主题提示，分成：

- 必须出现的主题轴；
- 可选同义词/近义词；
- 需要排除或弱化的过窄分支。

然后调用候选收集工具：

```text
stage4_collect_conclusion_reviews(
  section="{section}",
  zotero_query="<5-12 个核心概念组成的主题提示；不是 Scopus query>",
  max_reviews={max_reviews},
  collection="<如 workspace/manifest 中有 target_collection，则使用它；否则留空>"
)
```

该工具只允许读取现有 Zotero metadata index，并生成/刷新：

- `01_inputs/CONCLUSION_review_library.*`
- `01_inputs/CONCLUSION_REVIEW_QUEUE_SUMMARY.json`

它不应该生成任何 `ingest_candidate` 计划；`library_ops_plan_ids` 应为空。

收集完成后，读取或检查 `CONCLUSION_review_library.*`，从中选择**正好两篇**最适合作为结论/展望范文的综述。然后调用范文选择工具，写入 `01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json`：

```text
stage4_select_conclusion_exemplars(
  section="{section}",
  selections_json="[{{\\"doi\\":\\"...\\",\\"ref_id\\":\\"RE...\\",\\"reason\\":\\"...\\",\\"narrative_function\\":\\"...\\"}}, {{...}}]",
  rationale="<为什么这两篇最适合作为结论/展望范文>"
)
```

选择完成后，如果你能调用 ReviewFlow MCP，请**继续**调用：

```text
stage4_prepare_conclusion_inputs(
  section="{section}",
  fetch_exemplar_fulltext=true,
  prefer_stage5=true
)
```

该步骤会按 `CONCLUSION_EXEMPLAR_SELECTION.json` 中的两篇文献，从现有 Zotero PDF/全文中抽取其 Conclusion/Outlook/Perspectives 部分，并生成正文合并文件。不要停在“已选择范文”；必须继续检查准备结果。

**强制范文抽取路线：若范文来源是 Zotero 本地 PDF，必须先使用本地 `mineru-markdown` skill 将 PDF 转为 Markdown，再从 MinerU Markdown 中截取结尾章节。直接 Zotero PDF text / pypdf 文本只能用于定位 PDF、判断标题、或在 MinerU 不可用时登记 TODO；不得把直接 PDF text 抽取结果标记为最终成功范文。**

准备完成后，必须校验：

- `01_inputs/CONCLUSION_PREP_SUMMARY.json` 已生成；
- `01_inputs/CONCLUSION_merged_body_sections.md` 和 `01_inputs/CONCLUSION_body_source_index.csv` 已生成；
- `01_inputs/CONCLUSION_exemplar_conclusions/` 中有两篇 `EXEMPLAR_*_conclusion.md`；
- 范文文件不含 `NEEDS_MANUAL_EXEMPLAR_CONCLUSION`、`Fulltext fetch plan queued`、`wait for the library-ops watcher` 等未完成标记；
- 每个范文文件应有明确结尾标题或功能段落，如 `Conclusion`、`Outlook`、`Future perspectives`、`Perspective`、`Concluding Remarks and Perspective`，且不是只截到一小段 metadata/abstract。

如果自动截取失败或过短，但本地 Zotero PDF/全文可读，优先从**MinerU 转出的 Markdown**中修复同名范文文件，只能抽取该范文综述的结尾/展望段作为结构范例；不要新增 Zotero 条目，不要新增同步计划，不要把范文中的事实当作当前综述证据。修复后同步更新 `05_audit/online_todo_register.csv` 中对应 exemplar todo 为 resolved，并刷新/检查队列状态。

MinerU 抽取要求：定位本地 PDF 文件路径后，调用本地 `mineru-markdown` skill 将 PDF 转成 Markdown，再从 MinerU 生成的 Markdown 中**只抽取** `Conclusion` / `Conclusions and outlook` / `Summary and Perspective` / `Outlook` / `Future perspectives` / `Concluding remarks` 等结尾部分。不要把整篇 PDF 或范文事实上传给线上写作模型；进入 `CONCLUSION_exemplar_conclusions/` 的只能是清洗后的结尾结构样例。MinerU 抽取后仍必须做 QA：删除 PDF 页眉页脚、图注、参考文献、摘要 metadata；若结尾部分不完整或过短，保留 `NEEDS_MANUAL_EXEMPLAR_CONCLUSION` 或 TODO，不得伪装成功。

如果你不能调用 `stage4_prepare_conclusion_inputs`，或不能读取/写入范文文件，则真实报告 `PREPARED_MATERIALS_RESULT: not_available`，下一步交给 app 点击 `准备结论材料`。

不要直接写 `zotero.sqlite`，不要手动改 Zotero 数据库。RE 编号只能由 ReviewFlow 工具分配，不能由你在文本里臆造。

## 5. 范文选择标准

选择两篇时优先考虑：

- 一篇适合学习“总结核心发现/共识 → 抽象成领域原则”的结尾结构；
- 另一篇适合学习“挑战/局限 → future perspectives/outlook → closing synthesis”的展望结构；
- 结尾不是简单复述摘要，而是有明确层级、过渡、限制条件和未来路线；
- 不能把范文里的新事实当作当前综述证据，只能学习结构和语气。

## 6. 完成后核验

完成 MCP 调用后，请检查返回结果和可读文件路径，至少确认：

- `review_count` 大于 0；
- `review_library_csv` 存在；
- `library_ops_plan_ids` 为空或不存在新增计划；
- `CONCLUSION_REVIEW_QUEUE_SUMMARY.json` 已生成；
- `CONCLUSION_EXEMPLAR_SELECTION.json` 已生成，且包含正好 2 篇 selected_exemplars；
- 若 MCP/本地文件可用，`CONCLUSION_PREP_SUMMARY.json` 已生成；
- 若 MCP/本地文件可用，两个 `EXEMPLAR_*_conclusion.md` 均可用且无 `NEEDS_MANUAL_EXEMPLAR_CONCLUSION`；
- Zotero 来源状态应为 `existing_zotero_item`，不要声称新同步。

## 7. 输出格式

请严格按以下格式输出：

```text
ZOTERO_TOPIC_QUERY:
<最终用于 stage4_collect_conclusion_reviews 的主题提示词>

QUERY_RATIONALE:
- 为什么选择这些主题词来筛现有 Zotero review
- 为什么排除或弱化某些过窄词
- 预期覆盖哪些结论/展望叙事功能

MCP_EXECUTION_RESULT:
- stage4_collect_conclusion_reviews: success/failed/not_available
- review_count:
- review_library_csv:
- library_ops_plan_ids:
- queue_summary_file:

EXEMPLAR_SELECTION:
- stage4_select_conclusion_exemplars: success/failed/not_available
- selection_file:
- selected_exemplars:
  - RE/DOI/title/reason/narrative_function
  - RE/DOI/title/reason/narrative_function

PREPARED_MATERIALS_RESULT:
- stage4_prepare_conclusion_inputs: success/failed/not_available
- prep_summary_file:
- merged_body_file:
- exemplar_dir:
- exemplar_file_qa:
  - file/status/heading_or_marker/char_count/action_taken
  - file/status/heading_or_marker/char_count/action_taken

ZOTERO_SYNC_RESULT:
- status: existing_zotero_items_only / failed / not_available
- blockers:

NEXT_APP_ACTION:
- 若候选收集、范文选择和材料准备均成功：直接点击 `线上输入包`
- 若只完成候选收集和范文选择、但材料准备不可用：回到 app 点击 `准备结论材料`
- 若 MCP 不可用：先在 app 同步/重建 Zotero 文献库索引，再让本地 AI/MCP 执行 `stage4_collect_conclusion_reviews`
- `准备结论材料` 完成并确认范文文件可用后再点 `线上输入包`
```

## 8. 重要边界

- 你负责从现有 Zotero review 候选中选择两篇最相关的结论/展望范文来源；不要手动分配 `RE***`。
- 不要重新检索 Scopus，不要调用 `stage4_queue_conclusion_reviews`，不要调用 `scopus_search` / `sciencedirect_search` / `find_supplemental_papers`。
- 不要直接改 Zotero，不要写 `zotero.sqlite`。
- 不要把 DOI 或临时序号当成正式引用编号。
- 不要执行 Zotero apply，不要调用 `execute_library_ops_plan`，不要绕过 watcher。
- 不要生成正式结论/展望正文或线上输入包；允许在本地材料准备阶段从**现有 Zotero PDF/全文**中抽取或修复两篇范文综述的结尾/展望段，目的仅限结构和语气范例。
- 如果工具返回失败，报告真实失败原因，不要伪造文件或同步状态。
"""


def build_conclusion_review_search_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str = "English",
    max_reviews: int = 80,
) -> str:
    return build_conclusion_review_prep_prompt(
        section=section,
        section_title=section_title,
        topic=topic,
        writing_language=writing_language,
        max_reviews=max_reviews,
    )


def build_conclusion_exemplar_reselect_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str,
) -> str:
    topic_text = clean_text(topic) or clean_text(section_title) or "the review topic"
    return f"""# ReviewFlow Conclusion/Outlook Exemplar Reselect Prompt

你正在处理 ReviewFlow Stage4 的结论与展望特殊章节。

- section: `{section}`
- section title: `{section_title}`
- writing language: `{writing_language}`
- review topic: `{topic_text}`
- execution route: `local_mcp`

## 核心任务

只从当前工作区已经存在的 `01_inputs/CONCLUSION_review_library.*` 中，重新选择**正好两篇**最适合作为结论/展望写作蓝图的顶刊综述，写入 `01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json`，并尽可能在同一轮准备和校验 `CONCLUSION_exemplar_conclusions/` 范文文件。

## 严格边界

1. 不要重新检索 Scopus。
2. 不要调用 `stage4_queue_conclusion_reviews`。
3. 不要调用 `scopus_search` / `sciencedirect_search` / `find_supplemental_papers`。
4. 不要创建新的 Zotero 同步队列或 library-ops plan。
5. 不要调用 `execute_library_ops_plan`，不要直接写 Zotero，不要写 `zotero.sqlite`。
6. 不要手动编造 RE 编号；只能使用 `CONCLUSION_review_library.*` 中已有的正式 `RE***`。

## 判断标准

请读取/检查当前工作区的：

- `01_inputs/CONCLUSION_review_library.csv` 或 `.jsonl`
- 如有需要，可参考 `01_inputs/CONCLUSION_merged_body_sections.md`
- 如有需要，可参考 `01_inputs/CONCLUSION_body_source_index.csv`

选择两篇时优先考虑：

- 与综述主题和已完成正文主线最贴合；
- 一篇适合学习“回顾总结/原则提炼”的结尾结构；
- 另一篇适合学习“挑战局限/future perspectives/outlook”的展望结构；
- 题名、摘要、期刊、年份和引用影响力都可以作为辅助判断，但不要只按排名或期刊名机械选择；
- 两篇之间要互补，避免叙事功能重复。

## 必须调用的 MCP 工具

在完成判断后，调用：

```text
stage4_select_conclusion_exemplars(
  section="{section}",
  selections_json="[{{\\"doi\\":\\"...\\",\\"ref_id\\":\\"RE...\\",\\"reason\\":\\"...\\",\\"narrative_function\\":\\"...\\"}}, {{...}}]",
  rationale="<说明为什么这两篇互补且最适合作为结论/展望范文>"
)
```

然后如果 MCP 可用，继续调用：

```text
stage4_prepare_conclusion_inputs(
  section="{section}",
  fetch_exemplar_fulltext=true,
  prefer_stage5=true
)
```

准备完成后，检查：

- `01_inputs/CONCLUSION_PREP_SUMMARY.json`
- `01_inputs/CONCLUSION_merged_body_sections.md`
- `01_inputs/CONCLUSION_exemplar_conclusions/EXEMPLAR_*_conclusion.md`

两个范文文件都必须不含 `NEEDS_MANUAL_EXEMPLAR_CONCLUSION`、`Fulltext fetch plan queued`、`wait for the library-ops watcher` 等未完成标记，并且应包含清晰的结论/展望标题或段落。若范文来源是 Zotero 本地 PDF，必须优先使用本地 `mineru-markdown` skill 先把 PDF 转成 Markdown，再从 Markdown 中只截取 `Conclusion` / `Conclusions and outlook` / `Summary and Perspective` / `Outlook` / `Future perspectives` / `Concluding remarks` 等结尾章节；不得把直接 Zotero PDF text / pypdf 文本抽取结果作为最终成功范文。MinerU 转换结果必须清洗页眉、页脚、图注、参考文献和摘要 metadata；如果 MinerU 不可用或结尾部分仍不完整，保留 `NEEDS_MANUAL_EXEMPLAR_CONCLUSION` 或 TODO，不要伪装为成功范文。不得新增 Zotero 条目、不得创建同步计划、不得把范文事实当作当前综述证据。

## 输出格式

请严格按以下格式回复：

```text
EXEMPLAR_RESELECT_RESULT:
- stage4_select_conclusion_exemplars: success/failed/not_available
- selection_file:
- selected_exemplars:
  - RE/DOI/title/reason/narrative_function
  - RE/DOI/title/reason/narrative_function

NO_RESEARCH_CONFIRMATION:
- did_not_call_stage4_queue_conclusion_reviews: yes/no
- did_not_run_new_scopus_search: yes/no
- did_not_create_zotero_sync_plan: yes/no

PREPARED_MATERIALS_RESULT:
- stage4_prepare_conclusion_inputs: success/failed/not_available
- prep_summary_file:
- exemplar_file_qa:
  - file/status/heading_or_marker/char_count/action_taken
  - file/status/heading_or_marker/char_count/action_taken

NEXT_APP_ACTION:
- 若材料准备与范文 QA 成功：点击 `3C, 线上输入包`
- 若材料准备不可用：点击 `2C, 准备结论材料`，确认范文文件可用后再点击 `3C, 线上输入包`
```
"""


def build_conclusion_local_evidence_resolver_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str,
    base_prompt: str,
) -> str:
    topic_text = clean_text(topic) or clean_text(section_title) or "the review topic"
    return f"""# ReviewFlow Conclusion/Outlook Step 8 override — body traceability closure

你正在处理 ReviewFlow Stage4 的**结论与展望特殊章节**，不是普通正文 section。

- section: `{section} {section_title}`
- special_section_type: `conclusion_outlook`
- writing language: `{writing_language}`
- review topic: `{topic_text}`

如果下方通用 Step 8 提示词与本 override 冲突，**本结论与展望 override 优先**。通用提示词中的 MCP 写回、白名单文件、刷新进度和 Step 8/Step 9 边界仍然有效；需要改变的是证据闭环对象：这里优先闭环“正文依据”，而不是默认补文献。

## 结论与展望专用证据规则

1. `CONCLUSION_merged_body_sections.md` 是事实母体；总结性句子必须忠实概括其中已完成正文。
2. 展望性句子可以提出未来方向，但必须由正文中的挑战、局限、未解问题、方法边界或应用瓶颈引出。
3. 不要为了结论段落常规新增文献。只有当正文确实缺少必要铺垫时，才登记 evidence gap / LOCAL_AI_TODO，让作者回到正文或文献库补足。
4. 前瞻性展望不得引入具体实验数据、性能数值、政策目标、产业路线图或正文未讨论的新材料体系。
5. 如果线上 A/B 或 C 草稿包含正文没有依据的新事实，Step 8 必须标为 `unsupported_by_body`，要求删除、降级或回到正文补写。

## Step 8 输出要求

`STEP8_EVIDENCE_RESOLUTION_REPORT.md` 中请额外加入：

```markdown
## Conclusion/outlook body traceability matrix
| paragraph_id | sentence_or_claim | claim_type | body_basis_section | body_basis_quote_or_summary | match_level | step9_allowed | required_revision |
|---|---|---|---|---|---|---|---|
```

`claim_type` 可用 `summary_claim`、`outlook_claim`、`closing_synthesis`。`match_level` 可用 `high`、`medium`、`low`、`none`。只有 `step9_allowed=yes` 的内容可以进入正式 C 草稿。

---

{base_prompt.strip()}
"""


def build_conclusion_paragraph_writing_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str,
    base_prompt: str,
) -> str:
    topic_text = clean_text(topic) or clean_text(section_title) or "the review topic"
    return f"""# ReviewFlow Conclusion/Outlook Step 9 override — paragraph writing

你正在写 ReviewFlow Stage4 的**结论与展望特殊章节**。

- section: `{section} {section_title}`
- special_section_type: `conclusion_outlook`
- writing language: `{writing_language}`
- review topic: `{topic_text}`

如果下方通用 Step 9 提示词与本 override 冲突，**本结论与展望 override 优先**。

## 写作风格硬规则

1. 结论与展望不是正文综述段落：不要按文献逐篇介绍，不要重新展开技术细节。
2. 回顾性总结模块应高度概括正文已经建立的设计范式、机制理解、方法路线和应用边界。
3. 前瞻性展望模块必须使用委婉、建议性、面向未来的表达，例如 `could be explored`、`may provide`、`remains to be investigated`。
4. 避免 `must`、`should`、`need to` 等过强命令式表达，除非原正文和目标期刊风格明确支持。
5. 展望段禁止加入具体实验数据；总结段也只在必要时使用高度概括性表述。
6. 每个最终句子都必须已经在 Step 8 traceability matrix 中允许进入 Step 9，或能直接映射到 `CONCLUSION_merged_body_sections.md`。

---

{base_prompt.strip()}
"""


def _write_conclusion_inputs(
    *,
    sec_dir: Path,
    prefix: str,
    outline_text: str,
    section: str,
    section_title: str,
    sections: dict[str, str],
) -> None:
    inputs = sec_dir / "01_inputs"
    _write_csv(inputs / f"{prefix}_selection.csv", ["section", "section_title", "source_policy"], [])
    (inputs / f"{prefix}_papers.jsonl").write_text("", encoding="utf-8")
    (inputs / f"{prefix}_existing_dois.txt").write_text("", encoding="utf-8")
    outline_lines = [
        f"# Conclusion/outlook outline context — {section} {section_title}",
        "",
        "This workspace treats the conclusion and outlook as a special Stage4 section.",
        "",
        "## Full outline",
        "",
        outline_text,
        "",
        "## Parsed body sections",
        "",
    ]
    outline_lines.extend(f"- {code}: {title}" for code, title in sections.items())
    (inputs / f"{prefix}_outline_context.md").write_text("\n".join(outline_lines).strip() + "\n", encoding="utf-8")
    seed_lines = [
        f"# Conclusion/outlook seed context — {section} {section_title}",
        "",
        "Conclusion/outlook drafting uses completed body sections as the primary evidence source.",
        "",
        "Run `stage4-prepare-conclusion` before online packaging to create:",
        "",
        f"- `{CONCLUSION_MERGED_BODY_MD}`",
        f"- `{CONCLUSION_BODY_SOURCE_INDEX_CSV}`",
        f"- `{CONCLUSION_EXEMPLAR_DIR}/`",
        "",
        "Optional AI exemplar workflow:",
        "",
        f"- copy `{prefix}_{CONCLUSION_REVIEW_QUEUE_PROMPT_MARKER}.md` to local AI/MCP to collect existing Zotero review candidates, select two exemplars, prepare conclusion materials, and validate exemplar files",
        f"- if the local AI route is unavailable, run `stage4-prepare-conclusion` from the app/CLI to extract conclusion/outlook sections from the selected exemplars",
        "",
        "Do not introduce new literature or facts unless they are registered as local TODOs and grounded in the body.",
    ]
    (inputs / f"{prefix}_mcp_seed_context.md").write_text("\n".join(seed_lines).strip() + "\n", encoding="utf-8")
    _ensure_exemplar_dir(sec_dir)


def _write_conclusion_static_prompts(
    sec_dir: Path,
    prefix: str,
    section: str,
    title: str,
    *,
    topic_text: str,
    writing_language: str,
) -> None:
    online_path = sec_dir / PROMPT_TARGETS["online_roundtrip"].format(prefix=prefix)
    online_path.write_text(
        build_conclusion_online_roundtrip_prompt(
            {
                "section": section,
                "section_title": title,
                "special_section_type": CONCLUSION_SECTION_TYPE,
                "writing_language": writing_language,
            },
            phase="{phase}",
        ).strip()
        + "\n",
        encoding="utf-8",
    )
    prep_path = sec_dir / "02_ai_prompts" / f"{prefix}_{CONCLUSION_REVIEW_QUEUE_PROMPT_MARKER}.md"
    prep_path.write_text(
        build_conclusion_review_prep_prompt(
            section=section,
            section_title=title,
            topic=topic_text,
            writing_language=writing_language,
            max_reviews=80,
        ).strip()
        + "\n",
        encoding="utf-8",
    )
    search_path = sec_dir / "02_ai_prompts" / f"{prefix}_{CONCLUSION_REVIEW_SEARCH_PROMPT_MARKER}.md"
    search_path.write_text(
        build_conclusion_review_search_prompt(
            section=section,
            section_title=title,
            topic=topic_text,
            writing_language=writing_language,
            max_reviews=80,
        ).strip()
        + "\n",
        encoding="utf-8",
    )
    reselect_path = sec_dir / "02_ai_prompts" / f"{prefix}_{CONCLUSION_EXEMPLAR_RESELECT_PROMPT_MARKER}.md"
    reselect_path.write_text(
        build_conclusion_exemplar_reselect_prompt(
            section=section,
            section_title=title,
            topic=topic_text,
            writing_language=writing_language,
        ).strip()
        + "\n",
        encoding="utf-8",
    )
    local_evidence_path = sec_dir / PROMPT_TARGETS["local_evidence_resolver"].format(prefix=prefix)
    if local_evidence_path.exists():
        base_prompt = local_evidence_path.read_text(encoding="utf-8")
        local_evidence_path.write_text(
            build_conclusion_local_evidence_resolver_prompt(
                section=section,
                section_title=title,
                topic=topic_text,
                writing_language=writing_language,
                base_prompt=base_prompt,
            ).strip()
            + "\n",
            encoding="utf-8",
        )
    step09_path = sec_dir / PROMPT_TARGETS["step09"].format(prefix=prefix)
    if step09_path.exists():
        base_prompt = step09_path.read_text(encoding="utf-8")
        step09_path.write_text(
            build_conclusion_paragraph_writing_prompt(
                section=section,
                section_title=title,
                topic=topic_text,
                writing_language=writing_language,
                base_prompt=base_prompt,
            ).strip()
            + "\n",
            encoding="utf-8",
        )


def _write_merged_body_sections(ws: Path, *, body_root: Path, prefer_stage5: bool) -> tuple[Path, list[dict[str, str]]]:
    out = ws / CONCLUSION_MERGED_BODY_MD
    rows: list[dict[str, str]] = []
    sections: list[tuple[tuple[Any, ...], dict[str, str], str]] = []
    if body_root.exists():
        for child in sorted(p for p in body_root.iterdir() if p.is_dir()):
            if child.resolve() == ws.resolve():
                continue
            manifest_path = child / "stage4_manifest.json"
            if not manifest_path.exists():
                continue
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except Exception:
                manifest = {}
            if is_conclusion_manifest(manifest):
                continue
            section = clean_text(manifest.get("section") or child.name)
            title = clean_text(manifest.get("section_title"))
            special = clean_text(manifest.get("special_section_type"))
            text, source, source_type = _best_section_text(child, prefer_stage5=prefer_stage5)
            if not _meaningful_body_text(text):
                continue
            row = {
                "section": section,
                "section_title": title,
                "special_section_type": special,
                "source_type": source_type,
                "source_path": _safe_rel(source, body_root),
                "char_count": str(len(text)),
                "word_count_estimate": str(len(re.findall(r"\b\w+\b", text))),
                "included": "yes",
            }
            rows.append(row)
            sections.append((_section_sort_key(section, special), row, text))
    lines = [
        "# Merged manuscript body for conclusion/outlook writing",
        "",
        "This file concatenates completed Stage4 sections so the conclusion/outlook can summarize only what the manuscript has already established.",
        "",
        "Grounding rule: summary claims must be traceable to the text below; outlook claims must be motivated by challenges, limits, or open questions stated below.",
        "",
        "Source metadata is recorded in `CONCLUSION_body_source_index.csv` and `CONCLUSION_body_source_index.jsonl`; the body text below is kept free of source stubs so it can be read directly as conclusion-writing evidence.",
        "",
    ]
    if not sections:
        lines.extend([
            "> No completed Stage4 body drafts were found. Do not write a final conclusion/outlook until body sections are available.",
            "",
        ])
    for _, row, text in sorted(sections, key=lambda item: item[0]):
        title = f"{row['section']} {row['section_title']}".strip()
        lines.extend([
            f"## {title}",
            "",
            text.strip(),
            "",
        ])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    _write_csv(ws / CONCLUSION_BODY_SOURCE_INDEX_CSV, _body_index_headers(), rows)
    with (ws / CONCLUSION_BODY_SOURCE_INDEX_JSONL).open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return out, rows


def _best_section_text(section_dir: Path, *, prefer_stage5: bool) -> tuple[str, Path, str]:
    candidates: list[tuple[Path, str]] = []
    if prefer_stage5:
        candidates.extend([
            (section_dir / "10_factcheck_polish" / "03_outputs" / "revised_sections" / "section_polished.md", "stage5_polished_section"),
            (section_dir / "10_factcheck_polish" / "03_outputs" / "fact_checks" / "section_factchecked_for_polish.md", "stage5_factchecked_section"),
        ])
    candidates.append((section_dir / OUTPUT_TARGETS["09_section_draft"], "stage4_section_draft"))
    for path, source_type in candidates:
        if path.exists():
            text = _clean_stage4_body_text(path.read_text(encoding="utf-8", errors="ignore"))
            if _meaningful_body_text(text):
                return text, path, source_type
    para_dir = section_dir / "03_outputs" / "09_paragraphs"
    parts = []
    if para_dir.exists():
        for path in sorted(para_dir.glob("P*.md")):
            if not re.fullmatch(r"P\d+", path.stem, flags=re.I):
                continue
            text = _clean_stage4_body_text(path.read_text(encoding="utf-8", errors="ignore"))
            if _meaningful_body_text(text):
                parts.append(text)
    return "\n\n".join(parts), para_dir, "stage4_paragraph_files"


def _prepare_exemplar_conclusions(
    ws: Path,
    *,
    exemplar_dir: str | Path | None,
    selected_rows: list[dict[str, str]] | None = None,
    client: Any | None = None,
    fetch_fulltext: bool = True,
) -> list[Path]:
    out_dir = _ensure_exemplar_dir(ws)
    if exemplar_dir:
        source = Path(exemplar_dir).expanduser().resolve()
        if source.exists() and source.is_dir() and source.resolve() != out_dir.resolve():
            for path in sorted(source.iterdir()):
                if path.is_file() and path.suffix.lower() in {".md", ".txt"}:
                    dest = out_dir / path.name
                    shutil.copy2(path, dest)
    if selected_rows:
        _write_exemplar_conclusion_files(ws, selected_rows, client=client, fetch_fulltext=fetch_fulltext)
    return sorted(
        path for path in out_dir.iterdir()
        if path.is_file() and path.suffix.lower() in {".md", ".txt"} and not path.name.startswith("README")
    )


def _ensure_exemplar_dir(ws: Path) -> Path:
    out_dir = ws / CONCLUSION_EXEMPLAR_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    readme = out_dir / "README_SAVE_EXEMPLAR_CONCLUSIONS_HERE.md"
    if not readme.exists():
        readme.write_text(
            """# Conclusion/outlook exemplars

Place one or two high-quality conclusion/outlook sections here as `.md` or `.txt` files before preparing the online pack.

The online AI should analyze these files as writing structure exemplars only. They are not evidence for new facts in the current manuscript.
""".strip()
            + "\n",
            encoding="utf-8",
        )
    return out_dir


def _write_exemplar_conclusion_files(
    ws: Path,
    rows: list[dict[str, str]],
    *,
    client: Any | None,
    fetch_fulltext: bool,
) -> list[Path]:
    out_dir = _ensure_exemplar_dir(ws)
    expected_names = {
        f"EXEMPLAR_{idx}_{row.get('ref_id') or f'EX{idx}'}_conclusion.md"
        for idx, row in enumerate(rows, start=1)
    }
    for old in out_dir.glob("EXEMPLAR_*_conclusion.md"):
        if old.name not in expected_names:
            old.unlink()
    current_todo_ids = {
        f"CONCLUSION_EXEMPLAR_{idx}_{row.get('ref_id') or f'EX{idx}'}"
        for idx, row in enumerate(rows, start=1)
    }
    _mark_stale_conclusion_exemplar_todos(ws, current_todo_ids)
    files: list[Path] = []
    for idx, row in enumerate(rows, start=1):
        ref_id = row.get("ref_id") or f"EX{idx}"
        out = out_dir / f"EXEMPLAR_{idx}_{ref_id}_conclusion.md"
        doi = row.get("doi") or ""
        todo_id = f"CONCLUSION_EXEMPLAR_{idx}_{ref_id}"
        existing_text = out.read_text(encoding="utf-8", errors="ignore") if out.exists() else ""
        if _existing_exemplar_conclusion_file_is_usable(existing_text):
            files.append(out)
            _append_conclusion_online_todo(ws, {
                "todo_id": todo_id,
                "paragraph_id": "CONCLUSION",
                "todo_type": "exemplar_conclusion_fulltext",
                "target_ref_or_doi": doi or ref_id,
                "title": row.get("title", ""),
                "reason": "Existing exemplar conclusion/outlook file is already usable; prepare_conclusion_inputs reused it without re-extracting or overwriting.",
                "required_local_tool": "reuse_existing_exemplar_file_no_reextract",
                "blocking_level": "not_required",
                "status": "resolved",
                "resolved_by": "prepare_conclusion_materials_reuse_existing",
                "resolved_file": str(out.relative_to(ws)),
            })
            continue
        conclusion_text, status = _extract_exemplar_conclusion_text(row, client=client, fetch_fulltext=fetch_fulltext)
        body = [
            f"# Exemplar conclusion/outlook {idx}: {ref_id}",
            "",
            f"- Title: {row.get('title', '')}",
            f"- DOI: {doi}",
            f"- Publication: {row.get('publication', '')}",
            f"- Year: {row.get('year', '')}",
            f"- AI selection reason: {row.get('exemplar_selection_reason', '')}",
            f"- Intended narrative function: {row.get('exemplar_narrative_function', '')}",
            f"- Extraction status: {status}",
            "",
        ]
        if conclusion_text and _extracted_exemplar_conclusion_looks_complete(conclusion_text):
            body.extend(["## Conclusion/Outlook Text", "", conclusion_text.strip(), ""])
            _append_conclusion_online_todo(ws, {
                "todo_id": todo_id,
                "paragraph_id": "CONCLUSION",
                "todo_type": "exemplar_conclusion_fulltext",
                "target_ref_or_doi": doi or ref_id,
                "title": row.get("title", ""),
                "reason": "Exemplar conclusion/outlook section extracted and ready for online blueprint analysis.",
                "required_local_tool": "resolved_by_prepare_conclusion_materials",
                "blocking_level": "not_required",
                "status": "resolved",
                "resolved_file": str(out.relative_to(ws)),
            })
        else:
            fetch_plan_id = _queue_conclusion_exemplar_fulltext_fetch(ws, row)
            body.extend([
                "> [NEEDS_MANUAL_EXEMPLAR_CONCLUSION]",
                "> ReviewFlow could not automatically extract this article's conclusion/outlook section. Before final conclusion drafting, supply the ending section/PDF locally or replace this exemplar with an extracted one.",
                "",
            ])
            if conclusion_text:
                body.extend([
                    f"- Rejected automatic extraction status: `{status}`",
                    f"- Rejected automatic extraction length: {len(clean_text(conclusion_text))} characters",
                    "- Reason: extracted exemplar ending was too short or too noisy to use as a reliable structure model.",
                    "",
                ])
            if fetch_plan_id:
                body.extend([
                    f"- Fulltext fetch plan queued: `{fetch_plan_id}`",
                    "- Next: wait for the library-ops watcher, then click `2C, 准备结论材料` again.",
                    "",
                ])
            _append_conclusion_online_todo(ws, {
                "todo_id": todo_id,
                "paragraph_id": "CONCLUSION",
                "todo_type": "exemplar_conclusion_fulltext",
                "target_ref_or_doi": doi or ref_id,
                "title": row.get("title", ""),
                "reason": "Need the actual conclusion/outlook section for exemplar analysis before final conclusion writing.",
                "required_local_tool": "library_ops_watcher_fulltext_fetch_then_prepare_conclusion_again" if fetch_plan_id else "zotero_fetch_include_pdf_text_or_manual_exemplar_conclusion_supply",
                "blocking_level": "recommended_before_AB",
                "status": "waiting_for_watcher" if fetch_plan_id else "open",
                "related_plan_id": fetch_plan_id,
                "next_action": "Wait for watcher/fulltext fetch, then click 2C, 准备结论材料 again." if fetch_plan_id else "Supply a readable PDF/fulltext or choose another exemplar.",
                "ui_primary_action": "watcher_or_ai" if fetch_plan_id else "manual_pdf",
            })
        out.write_text("\n".join(body).strip() + "\n", encoding="utf-8")
        files.append(out)
    return files


def _existing_exemplar_conclusion_file_is_usable(text: str) -> bool:
    stripped = clean_text(text)
    if len(stripped) < 1000:
        return False
    if "NEEDS_MANUAL_EXEMPLAR_CONCLUSION" in stripped:
        return False
    if _looks_like_structural_exemplar_rewrite(stripped):
        return False
    if _has_exemplar_pdf_noise(stripped):
        return False
    if "Conclusion/Outlook Text" not in stripped and "Future perspectives" not in stripped and "Perspective" not in stripped:
        return False
    return True


def _extracted_exemplar_conclusion_looks_complete(text: str) -> bool:
    stripped = clean_text(text)
    if not stripped:
        return False
    if "NEEDS_MANUAL_EXEMPLAR_CONCLUSION" in stripped:
        return False
    if _looks_like_structural_exemplar_rewrite(stripped):
        return False
    if _has_exemplar_pdf_noise(stripped):
        return False
    return len(stripped) >= 1000


def _looks_like_structural_exemplar_rewrite(text: str) -> bool:
    lowered = text.casefold()
    rewrite_markers = [
        "structural sample",
        "structural paraphrase",
        "cleaned structural paraphrase",
        "takeaway for the current conclusion",
        "takeaway for current conclusion",
        "recap the reviewed field",
        "translate mechanisms into design logic",
        "model sequence is:",
    ]
    return any(marker in lowered for marker in rewrite_markers)


def _extract_exemplar_conclusion_text(row: dict[str, str], *, client: Any | None, fetch_fulltext: bool) -> tuple[str, str]:
    if not fetch_fulltext:
        return "", "not_fetched"
    doi = row.get("doi") or ""
    status_parts: list[str] = []
    if doi and client is not None and hasattr(client, "article_by_doi"):
        try:
            payload = client.article_by_doi(doi, max_chars=180000)
            conclusion = _extract_conclusion_outlook_section(str(payload.get("text") or ""), title=row.get("title", ""))
            if conclusion:
                return conclusion, "extracted_from_publisher_fulltext"
            status_parts.append("publisher_fulltext_found_conclusion_not_detected")
        except Exception as exc:
            status_parts.append(f"publisher_fulltext_failed:{type(exc).__name__}")

    item_key = clean_text(row.get("zotero_key"))
    try:
        if not item_key and doi:
            found = find_item_by_doi(doi)
            item_key = clean_text(((found or {}).get("metadata") or {}).get("zotero_key"))
        if item_key:
            ctx = fetch_item_context(item_key, include_pdf_text=True, max_chars=500000, max_pages=80)
            texts: list[str] = []
            for att in ctx.get("attachments") or []:
                if isinstance(att, dict) and str(att.get("pdf_text") or "").strip():
                    texts.append(str(att.get("pdf_text") or ""))
            for text in texts:
                conclusion = _extract_conclusion_outlook_section(text, title=row.get("title", ""))
                if conclusion:
                    status_parts.append("zotero_pdf_text_found_mineru_markdown_required")
                    break
            if texts:
                if "zotero_pdf_text_found_mineru_markdown_required" not in status_parts:
                    status_parts.append("zotero_pdf_text_found_conclusion_not_detected")
            else:
                status_parts.append("zotero_item_found_no_pdf_text")
        else:
            status_parts.append("zotero_item_not_found")
    except Exception as exc:
        status_parts.append(f"zotero_pdf_extract_failed:{type(exc).__name__}")

    return "", ";".join(status_parts) if status_parts else "fulltext_not_available"


def _extract_conclusion_outlook_section(text: str, *, max_chars: int = 24000, title: str = "") -> str:
    if not text:
        return ""
    normalized = re.sub(r"\r\n?", "\n", text)
    heading_phrase = (
        r"(?:"
        r"conclusions?(?:\s+(?:and|&)\s+(?:outlook|perspectives?|future\s+directions?))?"
        r"|summary(?:\s+(?:and|&)\s+(?:outlook|perspectives?|conclusions?|future\s+directions?))?"
        r"|outlook"
        r"|perspectives?"
        r"|future\s+perspectives?"
        r"|future\s+directions?"
        r"|concluding\s+remarks(?:\s+(?:and|&)\s+perspectives?)?"
        r")"
    )
    heading_re = re.compile(
        rf"(?im)^\s*(?:#{{1,6}}\s*)?(?:(?:\d+(?:\.\d+)*|[IVX]+)[\.\)]?\s+)?{heading_phrase}\s*$"
    )
    matches = list(heading_re.finditer(normalized))
    if not matches:
        return ""
    start_match = matches[-1]
    start = start_match.end()
    rest = normalized[start:]
    terminal_re = re.compile(
        r"(?im)^\s*(?:#{1,6}\s*)?(?:(?:\d+(?:\.\d+)*|[IVX]+)[\.\)]?\s+)?"
        r"(?:references|acknowledg(?:e)?ments?|author contributions?|"
        r"author information|corresponding authors?|authors|biographies|abbreviations|"
        r"credit authorship contribution statement|conflicts? of interest|"
        r"declaration of competing interest|data availability|supporting information|"
        r"supplementary material|appendix|notes)\s*$"
    )
    candidates = [m.start() for m in terminal_re.finditer(rest)]
    end = min(candidates) if candidates else min(len(rest), max_chars)
    chunk = rest[:end]
    chunk = _strip_pdf_extraction_noise(chunk)
    chunk = _clean_exemplar_pdf_artifacts(chunk)
    chunk = re.sub(r"\n{3,}", "\n\n", chunk).strip()
    return chunk[:max_chars].strip()


def _collect_existing_zotero_review_rows(
    ws: Path,
    *,
    topic: str,
    max_reviews: int,
    collection: str,
    index_path: str | Path | None,
) -> list[dict[str, str]]:
    path = zotero_index_path(index_path)
    if not path.exists():
        raise FileNotFoundError(f"Zotero metadata index not found: {path}. Run Zotero library sync/rebuild first.")
    with closing(sqlite3.connect(str(path))) as conn:
        conn.row_factory = sqlite3.Row
        clauses = ["i.item_type NOT IN ('note', 'attachment')"]
        params: list[Any] = []
        if collection:
            clauses.append("i.key IN (SELECT item_key FROM item_collections WHERE collection_key = ? OR collection_name = ?)")
            params.extend([collection, collection])
        where = " AND ".join(clauses)
        raw_rows = conn.execute(
            f"""
            SELECT
              i.key, i.title, i.authors, i.year, i.date, i.publication, i.doi, i.url, i.abstract, i.item_type,
              GROUP_CONCAT(DISTINCT it.tag) AS tags,
              GROUP_CONCAT(DISTINCT ic.collection_name) AS collections
            FROM items i
            LEFT JOIN item_tags it ON it.item_key = i.key
            LEFT JOIN item_collections ic ON ic.item_key = i.key
            WHERE {where}
            GROUP BY i.key
            """,
            params,
        ).fetchall()
    candidates: list[tuple[tuple[Any, ...], dict[str, str]]] = []
    for raw in raw_rows:
        item = {key: clean_text(raw[key]) for key in raw.keys()}
        if not _is_existing_zotero_review_candidate(item):
            continue
        row = _existing_zotero_review_row(ws, item, topic=topic)
        candidates.append((_existing_zotero_review_rank_key(item, topic), row))
    return [row for _, row in sorted(candidates, key=lambda item: item[0])[:max_reviews]]


def _is_existing_zotero_review_candidate(item: dict[str, str]) -> bool:
    publication = clean_text(item.get("publication")).casefold()
    if any(publication == journal.casefold() for journal in TOP_REVIEW_JOURNALS):
        return True
    hay = " ".join([
        item.get("title", ""),
        item.get("abstract", ""),
        item.get("tags", ""),
        item.get("collections", ""),
        item.get("publication", ""),
    ]).casefold()
    review_tokens = [
        "review",
        "综述",
        "survey",
        "perspective",
        "perspectives",
        "outlook",
        "tutorial",
        "roadmap",
    ]
    return any(token in hay for token in review_tokens)


def _existing_zotero_review_rank_key(item: dict[str, str], topic: str) -> tuple[int, int, int, str]:
    publication = clean_text(item.get("publication")).casefold()
    journal_rank = 999
    for i, journal in enumerate(TOP_REVIEW_JOURNALS):
        if publication == journal.casefold():
            journal_rank = i
            break
    topic_terms = [t for t in re.split(r"[^A-Za-z0-9]+", topic.lower()) if len(t) >= 4]
    hay = f"{item.get('title', '')} {item.get('abstract', '')} {item.get('tags', '')}".lower()
    term_hits = sum(1 for term in topic_terms if term in hay)
    year = _safe_int(item.get("year"))
    return (journal_rank, -term_hits, -year, clean_text(item.get("title")))


def _existing_zotero_review_row(ws: Path, item: dict[str, str], *, topic: str) -> dict[str, str]:
    doi = _normalize_doi(item.get("doi", ""))
    title = clean_text(item.get("title"))
    zotero_key = clean_text(item.get("key"))
    requested_ref = _first_re_tag(item.get("tags", ""))
    with _stage4_root_env(ws.parent):
        allocation = _allocate_stage4_global_ref_id(ws, doi=doi, title=title, zotero_key=zotero_key, requested_ref_id=requested_ref)
    ref_id = allocation["ref_id"]
    tags = [tag for tag in _split_semicolon_text(item.get("tags", "")) if tag]
    return {
        "ref_id": ref_id,
        "zotero_key": zotero_key,
        "title": title,
        "authors": clean_text(item.get("authors")),
        "year": clean_text(item.get("year")),
        "date": clean_text(item.get("date")),
        "publication": clean_text(item.get("publication")),
        "doi": doi,
        "eid": "",
        "scopus_id": "",
        "citedby_count": "",
        "document_type": "Review candidate from existing Zotero library",
        "openaccess": "",
        "source": "zotero_index",
        "rank_score": json.dumps({"rank_key": _existing_zotero_review_rank_key(item, topic), "ref_allocation": allocation.get("status", "")}, ensure_ascii=False),
        "library_ops_plan_id": "",
        "zotero_sync_status": "existing_zotero_item",
        "library_origin": "existing_zotero_review_candidate",
        "tags": "; ".join(tags),
        "direct_sections": "",
        "indirect_sections": "",
        "contribution": "Existing Zotero review candidate for conclusion/outlook blueprint, challenge framing, future-perspective structure, and closing synthesis.",
        "classification_reason": "Collected from the existing Zotero metadata index; no Scopus search or new Zotero ingest plan was created.",
        "abstract": clean_text(item.get("abstract")),
        "scopus_query": "",
    }


def _first_re_tag(value: str) -> str:
    for tag in _split_semicolon_text(value):
        if re.fullmatch(r"RE\d{3,}", tag.strip(), flags=re.I):
            return tag.strip().upper()
    return ""


def _split_semicolon_text(value: str) -> list[str]:
    return [part.strip() for part in re.split(r"\s*;\s*|\s*,\s*", clean_text(value)) if part.strip()]


def _safe_int(value: Any) -> int:
    try:
        return int(float(clean_text(value) or 0))
    except Exception:
        return 0


def _adopt_review_entry_for_conclusion(
    ws: Path,
    manifest: dict[str, Any],
    entry: dict[str, Any],
    *,
    section: str,
    section_title: str,
    query: str,
    target_collection: str,
) -> tuple[dict[str, str], str]:
    doi = _normalize_doi(entry.get("doi", ""))
    title = clean_text(entry.get("title"))
    zotero_key = clean_text(entry.get("zotero_key"))
    with _stage4_root_env(ws.parent):
        allocation = _allocate_stage4_global_ref_id(ws, doi=doi, title=title, zotero_key=zotero_key)
    ref_id = allocation["ref_id"]
    metadata = _metadata_from_entry(entry)
    note = _build_conclusion_review_note(
        ref_id=ref_id,
        section=section,
        section_title=section_title,
        title=title,
        doi=doi,
        query=query,
    )
    tags = _stage4_target_tags(
        section,
        ["AI补充", "AI章节分类记录", "AI结论范文综述", "stage4:conclusion_outlook", ref_id],
        relation_to_section="direct",
        core_relevance="context",
        directness="direct",
    )
    plan_path = create_plan(
        "ingest_candidate",
        {
            "title": title,
            "doi": doi,
            "metadata": metadata,
            "target_collection": target_collection,
            "target_tags": tags,
            "note": note,
            "browser_fallback": True,
            "stage4": {
                "section": section,
                "section_title": section_title,
                "special_section_type": CONCLUSION_SECTION_TYPE,
                "normalized_ref_id": ref_id,
                "mcp_query": query,
                "source": "scopus_top_review_search",
            },
        },
        root=os.environ.get("REVIEWFLOW_PLAN_QUEUE_DIR") or None,
        source="stage4_conclusion_prep",
        profile=os.environ.get("REVIEWFLOW_MCP_PROFILE", "stage4"),
    )
    plan_id = plan_path.stem
    _append_conclusion_zotero_writeback(ws, {
        "action": "ingest_candidate",
        "status": "queued_for_watcher",
        "sync_policy": "auto_sync_by_library_ops_watcher",
        "library_ops_plan_id": plan_id,
        "library_ops_plan_path": str(plan_path),
        "doi": doi,
        "title": title,
        "normalized_ref_id": ref_id,
        "target_collection": target_collection,
        "tags": tags,
        "note_title": "AI章节分类记录",
        "note": note,
        "section": section,
        "special_section_type": CONCLUSION_SECTION_TYPE,
        "reason": "Conclusion/outlook exemplar review corpus preparation before online pack.",
    })
    _upsert_conclusion_supplement_register(ws, {
        "candidate_id": f"CONCLUSION_REVIEW:{doi or ref_id}",
        "normalized_ref_id": ref_id,
        "paragraph_id": "CONCLUSION",
        "title": title,
        "doi": doi,
        "zotero_key": zotero_key,
        "source": "scopus_top_review_search",
        "publication_type": "review_article",
        "study_type": "review_context",
        "research_article_priority": "context_only_review",
        "non_research_justification": "Conclusion/outlook exemplar review corpus; not used as core experimental evidence.",
        "why_needed": "Build conclusion/outlook structure blueprints from high-quality review endings.",
        "support_claim": "Conclusion/outlook writing structure, summary-to-outlook transition, challenge framing and closing synthesis.",
        "mcp_query": query,
        "decision": "adopted_for_conclusion_exemplar_context",
        "status": "queued_for_watcher",
        "relation_to_section": "direct",
        "core_relevance": "context",
        "directness": "direct",
        "fulltext_requirement": "recommended_before_AB",
        "must_fetch_before_step9": "no",
        "evidence_access": "scopus_metadata",
        "used_in_current_draft": "no",
        "zotero_plan_id": plan_id,
        "library_ops_plan_id": plan_id,
        "zotero_sync_status": "queued_for_watcher",
        "sync_policy": "auto_sync_by_library_ops_watcher",
        "tags_to_apply": "; ".join(tags),
        "ai_section_note": note,
        "ai_decision": "adopted_for_conclusion_exemplar_context",
        "ai_decided_at": datetime.now().isoformat(timespec="seconds"),
        "human_review": "not_required_unless_flagged",
    })
    row = {
        "ref_id": ref_id,
        "zotero_key": zotero_key,
        "title": title,
        "authors": clean_text(entry.get("authors")),
        "year": clean_text(entry.get("year")),
        "date": clean_text(entry.get("date")),
        "publication": clean_text(entry.get("publication")),
        "doi": doi,
        "eid": clean_text(entry.get("eid")),
        "scopus_id": clean_text(entry.get("scopus_id")),
        "citedby_count": clean_text(entry.get("citedby_count")),
        "document_type": clean_text(entry.get("document_type")),
        "openaccess": clean_text(entry.get("openaccess")),
        "source": clean_text(entry.get("source") or "scopus"),
        "rank_score": json.dumps({"rank_key": _review_rank_key(entry, clean_text(manifest.get("topic")))}, ensure_ascii=False),
        "library_ops_plan_id": plan_id,
        "zotero_sync_status": "queued_for_watcher",
        "library_origin": "scopus_top_review",
        "tags": "; ".join(tags),
        "direct_sections": section,
        "indirect_sections": "",
        "contribution": "Top-review context for conclusion/outlook blueprint, challenge framing, future-perspective structure, and closing synthesis.",
        "classification_reason": "Adopted by AI/MCP Scopus top-review search for conclusion/outlook exemplar selection; queued with ReviewFlow section tags for Zotero synchronization.",
        "abstract": clean_text(entry.get("abstract") or entry.get("description")),
        "scopus_query": query,
    }
    return row, plan_id


def _write_conclusion_review_library(ws: Path, rows: list[dict[str, str]]) -> tuple[Path, Path, Path]:
    csv_path = ws / CONCLUSION_REVIEW_LIBRARY_CSV
    jsonl_path = ws / CONCLUSION_REVIEW_LIBRARY_JSONL
    md_path = ws / CONCLUSION_REVIEW_LIBRARY_MD
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=REVIEW_LIBRARY_HEADERS)
        writer.writeheader()
        for row in rows:
            writer.writerow({h: row.get(h, "") for h in REVIEW_LIBRARY_HEADERS})
    with jsonl_path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    lines = [
        "# Conclusion/outlook top-review library",
        "",
        "These records are conclusion/outlook exemplar candidates. The default route collects existing Zotero review items; the legacy Scopus route can also populate this table when explicitly requested.",
        "",
        "| ref_id | year | publication | title | doi | zotero_sync_status |",
        "|---|---:|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            "| {ref} | {year} | {pub} | {title} | {doi} | {status} |".format(
                ref=_md_cell(row.get("ref_id")),
                year=_md_cell(row.get("year")),
                pub=_md_cell(row.get("publication")),
                title=_md_cell(row.get("title")),
                doi=_md_cell(row.get("doi")),
                status=_md_cell(row.get("zotero_sync_status")),
            )
        )
    md_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return csv_path, jsonl_path, md_path


def _read_conclusion_review_library_rows(ws: Path) -> list[dict[str, str]]:
    path = ws / CONCLUSION_REVIEW_LIBRARY_CSV
    if not path.exists():
        return []
    rows: list[dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for raw in csv.DictReader(f):
            rows.append({h: clean_text(raw.get(h, "")) for h in REVIEW_LIBRARY_HEADERS})
    return rows


def _selected_conclusion_exemplar_rows(ws: Path, rows: list[dict[str, str]]) -> list[dict[str, str]]:
    selection_file = ws / CONCLUSION_EXEMPLAR_SELECTION_JSON
    if not rows:
        return []
    if not selection_file.exists():
        return rows[:2]
    try:
        payload = json.loads(selection_file.read_text(encoding="utf-8"))
    except Exception:
        return rows[:2]
    selected: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in payload.get("selected_exemplars") or []:
        if not isinstance(item, dict):
            continue
        row = _match_review_row(rows, item)
        if not row:
            continue
        merged = dict(row)
        merged["exemplar_selection_reason"] = clean_text(item.get("reason"))
        merged["exemplar_narrative_function"] = clean_text(item.get("narrative_function"))
        key = _review_row_key(merged)
        if key in seen:
            continue
        selected.append(merged)
        seen.add(key)
        if len(selected) == 2:
            break
    return selected if len(selected) == 2 else rows[:2]


def _queue_conclusion_exemplar_fulltext_fetch(ws: Path, row: dict[str, str]) -> str:
    doi = _normalize_doi(row.get("doi", ""))
    title = clean_text(row.get("title"))
    if not doi:
        return ""
    existing = _pending_conclusion_exemplar_fulltext_plan_id(doi)
    if existing:
        return existing
    manifest = _load_manifest(ws)
    section = clean_text(manifest.get("section") or ws.name)
    collection = clean_text(manifest.get("target_collection")) or os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or ""
    ref_id = clean_text(row.get("ref_id"))
    tags = _stage4_target_tags(
        section,
        ["AI结论范文综述", "stage4:conclusion_outlook", ref_id],
        relation_to_section="direct",
        core_relevance="context",
        directness="direct",
    )
    try:
        plan_path = create_plan(
            "fulltext_fetch",
            {
                "item_key": clean_text(row.get("zotero_key")),
                "doi": doi,
                "title": title,
                "publisher_hint": _publisher_hint_for_exemplar(row),
                "browser_fallback": True,
                "target_collection": collection,
                "target_tags": tags,
                "metadata": _metadata_from_entry(row),
                "stage4": {
                    "section": section,
                    "special_section_type": CONCLUSION_SECTION_TYPE,
                    "ref_id": ref_id,
                    "purpose": "conclusion_exemplar_fulltext",
                },
            },
            source="stage4_conclusion",
            profile="local",
        )
    except Exception:
        return ""
    return plan_path.stem


def _pending_conclusion_exemplar_fulltext_plan_id(doi: str) -> str:
    queue_root = clean_text(os.environ.get("REVIEWFLOW_PLAN_QUEUE_DIR"))
    if not queue_root:
        return ""
    plans_dir = Path(queue_root).expanduser() / "plans"
    if not plans_dir.exists():
        return ""
    normalized = _normalize_doi(doi)
    for path in sorted(plans_dir.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if clean_text(payload.get("plan_type")) != "fulltext_fetch":
            continue
        if _normalize_doi(payload.get("doi", "")) == normalized:
            return clean_text(payload.get("plan_id")) or path.stem
    return ""


def _build_conclusion_review_note(*, ref_id: str, section: str, section_title: str, title: str, doi: str, query: str) -> str:
    return "\n".join(
        [
            "ReviewFlow conclusion/outlook exemplar review corpus",
            f"Reference ID: {ref_id}",
            f"Section: {section} {section_title}",
            f"Title: {title}",
            f"DOI: {doi}",
            f"Scopus query: {query}",
            "Role: conclusion/outlook structure exemplar, challenge framing, future-perspective blueprint, or closing-synthesis reference.",
            "Evidence caution: review articles are structural/context sources for the conclusion; current-manuscript factual claims must remain grounded in the merged body.",
        ]
    )


def _append_conclusion_zotero_writeback(ws: Path, payload: dict[str, Any]) -> None:
    path = ws / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=False) + "\n")


def _upsert_conclusion_supplement_register(ws: Path, row: dict[str, Any]) -> None:
    path = ws / AUDIT_TARGETS["supplement_candidate_register"]
    _upsert_csv_row(path, row, key_fields=["doi", "normalized_ref_id", "library_ops_plan_id"])


def _append_conclusion_online_todo(ws: Path, row: dict[str, Any]) -> None:
    path = ws / AUDIT_TARGETS["online_todo_register"]
    _upsert_csv_row(path, row, key_fields=["todo_id", "target_ref_or_doi"])


def _mark_stale_conclusion_exemplar_todos(ws: Path, current_todo_ids: set[str]) -> None:
    path = ws / AUDIT_TARGETS["online_todo_register"]
    if not path.exists():
        return
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = list(reader.fieldnames or [])
        rows = [dict(r) for r in reader]
    for header in ["status", "blocking_level", "resolution_note"]:
        if header not in headers:
            headers.append(header)
    changed = False
    for row in rows:
        todo_id = clean_text(row.get("todo_id"))
        if not todo_id.startswith("CONCLUSION_EXEMPLAR_") or todo_id in current_todo_ids:
            continue
        if clean_text(row.get("status")) in {"resolved", "stale"}:
            continue
        row["status"] = "stale"
        row["blocking_level"] = "not_required"
        row["resolution_note"] = "Replaced by the current CONCLUSION_EXEMPLAR_SELECTION.json exemplar set."
        changed = True
    if changed:
        _write_csv(path, headers, rows)


def _upsert_exemplar_todo(ws: Path, exemplar_files: list[Path]) -> None:
    path = ws / AUDIT_TARGETS["online_todo_register"]
    row = {
        "todo_id": "CONCLUSION_EXEMPLAR_SUPPLY",
        "paragraph_id": "",
        "todo_type": "conclusion_exemplar_supply",
        "target_ref_or_doi": "",
        "title": "Conclusion/outlook exemplar sections",
        "reason": "Supply 1-2 high-quality conclusion/outlook exemplars for structure analysis." if not exemplar_files else "Conclusion/outlook exemplar files are present.",
        "required_local_tool": "place_md_or_txt_files_in_CONCLUSION_exemplar_conclusions",
        "blocking_level": "recommended_before_AB",
        "status": "resolved" if exemplar_files else "open",
        "resolved_by": "prepare_stage4_conclusion_inputs" if exemplar_files else "",
    }
    _upsert_csv_row(path, row, key_fields=["todo_id"])


def _write_csv(path: Path, headers: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: _stringify(row.get(k, "")) for k in headers})


def _upsert_csv_row(path: Path, row: dict[str, Any], *, key_fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    headers: list[str] = []
    rows: list[dict[str, str]] = []
    if path.exists():
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            headers = list(reader.fieldnames or [])
            rows = [{k: clean_text(v) for k, v in item.items()} for item in reader]
    if not headers:
        headers = list(row.keys())
    for key in row:
        if key not in headers:
            headers.append(key)
    row_s = {key: _stringify(value) for key, value in row.items()}
    replaced = False
    for idx, old in enumerate(rows):
        if all(clean_text(old.get(key)) == clean_text(row_s.get(key)) for key in key_fields):
            merged = dict(old)
            merged.update(row_s)
            rows[idx] = merged
            replaced = True
            break
    if not replaced:
        rows.append(row_s)
    _write_csv(path, headers, rows)


def _append_conclusion_action_log(
    ws: Path,
    phase: str,
    action: str,
    *,
    target: str = "",
    reason: str = "",
    output_file_or_plan_id: str = "",
    human_review: str = "not_required",
) -> None:
    path = ws / AUDIT_TARGETS["ai_action_log"]
    now = datetime.now().isoformat(timespec="seconds")
    line = f"| {now} | {phase} | {action} | {target} | {reason} | {output_file_or_plan_id} | {human_review} |\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(line)


BODY_MANAGEMENT_SECTION_HEADINGS = {
    "evidence check",
    "audit notes",
    "completion report",
    "section completion report",
    "status report",
    "writeback",
}

BODY_DROP_ONLY_HEADINGS = {
    "draft paragraph",
    "draft status",
    "completed paragraph drafts",
    "completed paragraphs",
    "remaining paragraphs",
    "paused paragraphs",
}

BODY_MANAGEMENT_FIELDS = {
    "draft status",
    "section",
    "workspace",
    "current_paragraph_id",
    "current_decision",
    "completed_paragraphs",
    "completed paragraphs",
    "remaining_paragraphs",
    "remaining paragraphs",
    "missing_paragraphs",
    "missing paragraphs",
    "paused_paragraphs",
    "paused paragraphs",
    "evidence_gaps",
    "fulltext_blockers",
    "citation_normalization_issues",
    "section_complete",
    "human_review_points",
}


def _clean_stage4_body_text(text: str) -> str:
    """Return only conclusion-usable body prose from a Stage4 C/Step 9 file."""
    normalized = re.sub(r"\r\n?", "\n", text or "")
    if not normalized.strip():
        return ""
    out: list[str] = []
    skip_heading_level: int | None = None
    skip_management_list = False
    for raw_line in normalized.splitlines():
        line = raw_line.rstrip()
        heading = _markdown_heading(line)

        if skip_heading_level is not None:
            if heading and heading[0] <= skip_heading_level:
                skip_heading_level = None
            else:
                continue

        if skip_management_list:
            if not line.strip():
                skip_management_list = False
                continue
            if heading:
                skip_management_list = False
            elif re.match(r"^\s*(?:[-*]\s+|\d+[.)]\s+|\S+\s*:)", line):
                continue
            else:
                skip_management_list = False

        if heading:
            level, title = heading
            title_norm = _normalize_body_heading(title)
            if _is_body_management_heading(title_norm):
                continue
            if title_norm in BODY_MANAGEMENT_SECTION_HEADINGS:
                skip_heading_level = level
                continue
            if title_norm in BODY_DROP_ONLY_HEADINGS:
                continue

        if _is_body_management_line(line):
            if re.match(r"^\s*(?:[-*]\s*)?[\w \-]+:\s*$", line):
                skip_management_list = True
            continue
        if _is_body_placeholder_line(line):
            continue
        out.append(line)

    cleaned = "\n".join(out)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned


def _markdown_heading(line: str) -> tuple[int, str] | None:
    match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
    if not match:
        return None
    return len(match.group(1)), clean_text(match.group(2))


def _normalize_body_heading(value: str) -> str:
    return re.sub(r"\s+", " ", clean_text(value).strip(":：")).casefold()


def _is_body_management_heading(title_norm: str) -> bool:
    return (
        title_norm in {"draft", "section draft"}
        or title_norm.startswith("09 section draft")
        or title_norm.endswith("draft status")
        or title_norm.startswith("c section draft")
    )


def _is_body_management_line(line: str) -> bool:
    stripped = clean_text(line).strip("-* \t").strip(":：")
    if not stripped:
        return False
    lowered = stripped.casefold()
    if lowered in BODY_DROP_ONLY_HEADINGS or lowered in BODY_MANAGEMENT_SECTION_HEADINGS:
        return True
    field = re.split(r"\s*[:：=]\s*", lowered, maxsplit=1)[0].strip()
    field = field.replace("-", "_")
    return field in {name.replace("-", "_") for name in BODY_MANAGEMENT_FIELDS}


def _is_body_placeholder_line(line: str) -> bool:
    stripped = clean_text(line)
    if not stripped:
        return False
    lowered = stripped.casefold()
    placeholders = [
        PLACEHOLDER_MARKER.casefold(),
        "请把 ai 单段落正文保存到这里",
        "not written because evidence is not closed",
        "not written because evidence is not closed.",
        "no completed stage4 body drafts were found",
        "this c-stage section draft assembles only completed step 9 paragraph files",
        "this section-level draft now assembles completed step 9 paragraphs",
        "no missing paragraph text has been invented",
        "no planned paragraph is missing or paused in the c draft assembly",
    ]
    return any(marker in lowered for marker in placeholders)


def _has_exemplar_pdf_noise(text: str) -> bool:
    lowered = text.casefold()
    disallowed = [
        "graphical abstract",
        "journal homepage",
        "downloaded from",
        "downloaded via",
        "all rights reserved",
        "pubs.acs.org",
        "dx.doi.org",
        "read online",
        "article recommendations",
        "references\n",
        "\nreferences",
        "abstract\n",
        "\nabstract",
    ]
    if any(marker in lowered for marker in disallowed):
        return True
    figure_caption_lines = 0
    for line in text.splitlines():
        if re.match(r"^\s*(?:fig\.|figure|scheme|table)\s+\d+", line, flags=re.I):
            figure_caption_lines += 1
    return figure_caption_lines >= 2


def _clean_exemplar_pdf_artifacts(text: str) -> str:
    lines: list[str] = []
    for raw_line in (text or "").splitlines():
        stripped = clean_text(raw_line).strip()
        lowered = stripped.casefold()
        if stripped and (
            "pubs.acs.org" in lowered
            or "dx.doi.org" in lowered
            or "downloaded via" in lowered
            or "read online" in lowered
            or "article recommendations" in lowered
            or "access metrics" in lowered
            or re.fullmatch(r"\d{4}", stripped)
            or re.fullmatch(r"(?:chem\.?\s+rev\.?|chemical reviews)\s+\d{4}.*", lowered)
        ):
            continue
        lines.append(raw_line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _body_index_headers() -> list[str]:
    return [
        "section",
        "section_title",
        "special_section_type",
        "source_type",
        "source_path",
        "char_count",
        "word_count_estimate",
        "included",
    ]


def _load_manifest(ws: Path) -> dict[str, Any]:
    path = ws / "stage4_manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"Stage4 workspace manifest not found: {path}")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid stage4_manifest.json: {path}") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"Invalid stage4_manifest.json: {path}")
    return payload


def _meaningful_body_text(text: str) -> bool:
    cleaned = clean_text(text)
    if not cleaned:
        return False
    if PLACEHOLDER_MARKER in cleaned and len(cleaned) < 500:
        return False
    if cleaned.lower() in {"# draft", "# section draft"}:
        return False
    substantive_lines: list[str] = []
    for line in text.splitlines():
        if _markdown_heading(line):
            continue
        if _is_body_management_line(line) or _is_body_placeholder_line(line):
            continue
        substantive_lines.append(line)
    substantive = clean_text("\n".join(substantive_lines))
    if not substantive:
        return False
    return len(substantive) >= 20


def _section_sort_key(section: str, special_section_type: str = "") -> tuple[Any, ...]:
    text = clean_text(section).lower()
    special = clean_text(special_section_type).lower()
    if special == "introduction" or text in {"intro", "introduction"}:
        return (0, 0)
    nums = [int(part) for part in re.findall(r"\d+", text)]
    if nums:
        return (1, *nums)
    return (8, text)


def _safe_rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        cleaned = clean_text(line.lstrip("#").strip())
        if cleaned:
            return cleaned
    return ""


def _stringify(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)
