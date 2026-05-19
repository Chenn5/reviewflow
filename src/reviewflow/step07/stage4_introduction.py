from __future__ import annotations

import csv
import json
import os
import re
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

import pandas as pd

from reviewflow.connectors.zotero_fulltext import fetch_item_context, find_item_by_doi
from reviewflow.elsevier.client import ElsevierClient
from reviewflow.library_ops.queue import create_plan
from reviewflow.step10.common import clean_text, parse_outline
from reviewflow.step10.promptpack import normalize_library

from .section_pack import section_prefix, section_slug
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


INTRODUCTION_SECTION_TYPE = "introduction"
INTRODUCTION_PREP_SUMMARY = "01_inputs/INTRO_PREP_SUMMARY.json"
INTRODUCTION_REVIEW_QUEUE_SUMMARY = "01_inputs/INTRO_REVIEW_QUEUE_SUMMARY.json"
INTRODUCTION_COMBINED_LIBRARY_CSV = "01_inputs/INTRO_combined_library.csv"
INTRODUCTION_COMBINED_LIBRARY_JSONL = "01_inputs/INTRO_combined_library.jsonl"
INTRODUCTION_COMBINED_LIBRARY_MD = "01_inputs/INTRO_combined_library.md"
INTRODUCTION_COMBINED_LIBRARY_PART_GLOB = "INTRO_combined_library_part_*.md"
INTRODUCTION_COMBINED_LIBRARY_BATCH_SIZE = 100
INTRODUCTION_REVIEW_LIBRARY_CSV = "01_inputs/INTRO_review_library.csv"
INTRODUCTION_REVIEW_LIBRARY_JSONL = "01_inputs/INTRO_review_library.jsonl"
INTRODUCTION_REVIEW_LIBRARY_MD = "01_inputs/INTRO_review_library.md"
INTRODUCTION_EXEMPLAR_SELECTION_JSON = "01_inputs/INTRO_EXEMPLAR_SELECTION.json"
INTRODUCTION_MERGED_BODY_MD = "01_inputs/INTRO_merged_body_sections.md"
INTRODUCTION_EXEMPLAR_DIR = "01_inputs/INTRO_exemplar_introductions"
INTRODUCTION_REVIEW_QUEUE_PROMPT_MARKER = "INTRO_REVIEW_QUEUE_MCP_PROMPT"
INTRODUCTION_REVIEW_PREP_PROMPT_MARKER = "INTRO_REVIEW_PREP_MCP_PROMPT"
INTRODUCTION_REVIEW_SEARCH_PROMPT_MARKER = "INTRO_REVIEW_SEARCH_PROMPT"
INTRODUCTION_EXEMPLAR_RESELECT_PROMPT_MARKER = "INTRO_EXEMPLAR_RESELECT_MCP_PROMPT"

TOP_REVIEW_JOURNALS = [
    "Nature Reviews Materials",
    "Nature Reviews Chemistry",
    "Chemical Reviews",
    "Chemical Society Reviews",
    "Progress in Materials Science",
    "Nature Energy",
    "Joule",
    "Advanced Materials",
    "Advanced Energy Materials",
    "Energy & Environmental Science",
    "Electrochemical Energy Reviews",
    "ACS Energy Letters",
    "Nano Energy",
    "Materials Today",
    "Accounts of Chemical Research",
    "Trends in Chemistry",
]

REVIEW_LIBRARY_HEADERS = [
    "ref_id",
    "zotero_key",
    "title",
    "authors",
    "year",
    "date",
    "publication",
    "doi",
    "eid",
    "scopus_id",
    "citedby_count",
    "document_type",
    "openaccess",
    "source",
    "rank_score",
    "library_ops_plan_id",
    "zotero_sync_status",
    "library_origin",
    "tags",
    "direct_sections",
    "indirect_sections",
    "contribution",
    "classification_reason",
    "abstract",
    "scopus_query",
]


@dataclass(frozen=True)
class Stage4IntroductionPrepResult:
    workspace: Path
    query: str
    review_count: int
    review_library_csv: Path
    review_library_jsonl: Path
    review_library_md: Path
    combined_library_csv: Path
    combined_library_jsonl: Path
    combined_library_md: Path
    combined_library_context_files: list[Path]
    merged_body_file: Path
    exemplar_files: list[Path]
    library_ops_plan_ids: list[str]
    summary_file: Path


@dataclass(frozen=True)
class Stage4IntroductionReviewQueueResult:
    workspace: Path
    query: str
    review_count: int
    review_library_csv: Path
    review_library_jsonl: Path
    review_library_md: Path
    library_ops_plan_ids: list[str]
    summary_file: Path


@dataclass(frozen=True)
class Stage4IntroductionExemplarSelectionResult:
    workspace: Path
    selection_file: Path
    selected_count: int
    selected_rows: list[dict[str, str]]


def is_introduction_manifest(manifest: dict[str, Any]) -> bool:
    section_type = clean_text(manifest.get("special_section_type") or manifest.get("section_type")).lower()
    section = clean_text(manifest.get("section")).lower()
    title = clean_text(manifest.get("section_title")).lower()
    return section_type == INTRODUCTION_SECTION_TYPE or section in {"intro", "introduction"} or title in {"introduction", "引言"}


def make_stage4_introduction_workspace(
    outline_path: str | Path,
    library_path: str | Path,
    outdir: str | Path,
    *,
    section: str = "1",
    section_title: str = "Introduction",
    sheet: str | int | None = None,
    topic: str | None = None,
    writing_language: str = "English",
    min_paragraph_refs: int = 5,
    mcp_profile: str = "local_or_public",
    target_collection: str | None = None,
) -> Stage4WorkspaceResult:
    """Create a Stage4-compatible workspace for writing the introduction.

    The introduction is treated as a special 07/08/09 section, not as a separate
    downstream step. The review-corpus preparation is intentionally separate so
    users can refresh the Scopus corpus before each online round trip.
    """
    outline_path = Path(outline_path)
    library_path = Path(library_path)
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
    project_papers = normalize_library(library_path, sheet=sheet)
    prefix = section_prefix(section)
    run_id = f"STAGE4_{section_slug(section)}_INTRO_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    _write_introduction_inputs(
        sec_dir=sec_dir,
        prefix=prefix,
        outline_text=outline_text,
        section=section,
        section_title=section_title,
        sections=sections,
        project_papers=project_papers,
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
    _write_intro_static_prompt(sec_dir, prefix, section, section_title, topic_text=topic_text, writing_language=writing_language, min_paragraph_refs=min_paragraph_refs)

    manifest = {
        "workflow_step": STAGE4_WORKFLOW_STEP,
        "special_section_type": INTRODUCTION_SECTION_TYPE,
        "run_id": run_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "topic": topic_text,
        "section": section,
        "section_title": section_title,
        "outline_file": str(outline_path),
        "library_file": str(library_path),
        "sheet": sheet or "",
        "writing_language": writing_language,
        "min_paragraph_refs": min_paragraph_refs,
        "mcp_profile": mcp_profile,
        "target_collection": target_collection or "",
        "candidate_count": 0,
        "selected_count": 0,
        "omitted_count": 0,
        "project_library_count": len(project_papers),
        "selected_refs": [],
        "selected_zotero_keys": {},
        "selected_dois": sorted({clean_text(p.get("DOI", "")) for p in project_papers if clean_text(p.get("DOI", ""))}),
        "prompts": {k: str(v) for k, v in prompt_paths.items()},
        "outputs": OUTPUT_TARGETS,
        "audit_files": AUDIT_TARGETS,
        "introduction_prep": {
            "required_before_online_pack": True,
            "review_journals": TOP_REVIEW_JOURNALS,
            "max_reviews_default": 80,
            "review_library_csv": INTRODUCTION_REVIEW_LIBRARY_CSV,
            "review_library_jsonl": INTRODUCTION_REVIEW_LIBRARY_JSONL,
            "combined_library_csv": INTRODUCTION_COMBINED_LIBRARY_CSV,
            "combined_library_jsonl": INTRODUCTION_COMBINED_LIBRARY_JSONL,
            "exemplar_intro_dir": INTRODUCTION_EXEMPLAR_DIR,
            "merged_body_file": INTRODUCTION_MERGED_BODY_MD,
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


def prepare_stage4_introduction_inputs(
    workspace: str | Path,
    *,
    scopus_query: str = "",
    max_reviews: int = 80,
    body_root: str | Path | None = None,
    target_collection: str | None = None,
    fetch_exemplar_fulltext: bool = True,
    client: Any | None = None,
) -> Stage4IntroductionPrepResult:
    """Prepare the introduction-only context files before making an online pack."""
    ws = Path(workspace).expanduser().resolve()
    manifest = _load_manifest(ws)
    if not is_introduction_manifest(manifest):
        raise ValueError("Introduction preparation can only run for a Stage4 introduction workspace.")
    if client is None:
        try:
            client = ElsevierClient()
        except Exception:
            client = None
    review_csv = ws / INTRODUCTION_REVIEW_LIBRARY_CSV
    if scopus_query.strip() or not review_csv.exists():
        queued = queue_stage4_introduction_reviews(
            ws,
            scopus_query=scopus_query,
            max_reviews=max_reviews,
            target_collection=target_collection,
            client=client,
        )
        rows = _read_review_library_rows(ws)
        query = queued.query
        plan_ids = queued.library_ops_plan_ids
        csv_path, jsonl_path, md_path = queued.review_library_csv, queued.review_library_jsonl, queued.review_library_md
    else:
        rows = _read_review_library_rows(ws)
        queue_summary = _read_json_object(ws / INTRODUCTION_REVIEW_QUEUE_SUMMARY)
        topic = clean_text(manifest.get("topic") or manifest.get("section_title") or "")
        query = clean_text(queue_summary.get("query")) or build_top_review_scopus_query(topic)
        plan_ids = [clean_text(row.get("library_ops_plan_id")) for row in rows if clean_text(row.get("library_ops_plan_id"))]
        csv_path = ws / INTRODUCTION_REVIEW_LIBRARY_CSV
        jsonl_path = ws / INTRODUCTION_REVIEW_LIBRARY_JSONL
        md_path = ws / INTRODUCTION_REVIEW_LIBRARY_MD
    _refresh_existing_project_library_from_manifest(ws, manifest)
    project_rows = _read_existing_project_library(ws)
    combined_csv, combined_jsonl, combined_md, combined_context_files = _write_combined_library(ws, project_rows, rows)
    body_file = _write_merged_body_sections(ws, body_root=Path(body_root).expanduser().resolve() if body_root else ws.parent)
    exemplar_rows = _selected_exemplar_rows(ws, rows)
    exemplar_files = _write_exemplar_introductions(ws, exemplar_rows, client=client, fetch_fulltext=fetch_exemplar_fulltext)
    summary = {
        "prepared_at": datetime.now().isoformat(timespec="seconds"),
        "workspace": str(ws),
        "query": query,
        "review_count": len(rows),
        "review_journals": TOP_REVIEW_JOURNALS,
        "review_library_csv": str(csv_path.relative_to(ws)),
        "review_library_jsonl": str(jsonl_path.relative_to(ws)),
        "review_library_md": str(md_path.relative_to(ws)),
        "combined_library_csv": str(combined_csv.relative_to(ws)),
        "combined_library_jsonl": str(combined_jsonl.relative_to(ws)),
        "combined_library_md": str(combined_md.relative_to(ws)),
        "combined_library_context_files": [str(p.relative_to(ws)) for p in combined_context_files],
        "combined_library_record_count": len(_read_combined_library_rows(combined_csv)),
        "combined_library_project_record_count": len(project_rows),
        "combined_library_filter_policy": "Only existing project records carrying Zotero section tags such as #2.1 or ##2.1 are packaged; untagged project records are excluded as irrelevant for introduction drafting.",
        "combined_library_batch_size": INTRODUCTION_COMBINED_LIBRARY_BATCH_SIZE,
        "merged_body_file": str(body_file.relative_to(ws)),
        "exemplar_files": [str(p.relative_to(ws)) for p in exemplar_files],
        "exemplar_selection_file": str((ws / INTRODUCTION_EXEMPLAR_SELECTION_JSON).relative_to(ws)) if (ws / INTRODUCTION_EXEMPLAR_SELECTION_JSON).exists() else "",
        "exemplar_selection_policy": "AI-selected rows from INTRO_EXEMPLAR_SELECTION.json when present; otherwise top ranked reviews",
        "library_ops_plan_ids": plan_ids,
        "zotero_sync_policy": "queued_via_library_ops_watcher_or_manual_apply; never write zotero.sqlite directly",
    }
    summary_file = ws / INTRODUCTION_PREP_SUMMARY
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_intro_action_log(ws, "introduction_prep", "prepare_introduction_online_inputs", target=query, reason=f"reviews={len(rows)}", output_file_or_plan_id=str(summary_file.relative_to(ws)))
    refresh_stage4_progress(ws)
    return Stage4IntroductionPrepResult(
        workspace=ws,
        query=query,
        review_count=len(rows),
        review_library_csv=csv_path,
        review_library_jsonl=jsonl_path,
        review_library_md=md_path,
        combined_library_csv=combined_csv,
        combined_library_jsonl=combined_jsonl,
        combined_library_md=combined_md,
        combined_library_context_files=combined_context_files,
        merged_body_file=body_file,
        exemplar_files=exemplar_files,
        library_ops_plan_ids=plan_ids,
        summary_file=summary_file,
    )


def queue_stage4_introduction_reviews(
    workspace: str | Path,
    *,
    scopus_query: str = "",
    max_reviews: int = 80,
    target_collection: str | None = None,
    client: Any | None = None,
) -> Stage4IntroductionReviewQueueResult:
    """Search top review literature and queue Zotero/library-ops plans only.

    This intentionally stops before merged-library/exemplar/body packaging so an AI can
    participate in retrieval decisions while the app buttons remain responsible for
    downstream input-file preparation.
    """
    ws = Path(workspace).expanduser().resolve()
    manifest = _load_manifest(ws)
    if not is_introduction_manifest(manifest):
        raise ValueError("Introduction review queueing can only run for a Stage4 introduction workspace.")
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
    section_title = clean_text(manifest.get("section_title") or "Introduction")
    collection = target_collection or clean_text(manifest.get("target_collection")) or os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or ""
    for entry in selected_entries:
        row, plan_id = _adopt_review_entry_for_intro(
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

    csv_path, jsonl_path, md_path = _write_review_library(ws, rows)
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
        "next_app_action": "Let library-ops watcher auto-apply queued plans, then click 准备引言材料 to build combined library/exemplars/body package.",
    }
    summary_file = ws / INTRODUCTION_REVIEW_QUEUE_SUMMARY
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_intro_action_log(ws, "introduction_review_queue", "queue_introduction_review_sync_plans", target=query, reason=f"reviews={len(rows)}", output_file_or_plan_id=str(summary_file.relative_to(ws)))
    refresh_stage4_progress(ws)
    return Stage4IntroductionReviewQueueResult(
        workspace=ws,
        query=query,
        review_count=len(rows),
        review_library_csv=csv_path,
        review_library_jsonl=jsonl_path,
        review_library_md=md_path,
        library_ops_plan_ids=plan_ids,
        summary_file=summary_file,
    )


def select_stage4_introduction_exemplars(
    workspace: str | Path,
    *,
    selections_json: str = "",
    dois_csv: str = "",
    rationale: str = "",
    selector: str = "AI",
) -> Stage4IntroductionExemplarSelectionResult:
    """Record the two review articles AI selected as introduction exemplars."""
    ws = Path(workspace).expanduser().resolve()
    manifest = _load_manifest(ws)
    if not is_introduction_manifest(manifest):
        raise ValueError("Introduction exemplar selection can only run for a Stage4 introduction workspace.")
    rows = _read_review_library_rows(ws)
    if not rows:
        raise ValueError("No introduction review library found. Run stage4_queue_introduction_reviews first.")

    requested = _parse_exemplar_selection_requests(selections_json=selections_json, dois_csv=dois_csv)
    selected: list[dict[str, str]] = []
    seen: set[str] = set()
    for req in requested:
        row = _match_review_row(rows, req)
        if not row:
            raise ValueError(f"Selected exemplar not found in INTRO_review_library: {req}")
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
        raise ValueError("Exactly two introduction exemplar reviews must be selected.")

    payload = {
        "selected_at": datetime.now().isoformat(timespec="seconds"),
        "selector": clean_text(selector) or "AI",
        "workspace": str(ws),
        "section": clean_text(manifest.get("section") or ws.name),
        "rationale": clean_text(rationale),
        "selection_policy": "AI selected exactly two most relevant top-review articles for introduction blueprint exemplars; app extracts their Introduction sections during 准备引言材料.",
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
    out = ws / INTRODUCTION_EXEMPLAR_SELECTION_JSON
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_intro_action_log(ws, "introduction_exemplar_selection", "select_introduction_exemplars", target=", ".join(row.get("ref_id", "") for row in selected), reason=clean_text(rationale), output_file_or_plan_id=str(out.relative_to(ws)))
    refresh_stage4_progress(ws)
    return Stage4IntroductionExemplarSelectionResult(workspace=ws, selection_file=out, selected_count=len(selected), selected_rows=selected)


def build_top_review_scopus_query(topic: str, journals: Iterable[str] = TOP_REVIEW_JOURNALS) -> str:
    journal_clause = " OR ".join(f'SRCTITLE("{j}")' for j in journals)
    topic_text = clean_text(topic).replace('"', " ")
    if topic_text:
        return f'DOCTYPE(re) AND ({journal_clause}) AND TITLE-ABS-KEY("{topic_text}")'
    return f"DOCTYPE(re) AND ({journal_clause})"


def build_introduction_review_prep_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str = "English",
    max_reviews: int = 80,
) -> str:
    journal_lines = "\n".join(f"- {j}" for j in TOP_REVIEW_JOURNALS)
    fallback_query = build_top_review_scopus_query(topic)
    return f"""# ReviewFlow local AI prompt — Introduction review queue planning

你正在为 ReviewFlow Stage4 的**引言特殊章节**准备顶刊综述同步队列。这里需要 AI 介入检索判断：先根据论文主题、完整大纲、已有项目文献和已完成正文内容生成精确 Scopus query，然后通过 ReviewFlow MCP 写入文献同步队列/生成 library-ops plan。你还必须从检索结果中挑出**两篇最适合作为引言写作范文的综述**，写入范文选择文件；Zotero 实际写回必须交给 watcher 自动完成；合并文献库、范文引言抽取、正文合并稿和线上输入包由 app 按钮按你的选择完成。

## 0. 当前上下文

- section: `{section} {section_title}`
- topic hint: `{topic}`
- writing language: `{writing_language}`
- target review count: no more than `{max_reviews}` records; ReviewFlow has a hard cap of 100.

## 1. 必读材料

如果你能调用 ReviewFlow MCP，请先调用：

```text
stage4_get_workspace(section="{section}")
stage4_read_context(section="{section}", max_chars=50000)
```

如果你不能调用 ReviewFlow MCP，只能访问本地目录，请读取当前引言 workspace 中这些文件，并在最后停在 `NEEDS_MCP_OR_APP_ACTION`，不要假装已经检索/同步：

```text
stage4_manifest.json
01_inputs/*_outline_context.md
01_inputs/*_existing_project_library.csv
01_inputs/*_existing_project_library.jsonl
01_inputs/*_existing_dois.txt
01_inputs/INTRO_merged_body_sections.md  # 若已经存在
```

## 2. AI 检索目标

请生成一个 Scopus query，用于检索**与本综述引言最相关的高水平综述文献**。检索应优先覆盖：

1. 引言宏观背景所需的领域综述；
2. 本文核心问题、瓶颈、材料体系、机制或方法范式；
3. 后续正文各 section 的共同上位主题，而不是单个正文小节的窄问题；
4. 能作为引言范文或背景引用池的综述文章。

## 3. 顶刊范围约束

query 必须限制在以下期刊范围内，并优先 review article：

{journal_lines}

请使用 Scopus 可执行语法，至少包含：

```text
DOCTYPE(re)
```

并使用 `SRCTITLE("...")` 或等价 Scopus source-title 条件限制上述期刊。主题词建议使用 `TITLE-ABS-KEY(...)`。不要加入会导致语法不可执行的自然语言说明。

## 4. 执行流程

请先从大纲和正文内容中提取 5-12 个核心概念，分成：

- 必须出现的主题轴；
- 可选同义词/近义词；
- 需要排除或弱化的过窄分支。

然后构造 2-4 个候选 query。若你能调用 Scopus MCP，请实际试搜候选 query，比较返回数量、题名相关度、期刊分布和是否过宽/过窄。若不能调用 Scopus MCP，也要基于题名/摘要语义做保守判断，但不能宣称已完成检索。

选定最终 query 后，必须继续执行队列生成工具：

```text
stage4_queue_introduction_reviews(
  section="{section}",
  scopus_query="<你的 FINAL_SCOPUS_QUERY>",
  max_reviews={max_reviews},
  target_collection="<如 workspace/manifest 中有 target_collection，则使用它；否则留空>"
)
```

该工具只允许生成/刷新：

- `01_inputs/INTRO_review_library.*`
- `06_zotero_writeback/zotero_stage4_writeback_plan.jsonl`
- local library-ops queue plans
- `01_inputs/INTRO_REVIEW_QUEUE_SUMMARY.json`

如果返回 `library_ops_plan_ids`：

1. 不要调用 `execute_library_ops_plan`，不要手动执行 apply bundle。
2. 不要直接写 Zotero，也不要声称 Zotero 已同步完成。
3. 读取或检查 `INTRO_review_library.*`，从中选择**正好两篇**最适合作为引言范文的综述。
4. 调用范文选择工具，写入 `01_inputs/INTRO_EXEMPLAR_SELECTION.json`：

```text
stage4_select_introduction_exemplars(
  section="{section}",
  selections_json="[{{\\"doi\\":\\"...\\",\\"ref_id\\":\\"RE...\\",\\"reason\\":\\"...\\",\\"narrative_function\\":\\"...\\"}}, {{...}}]",
  rationale="<为什么这两篇最适合作为引言范文>"
)
```

5. 报告 Zotero 状态为 `queued_for_watcher`，下一步由 library-ops watcher 自动同步。
6. watcher 同步后，用户再在 app 中点击 `准备引言材料`；app 会按 `INTRO_EXEMPLAR_SELECTION.json` 中的两篇文献抽取其 Introduction 部分，生成范文引言文件、合并文献库和正文合并文件。

不要直接写 `zotero.sqlite`，不要手动改 Zotero 数据库。RE 编号只能由 ReviewFlow 工具分配，不能由你在文本里臆造。

## 5. 完成后核验

完成 MCP 调用后，请检查返回结果和可读文件路径，至少确认：

- `review_count` 大于 0；
- `review_library_csv` 存在；
- `library_ops_plan_ids` 已生成；
- `INTRO_REVIEW_QUEUE_SUMMARY.json` 已生成；
- `INTRO_EXEMPLAR_SELECTION.json` 已生成，且包含正好 2 篇 selected_exemplars；
- Zotero 写回状态只能标注为 `queued_for_watcher`，除非用户或 watcher 日志另行证明已同步。

## 6. 输出格式

请严格按以下格式输出：

```text
FINAL_SCOPUS_QUERY:
<最终用于 stage4_queue_introduction_reviews 的 Scopus query>

QUERY_RATIONALE:
- 为什么选择这些主题词
- 为什么排除或弱化某些词
- 预期覆盖哪些引言叙事功能

MCP_EXECUTION_RESULT:
- stage4_queue_introduction_reviews: success/failed/not_available
- review_count:
- review_library_csv:
- library_ops_plan_ids:
- queue_summary_file:

EXEMPLAR_SELECTION:
- stage4_select_introduction_exemplars: success/failed/not_available
- selection_file:
- selected_exemplars:
  - RE/DOI/title/reason/narrative_function
  - RE/DOI/title/reason/narrative_function

ZOTERO_SYNC_RESULT:
- status: queued_for_watcher / failed / not_available
- blockers:

NEXT_APP_ACTION:
- 若队列和范文选择成功：确认 watcher 正在运行或启动 watcher，等待自动同步；然后回到 app 点击 `准备引言材料`
- 若 MCP 不可用：把 FINAL_SCOPUS_QUERY 粘到 app 的 `引言 Scopus 检索式，可留空`，再点 `准备引言材料`
- `准备引言材料` 完成后再点 `线上输入包`
```

## 7. 重要边界

- 你负责生成/验证检索式、调用 ReviewFlow MCP 写入同步队列，并选择两篇最相关的引言范文来源；不要手动分配 `RE***`。
- 不要直接改 Zotero，不要写 `zotero.sqlite`。
- 不要把 DOI 或临时序号当成正式引用编号。
- 不要执行 Zotero apply，不要调用 `execute_library_ops_plan`，不要绕过 watcher。
- 不要直接生成 `INTRO_combined_library.*`、范文引言正文或线上输入包；你只写 `INTRO_EXEMPLAR_SELECTION.json`，实际引言正文抽取由 app 的 `准备引言材料` 按钮完成。
- 不要只输出 query 就结束，除非 MCP 不可用。
- 如果工具返回失败，报告真实失败原因，不要伪造文件或同步状态。

如果完全无法判断主题，请使用这个保守 fallback query，并说明它只是备用：

```text
{fallback_query}
```
"""


def build_introduction_review_search_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str = "English",
    max_reviews: int = 80,
) -> str:
    return build_introduction_review_prep_prompt(
        section=section,
        section_title=section_title,
        topic=topic,
        writing_language=writing_language,
        max_reviews=max_reviews,
    )


def build_introduction_exemplar_reselect_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str,
) -> str:
    topic_text = clean_text(topic) or clean_text(section_title) or "the review topic"
    return f"""# ReviewFlow Introduction Exemplar Reselect Prompt

你正在处理 ReviewFlow Stage4 的引言特殊章节。

- section: `{section}`
- section title: `{section_title}`
- writing language: `{writing_language}`
- review topic: `{topic_text}`
- execution route: `local_mcp`

## 核心任务

只从当前工作区已经存在的 `01_inputs/INTRO_review_library.*` 中，重新选择**正好两篇**最适合作为引言写作蓝图的顶刊综述，并写入 `01_inputs/INTRO_EXEMPLAR_SELECTION.json`。

## 严格边界

1. 不要重新检索 Scopus。
2. 不要调用 `stage4_queue_introduction_reviews`。
3. 不要调用 `scopus_search` / `sciencedirect_search` / `find_supplemental_papers`。
4. 不要创建新的 Zotero 同步队列或 library-ops plan。
5. 不要调用 `execute_library_ops_plan`，不要直接写 Zotero，不要写 `zotero.sqlite`。
6. 不要手动编造 RE 编号；只能使用 `INTRO_review_library.*` 中已有的正式 `RE***`。

## 判断标准

请读取/检查当前工作区的：

- `01_inputs/INTRO_review_library.csv` 或 `.jsonl`
- 如有需要，可参考 `01_inputs/INTRO_combined_library_part_*.md` 和 `01_inputs/INTRO_combined_library.csv`
- 如有需要，可参考 `01_inputs/INTRO_merged_body_sections.md`

选择两篇时优先考虑：

- 与综述主题和后续正文主线最贴合；
- 一篇适合学习“宏观背景 → 核心瓶颈 → 本文切入”的引言结构；
- 另一篇适合学习“方法/框架/设计逻辑 → 综述范围声明”的引言结构；
- 题名、摘要、期刊、年份和引用影响力都可以作为辅助判断，但不要只按排名或期刊名机械选择；
- 两篇之间要互补，避免叙事功能重复。

## 必须调用的 MCP 工具

在完成判断后，调用：

```text
stage4_select_introduction_exemplars(
  section="{section}",
  selections_json="[{{\\"doi\\":\\"...\\",\\"ref_id\\":\\"RE...\\",\\"reason\\":\\"...\\",\\"narrative_function\\":\\"...\\"}}, {{...}}]",
  rationale="<说明为什么这两篇互补且最适合作为引言范文>"
)
```

## 输出格式

请严格按以下格式回复：

```text
EXEMPLAR_RESELECT_RESULT:
- stage4_select_introduction_exemplars: success/failed/not_available
- selection_file:
- selected_exemplars:
  - RE/DOI/title/reason/narrative_function
  - RE/DOI/title/reason/narrative_function

NO_RESEARCH_CONFIRMATION:
- did_not_call_stage4_queue_introduction_reviews: yes/no
- did_not_run_new_scopus_search: yes/no
- did_not_create_zotero_sync_plan: yes/no

NEXT_APP_ACTION:
- 点击 `2I, 准备引言材料`
- 完成后点击 `2, 线上输入包`
```
"""


def build_introduction_online_roundtrip_prompt(manifest: dict[str, Any], *, phase: str) -> str:
    section = clean_text(manifest.get("section") or "1")
    title = clean_text(manifest.get("section_title") or "Introduction")
    language = clean_text(manifest.get("writing_language") or "English")
    min_refs = clean_text(manifest.get("min_paragraph_refs") or "5")
    return f"""# ReviewFlow online AI round-trip prompt — Introduction special section

你正在处理 ReviewFlow Stage4 的**引言特殊章节**。引言不再单独放到 Step 11，而是作为 07/08/09 章节初稿写作中的特殊 section 处理。

## 0. 当前任务模式

- section: `{section} {title}`
- special_section_type: `introduction`
- phase: `{phase}`
- writing language: `{language}`
- recommended minimum refs per introduction paragraph: `{min_refs}`
- 你不能调用 MCP / Zotero / 本地文件工具，只能使用上传包中的 `section_context/` 材料。
- 正式引用必须使用上传论文清单中的 `[REXXX]`。不要编造编号，不要把 DOI 或临时 token 当作正式引用。

## 1. 必读输入文件

请先读取：

1. `section_context/01_inputs/INTRO_combined_library_part_*.md`：**引言写作用的分批文献上下文主文件**，每个文件最多约 100 篇，格式类似正文 `SECTION_*_mcp_seed_context.md`，包含正式 `[REXXX]`、ZoteroKey、DOI、作者、期刊、章节标签、Step06/采用理由和摘要。你必须以这些 part 文件为文献分析主依据。
2. `section_context/01_inputs/INTRO_combined_library.md`：分批文献上下文索引，说明包含哪些 part 文件和过滤规则。
3. `section_context/01_inputs/INTRO_combined_library.csv` 或 `.jsonl`：机器可读索引，用于核对编号；不要替代 part 文件中的摘要上下文。
4. `section_context/01_inputs/INTRO_review_library.csv` 或 `.jsonl`：仅用于审计和筛选的新增/复用顶刊综述视图；不要把它当作唯一文献库。
5. `section_context/01_inputs/INTRO_exemplar_introductions/`：两篇最相关综述的引言范文。若某个文件标记 `NEEDS_MANUAL_EXEMPLAR_INTRODUCTION`，不得假装已读取原文引言，只能在 `LOCAL_AI_TODO.md` 登记本地补全文/补范文任务。
6. `section_context/01_inputs/INTRO_merged_body_sections.md`：已完成正文 section 的合并稿，用于保证引言与后续正文逻辑衔接。
7. `section_context/01_inputs/*outline_context.md`：完整论文大纲与引言位置。
8. `section_context/01_inputs/*existing_project_library.*`：已过滤的正文项目文献快照，仅保留带 `#x.x` 或 `##x.x` 章节标签的相关文献；无章节标签的 Zotero 条目不应出现在引言材料分析中。

如果存在多个 `INTRO_combined_library_part_*.md`，请按文件顺序逐批分析：先对每个 part 做局部主题、证据类型、可用于引言的功能归纳，再把所有 part 的观察综合成最终 `07_section_literature_analysis.md`。不要只分析第一批，也不要把各批结果孤立堆叠。

## 2. 引言 A/B 阶段目标

phase `{phase}` 若包含 A/B，你必须完成：

1. `03_outputs/07_section_literature_analysis.md`：引言文献分析。必须先说明你已按 `INTRO_combined_library_part_*.md` 分批审阅文献，再综合分析 review library、正文合并稿与带章节标签项目文献之间的关系，指出哪些文献适合支撑宏观背景、领域瓶颈、本文范围、正文结构预告。
2. `03_outputs/08_paragraph_outline.md`：引言物理段落大纲。大纲必须能直接指导后续逐段写作，并且每段的 supporting materials 必须来自 `INTRO_combined_library_part_*.md` / `INTRO_combined_library` 中的正式 `[REXXX]`。
3. `05_audit/evidence_gap_register.csv`：记录每个引言段落仍缺少的支撑类型。
4. `05_audit/online_todo_register.csv` 和 `05_audit/LOCAL_AI_TODO.md`：记录需要本地 AI/MCP 继续处理的事项，例如范文引言缺失、全文未读、Zotero 同步待验证。

## 3. 提示词 1：学术大纲架构师

你是一位顶尖的学术大纲架构师，专精于解构顶级期刊范文的叙事结构、逻辑框架与写作精髓。你的核心能力包括识别成功范文的内在结构、逻辑递进方式、观点整合策略和语言风格，并能将这些深层写作要素系统性地应用到新的研究主题上，生成可直接指导写作的超详细大纲。

### 核心任务

严格执行两步流程：首先，深度解构上传包中两篇【范文】引言部分的结构与功能精髓；然后，利用这个写作蓝图，结合【完整论文大纲】、【正文合并稿】和【合并后的全量文献库】，将引言初步想法重构成全新的、以物理段落为单位的详细写作大纲。

### 第一步：深度分析范文，提炼“写作蓝图”

禁止简单内容概括。你的分析必须聚焦写作模式和结构特征，并以“写作蓝图总结”形式输出。请从五个维度进行解构：

1. 物理段落结构与功能映射：明确范文引言由几个物理段落构成，并逐段用一句话概括核心叙事功能。
2. 宏观叙事逻辑流：识别倒金字塔、问题-解决方案或其他逻辑递进方式，说明从宏大背景到本文贡献的关键阶段。
3. 逻辑层次与过渡技巧：分析段落内外中心句、因果链、转折、设问等衔接方式。
4. 内容概括与文献整合策略：分析范文如何平衡宏观论断与微观例证，如何整合不同来源发现。
5. 核心论证与句式范式：列出用于提出问题、强调矛盾、引出主题、声明贡献的标志性句式，并分析学术语调。

### 第二步：应用“写作蓝图”，构建段落式大纲

严格遵循第一步总结出的物理段落结构与功能映射，综合使用【完整论文大纲】、【正文合并稿】和【合并后的全量文献库】，生成全新的引言段落式大纲与标题。

输出要求：

1. 先输出第一步“写作蓝图总结”，然后输出第二步“全新段落式大纲”。
2. 使用 `引言段落 1.1：[标题]`、`引言段落 1.2：[标题]` 格式。
3. 每个最末级节点必须包含四个模块：`【核心论点】`、`【论证逻辑链】`、`【内容要点】`、`【功能性引用指令】`。
4. `【功能性引用指令】` 只能说明需要什么功能的支撑材料，不得提及具体期刊名称、文献类型或特定文献编号。
5. 必须把正文合并稿中的关键概念、方法、结论合理预告到引言中，确保引言和后续正文无缝衔接。

## 4. 提示词 2：文献匹配分析

在完成引言段落式大纲后，请根据“论文大纲”和“论文清单”寻找适合引言每个子章节/段落主题的论文。为每个引言段落推荐 5-10 篇最适合引用的论文；在确保相关度的前提下，优先选择高水平、概括价值高、能支撑宏观背景或关键瓶颈判断的材料。

严格模板：

```text
段落主题 1：1.1章节
支撑材料：RExxx，RExxy

段落主题 2：1.2章节
支撑材料：RExxx，RExxy
```

注意：支撑材料必须使用上传论文清单中的独特论文编号，不要使用普通序号，不要编造不存在的编号。

## 5. 提示词 3：结果合并整理

如果你分批完成文献推荐，请把多批推荐结果合并为同一模板。模板以外的内容不要输出到推荐汇总区：

```text
段落主题 1：1.1章节
支撑材料：RExxx，RExxy

段落主题 2：1.2章节
支撑材料：RExxx，RExxy
```

## 6. 输出包要求

请把结果写入 `OUTPUT_PACKAGE_TEMPLATE/`：

```text
03_outputs/07_section_literature_analysis.md
03_outputs/08_paragraph_outline.md
05_audit/evidence_gap_register.csv
05_audit/online_todo_register.csv
05_audit/LOCAL_AI_TODO.md
ONLINE_AI_OUTPUT_MANIFEST.json
```

后续 C 逐段写作、证据闭环、Zotero 同步验证和事实核查，与普通正文 section 的 Stage4 07/08/09 流程一致。若需要新增文献或发现范文引言缺失，登记为本地 TODO，不要在线上输出中直接假定已经完成 Zotero/PDF/全文读取。
"""


def build_introduction_local_evidence_resolver_prompt(
    *,
    section: str,
    section_title: str,
    topic: str,
    writing_language: str,
    base_prompt: str,
) -> str:
    topic_text = clean_text(topic) or clean_text(section_title) or "the review topic"
    return f"""# ReviewFlow Introduction Step 8 override — local evidence closure

你正在处理 ReviewFlow Stage4 的**引言特殊章节**，不是普通正文 section。

- section: `{section} {section_title}`
- special_section_type: `introduction`
- writing language: `{writing_language}`
- review topic: `{topic_text}`

如果下方通用 Step 8 提示词与本 override 冲突，**本引言 override 优先**。通用提示词中的 MCP 写回、队列核销、Zotero 标签、全文读取和 Step 8/Step 9 边界仍然有效；需要改变的是“文献类型门槛”的解释。

## 引言专用证据规则

1. 引言可以把高质量 review / systematic review / meta-analysis 用作背景综合、领域瓶颈、范围界定、术语框架、争议地图、正文结构预告和范文叙事蓝图。
2. `INTRO_review_library.*`、`INTRO_combined_library_part_*.md`、`INTRO_exemplar_introductions/` 中的顶刊综述，如果标注为 `publication_type=review_article`、`study_type=review_context`、`research_article_priority=context_only_review`，且有 `non_research_justification`，可以作为引言 context/framing evidence；不要仅因为它不是 original research article 就降级、替换或保留 `research_article_type_validation` 阻塞。
3. 引言中的 `core` / `direct` 对 review 可以表示“核心背景/框架/综述定位来源”，不等同于“原创实验、计算、临床或数据证据”。不要把普通正文 section 的 core/direct research-article gate 机械套到这些 review 上。
4. review 不得承载原创实证主张：具体材料性能数值、机制证明、实验/计算方法细节、数据集结论、benchmark 排名或本文后续正文中的原始发现，仍应优先由 original research / methods / dataset/resource paper 或已读全文片段支撑。
5. 如果某条 review 被线上 AI 或 A/B 大纲用来支撑原创实证细节，Step 8 应把它降级为 `context_only`，并补找/核实 original research 来源；若只是用于背景综合或引言叙事框架，则可闭环为引言可用证据。

## Step 8 对引言 review 的闭环标准

对引言 review/context rows，Step 8 重点核实：

- Zotero 同步或人工同步是否完成；
- `normalized_ref_id=[REXXX]`、裸 `REXXX` Zotero tag、`#1` 或 `##1` 等章节标签、`stage4:1`、`AI章节分类记录` 是否一致；
- 范文引言是否已抽取，若文件含 `NEEDS_MANUAL_EXEMPLAR_INTRODUCTION` 则登记本地补全文/补范文任务；
- 若 Step 9 要引用 review 的具体论述，是否已读取摘要、notes、PDF text 或可用 fulltext snippet；
- A/B、register 和 Step 8 报告中是否清楚标明该 review 的用途是 background/synthesis/framing，而不是 original empirical evidence。

## 需要研究型论文的情况

只有当引言段落要写以下内容时，才把 original research / methods / dataset/resource paper 作为优先或强制补充：

- 具体材料体系、实验条件、计算方法或数据集；
- 性能数值、筛选指标、benchmark、定量趋势；
- 机制证明、失效模式、反例、trade-off 的原创证据；
- 后续正文 section 的关键原始发现预告。

## 引言 Step 8 输出要求

`STEP8_EVIDENCE_RESOLUTION_REPORT.md` 中请额外加入一节：

```markdown
## Introduction review/context evidence
| ref_id | source | publication_type | intended_intro_use | original_empirical_claims_allowed | fulltext_or_intro_exemplar_status | step9_citation_allowed | notes |
|---|---|---|---|---|---|---|---|
```

其中 `original_empirical_claims_allowed` 对 review/context 来源通常应为 `no`；`intended_intro_use` 可用 `background_synthesis`、`field_bottleneck`、`scope_framing`、`narrative_blueprint`、`body_preview_context`。

---

{base_prompt.strip()}
"""


def _write_introduction_inputs(
    *,
    sec_dir: Path,
    prefix: str,
    outline_text: str,
    section: str,
    section_title: str,
    sections: dict[str, str],
    project_papers: list[dict[str, Any]],
) -> None:
    inputs = sec_dir / "01_inputs"
    rows = _write_introduction_project_library_snapshot(
        inputs,
        prefix=prefix,
        project_papers=project_papers,
        section=section,
        section_title=section_title,
    )
    outline_lines = [
        f"# Introduction outline context — {section} {section_title}",
        "",
        "This workspace treats the introduction as a special Stage4 section.",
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
        f"# Introduction seed context — {section} {section_title}",
        "",
        "Use the formal RE ids in the filtered project library and the prepared introduction review library. The review library is refreshed by `stage4-prepare-introduction` before online packaging.",
        "",
        "Only project records carrying Zotero section tags such as `#2.1` or `##2.1` are retained here; untagged project records are excluded from the online input pack.",
        "",
        f"Existing project library records: {len(rows)}",
        "",
    ]
    (inputs / f"{prefix}_mcp_seed_context.md").write_text("\n".join(seed_lines), encoding="utf-8")


def _write_introduction_project_library_snapshot(
    inputs: Path,
    *,
    prefix: str,
    project_papers: list[dict[str, Any]],
    section: str,
    section_title: str,
) -> list[dict[str, Any]]:
    all_rows = [_project_paper_to_intro_row(paper) for paper in project_papers]
    rows = [row for row in all_rows if _project_library_row_has_section_tag(row)]
    skipped = len(all_rows) - len(rows)
    pd.DataFrame(rows).to_csv(inputs / f"{prefix}_existing_project_library.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(rows).to_csv(inputs / f"{prefix}_selection.csv", index=False, encoding="utf-8-sig")
    with (inputs / f"{prefix}_existing_project_library.jsonl").open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (inputs / f"{prefix}_papers.jsonl").open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    dois = sorted({clean_text(row.get("DOI", "")) for row in rows if clean_text(row.get("DOI", ""))})
    (inputs / f"{prefix}_existing_dois.txt").write_text("\n".join(dois) + ("\n" if dois else ""), encoding="utf-8")
    report = {
        "section": section,
        "section_title": section_title,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "source_project_records": len(all_rows),
        "retained_section_tagged_records": len(rows),
        "skipped_without_section_tag": skipped,
        "filter_policy": "Retain project records only when they carry Zotero section tags (#x.x direct or ##x.x indirect) or explicit Step06 direct/indirect section fields.",
    }
    (inputs / "INTRO_project_library_filter_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return rows


def _project_paper_to_intro_row(paper: dict[str, Any]) -> dict[str, Any]:
    tags = clean_text(paper.get("Tags") or paper.get("标签") or paper.get("tags"))
    direct_sections = clean_text(paper.get("最直接相关章节") or paper.get("direct_sections"))
    indirect_sections = clean_text(paper.get("间接相关章节") or paper.get("indirect_sections"))
    direct_from_tags, indirect_from_tags = _section_codes_from_tag_text(tags)
    if not direct_sections:
        direct_sections = "; ".join(direct_from_tags)
    if not indirect_sections:
        indirect_sections = "; ".join(indirect_from_tags)
    return {
        "编号": paper.get("编号", ""),
        "ZoteroKey": paper.get("ZoteroKey", ""),
        "DOI": paper.get("DOI", ""),
        "发表年份": paper.get("发表年份", ""),
        "作者": paper.get("作者", ""),
        "标题": paper.get("标题", ""),
        "期刊": paper.get("期刊", ""),
        "Tags": tags,
        "最直接相关章节": direct_sections,
        "间接相关章节": indirect_sections,
        "核心贡献与应用点": clean_text(paper.get("核心贡献与应用点")),
        "Step06分类理由": clean_text(paper.get("Step06分类理由") or paper.get("分类理由")),
        "摘要": paper.get("摘要", ""),
    }


def _write_intro_static_prompt(sec_dir: Path, prefix: str, section: str, title: str, *, topic_text: str, writing_language: str, min_paragraph_refs: int) -> None:
    path = sec_dir / PROMPT_TARGETS["online_roundtrip"].format(prefix=prefix)
    path.write_text(
        build_introduction_online_roundtrip_prompt(
            {
                "section": section,
                "section_title": title,
                "writing_language": writing_language,
                "min_paragraph_refs": min_paragraph_refs,
            },
            phase="AB",
        ).strip()
        + "\n",
        encoding="utf-8",
    )
    prep_prompt = build_introduction_review_prep_prompt(
        section=section,
        section_title=title,
        topic=topic_text,
        writing_language=writing_language,
        max_reviews=80,
    ).strip() + "\n"
    queue_path = sec_dir / "02_ai_prompts" / f"{prefix}_{INTRODUCTION_REVIEW_QUEUE_PROMPT_MARKER}.md"
    queue_path.write_text(prep_prompt, encoding="utf-8")
    # Keep the previous prep filename as a compatibility alias for users who already created workspaces.
    prep_path = sec_dir / "02_ai_prompts" / f"{prefix}_{INTRODUCTION_REVIEW_PREP_PROMPT_MARKER}.md"
    prep_path.write_text(prep_prompt, encoding="utf-8")
    # Keep the older filename as a compatibility alias for existing app/user muscle memory.
    search_path = sec_dir / "02_ai_prompts" / f"{prefix}_{INTRODUCTION_REVIEW_SEARCH_PROMPT_MARKER}.md"
    search_path.write_text(
        build_introduction_review_search_prompt(
            section=section,
            section_title=title,
            topic=topic_text,
            writing_language=writing_language,
            max_reviews=80,
        ).strip()
        + "\n",
        encoding="utf-8",
    )
    reselect_path = sec_dir / "02_ai_prompts" / f"{prefix}_{INTRODUCTION_EXEMPLAR_RESELECT_PROMPT_MARKER}.md"
    reselect_path.write_text(
        build_introduction_exemplar_reselect_prompt(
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
            build_introduction_local_evidence_resolver_prompt(
                section=section,
                section_title=title,
                topic=topic_text,
                writing_language=writing_language,
                base_prompt=base_prompt,
            ).strip()
            + "\n",
            encoding="utf-8",
        )


def _load_manifest(ws: Path) -> dict[str, Any]:
    path = ws / "stage4_manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"Stage4 workspace manifest not found: {path}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Invalid stage4_manifest.json: {path}")
    return payload


def _dedupe_review_entries(entries: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        doi = _normalize_doi(entry.get("doi", ""))
        title = clean_text(entry.get("title"))
        key = (doi or title).lower()
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(entry)
    return out


def _review_rank_key(entry: dict[str, Any], topic: str) -> tuple[int, int, int, int, str]:
    publication = clean_text(entry.get("publication")).casefold()
    journal_rank = 999
    for i, journal in enumerate(TOP_REVIEW_JOURNALS):
        if publication == journal.casefold():
            journal_rank = i
            break
    topic_terms = [t for t in re.split(r"[^A-Za-z0-9]+", topic.lower()) if len(t) >= 4]
    hay = f"{entry.get('title', '')} {entry.get('publication', '')}".lower()
    term_hits = sum(1 for term in topic_terms if term in hay)
    cited = _safe_int(entry.get("citedby_count"))
    year = _safe_int(entry.get("year"))
    return (journal_rank, -term_hits, -cited, -year, clean_text(entry.get("title")))


def _adopt_review_entry_for_intro(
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
    note = _build_intro_review_note(
        ref_id=ref_id,
        section=section,
        section_title=section_title,
        title=title,
        doi=doi,
        query=query,
    )
    tags = _stage4_target_tags(
        section,
        ["AI补充", "AI章节分类记录", "AI引言综述", "stage4:introduction", ref_id],
        relation_to_section="direct",
        core_relevance="core",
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
                "special_section_type": INTRODUCTION_SECTION_TYPE,
                "normalized_ref_id": ref_id,
                "mcp_query": query,
                "source": "scopus_top_review_search",
            },
        },
        root=os.environ.get("REVIEWFLOW_PLAN_QUEUE_DIR") or None,
        source="stage4_introduction_prep",
        profile=os.environ.get("REVIEWFLOW_MCP_PROFILE", "stage4"),
    )
    plan_id = plan_path.stem
    _append_intro_zotero_writeback(ws, {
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
        "special_section_type": INTRODUCTION_SECTION_TYPE,
        "reason": "Introduction top-review corpus preparation before online pack.",
    })
    _upsert_intro_supplement_register(ws, {
        "candidate_id": f"INTRO_REVIEW:{doi or ref_id}",
        "normalized_ref_id": ref_id,
        "paragraph_id": "INTRO",
        "title": title,
        "doi": doi,
        "zotero_key": zotero_key,
        "source": "scopus_top_review_search",
        "publication_type": "review_article",
        "study_type": "review_context",
        "research_article_priority": "context_only_review",
        "non_research_justification": "Introduction background/exemplar review corpus; not used as core experimental evidence.",
        "why_needed": "Build high-level introduction narrative and citation pool from top review journals.",
        "support_claim": "Introduction background, field bottlenecks, scope framing and structure preview.",
        "mcp_query": query,
        "decision": "adopted_for_introduction_context",
        "status": "queued_for_watcher",
        "relation_to_section": "direct",
        "core_relevance": "core",
        "directness": "direct",
        "fulltext_requirement": "recommended_before_step9",
        "must_fetch_before_step9": "no",
        "evidence_access": "scopus_metadata",
        "used_in_current_draft": "no",
        "zotero_plan_id": plan_id,
        "library_ops_plan_id": plan_id,
        "zotero_sync_status": "queued_for_watcher",
        "sync_policy": "auto_sync_by_library_ops_watcher",
        "tags_to_apply": "; ".join(tags),
        "ai_section_note": note,
        "ai_decision": "adopted_for_introduction_context",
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
        "contribution": "Top-review context for introduction background, bottleneck framing, scope positioning, and paragraph-level citation matching.",
        "classification_reason": "Adopted by AI/MCP Scopus top-review search for introduction drafting; queued with ReviewFlow section tags for Zotero synchronization.",
        "abstract": clean_text(entry.get("abstract") or entry.get("description")),
        "scopus_query": query,
    }
    return row, plan_id


def _write_review_library(ws: Path, rows: list[dict[str, str]]) -> tuple[Path, Path, Path]:
    csv_path = ws / INTRODUCTION_REVIEW_LIBRARY_CSV
    jsonl_path = ws / INTRODUCTION_REVIEW_LIBRARY_JSONL
    md_path = ws / INTRODUCTION_REVIEW_LIBRARY_MD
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
        "# Introduction top-review library",
        "",
        "These records were retrieved before the online pack through the local ReviewFlow Scopus/Elsevier route and assigned formal RE ids for Zotero synchronization.",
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


def _read_existing_project_library(ws: Path) -> list[dict[str, str]]:
    matches = sorted((ws / "01_inputs").glob("*_existing_project_library.csv"))
    if not matches:
        return []
    path = matches[0]
    rows: list[dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for raw in csv.DictReader(f):
            tags = clean_text(raw.get("Tags") or raw.get("tags") or raw.get("标签"))
            direct_sections = clean_text(raw.get("最直接相关章节") or raw.get("direct_sections"))
            indirect_sections = clean_text(raw.get("间接相关章节") or raw.get("indirect_sections"))
            direct_from_tags, indirect_from_tags = _section_codes_from_tag_text(tags)
            if not direct_sections:
                direct_sections = "; ".join(direct_from_tags)
            if not indirect_sections:
                indirect_sections = "; ".join(indirect_from_tags)
            normalized = {
                "ref_id": clean_text(raw.get("编号") or raw.get("ref_id")),
                "zotero_key": clean_text(raw.get("ZoteroKey") or raw.get("zotero_key")),
                "title": clean_text(raw.get("标题") or raw.get("title")),
                "authors": clean_text(raw.get("作者") or raw.get("authors")),
                "year": clean_text(raw.get("发表年份") or raw.get("year")),
                "date": clean_text(raw.get("发表年份") or raw.get("date")),
                "publication": clean_text(raw.get("期刊") or raw.get("publication")),
                "doi": _normalize_doi(raw.get("DOI") or raw.get("doi")),
                "eid": "",
                "scopus_id": "",
                "citedby_count": "",
                "document_type": clean_text(raw.get("Item Type") or raw.get("document_type")),
                "openaccess": "",
                "source": "existing_project_library",
                "rank_score": "",
                "library_ops_plan_id": "",
                "zotero_sync_status": "existing_or_unverified",
                "library_origin": "existing_project_library",
                "tags": tags,
                "direct_sections": direct_sections,
                "indirect_sections": indirect_sections,
                "contribution": clean_text(raw.get("核心贡献与应用点") or raw.get("contribution")),
                "classification_reason": clean_text(raw.get("Step06分类理由") or raw.get("分类理由") or raw.get("classification_reason")),
                "abstract": clean_text(raw.get("摘要") or raw.get("abstract") or raw.get("Abstract Note")),
                "scopus_query": "",
            }
            if _combined_project_row_has_section_tag(normalized):
                rows.append(normalized)
    return rows


def _read_review_library_rows(ws: Path) -> list[dict[str, str]]:
    path = ws / INTRODUCTION_REVIEW_LIBRARY_CSV
    if not path.exists():
        return []
    rows: list[dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for raw in csv.DictReader(f):
            rows.append({h: clean_text(raw.get(h, "")) for h in REVIEW_LIBRARY_HEADERS})
    return rows


def _refresh_existing_project_library_from_manifest(ws: Path, manifest: dict[str, Any]) -> None:
    library_file = clean_text(manifest.get("library_file"))
    if not library_file:
        return
    path = Path(library_file).expanduser()
    if not path.exists():
        return
    try:
        project_papers = normalize_library(path, sheet=manifest.get("sheet") or None)
    except Exception:
        return
    prefix = section_prefix(clean_text(manifest.get("section") or "1"))
    _write_introduction_project_library_snapshot(
        ws / "01_inputs",
        prefix=prefix,
        project_papers=project_papers,
        section=clean_text(manifest.get("section") or "1"),
        section_title=clean_text(manifest.get("section_title") or "Introduction"),
    )


def _project_library_row_has_section_tag(row: dict[str, Any]) -> bool:
    if _section_codes_from_text(row.get("最直接相关章节")) or _section_codes_from_text(row.get("间接相关章节")):
        return True
    direct, indirect = _section_codes_from_tag_text(row.get("Tags") or row.get("tags"))
    return bool(direct or indirect)


def _combined_project_row_has_section_tag(row: dict[str, Any]) -> bool:
    if _section_codes_from_text(row.get("direct_sections")) or _section_codes_from_text(row.get("indirect_sections")):
        return True
    direct, indirect = _section_codes_from_tag_text(row.get("tags"))
    return bool(direct or indirect)


def _section_codes_from_tag_text(value: Any) -> tuple[list[str], list[str]]:
    direct: list[str] = []
    indirect: list[str] = []
    for tag in _split_tag_text(value):
        if re.fullmatch(r"#(?!#)\d+(?:\.\d+)*", tag):
            direct.append(tag[1:])
        elif re.fullmatch(r"##\d+(?:\.\d+)*", tag):
            indirect.append(tag[2:])
    return _unique_clean_strings(direct), _unique_clean_strings(indirect)


def _section_codes_from_text(value: Any) -> list[str]:
    text = clean_text(value)
    if not text or text.lower() in {"无", "none", "n/a", "na", "nan", "不相关"}:
        return []
    return _unique_clean_strings(re.findall(r"\b\d+(?:\.\d+)*\b", text))


def _split_tag_text(value: Any) -> list[str]:
    text = clean_text(value)
    if not text:
        return []
    parts = re.split(r"[;,，、|]+", text)
    return [part.strip() for part in parts if part.strip()]


def _unique_clean_strings(values: Iterable[Any]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for value in values:
        text = clean_text(value)
        if not text or text in seen:
            continue
        seen.add(text)
        out.append(text)
    return out


def _read_combined_library_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return [{k: clean_text(v) for k, v in row.items()} for row in csv.DictReader(f)]


def _read_json_object(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        obj = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return obj if isinstance(obj, dict) else {}


def _write_combined_library(ws: Path, project_rows: list[dict[str, str]], review_rows: list[dict[str, str]]) -> tuple[Path, Path, Path, list[Path]]:
    csv_path = ws / INTRODUCTION_COMBINED_LIBRARY_CSV
    jsonl_path = ws / INTRODUCTION_COMBINED_LIBRARY_JSONL
    md_path = ws / INTRODUCTION_COMBINED_LIBRARY_MD
    for old in csv_path.parent.glob(INTRODUCTION_COMBINED_LIBRARY_PART_GLOB):
        old.unlink()
    by_key: dict[str, dict[str, str]] = {}

    def key_for(row: dict[str, str]) -> str:
        return (row.get("doi") or row.get("ref_id") or row.get("title") or "").strip().lower()

    def merge_row(existing: dict[str, str], incoming: dict[str, str]) -> dict[str, str]:
        merged = dict(existing)
        for header in REVIEW_LIBRARY_HEADERS:
            value = clean_text(incoming.get(header, ""))
            if not value:
                continue
            if header == "library_origin" and merged.get(header) and value not in merged[header].split(";"):
                merged[header] = merged[header] + ";" + value
            elif header == "source" and merged.get(header) and value not in merged[header].split(";"):
                merged[header] = merged[header] + ";" + value
            elif not merged.get(header) or header in {"library_ops_plan_id", "zotero_sync_status", "scopus_query"}:
                merged[header] = value
        return merged

    for row in project_rows + review_rows:
        if row.get("library_origin") == "existing_project_library" and not _combined_project_row_has_section_tag(row):
            continue
        key = key_for(row)
        if not key:
            continue
        normalized = {h: clean_text(row.get(h, "")) for h in REVIEW_LIBRARY_HEADERS}
        existing = by_key.get(key)
        by_key[key] = merge_row(existing, normalized) if existing else normalized

    rows = sorted(by_key.values(), key=lambda row: _combined_library_sort_key(row))
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=REVIEW_LIBRARY_HEADERS)
        writer.writeheader()
        writer.writerows(rows)
    with jsonl_path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    context_files = _write_combined_library_context_parts(ws, rows)
    lines = [
        "# Introduction combined library",
        "",
        "This is the upload-facing filtered library index for introduction writing.",
        "",
        "Detailed records with abstracts are split into the following seed-context files, 100 records per file:",
        "",
    ]
    lines.extend(f"- `{p.name}`" for p in context_files)
    lines.extend([
        "",
        "Filtering policy: existing project records are included only when they carry Zotero section tags such as `#2.1` or `##2.1` (or equivalent Step06 direct/indirect section fields). Untagged project records are excluded as irrelevant for introduction drafting. Newly retrieved top-review records are included after AI/MCP adoption and queued Zotero synchronization.",
        "",
        "| ref_id | origin | year | publication | title | doi | zotero_sync_status |",
        "|---|---|---:|---|---|---|---|",
    ])
    for row in rows:
        lines.append(
            "| {ref} | {origin} | {year} | {pub} | {title} | {doi} | {status} |".format(
                ref=_md_cell(row.get("ref_id")),
                origin=_md_cell(row.get("library_origin")),
                year=_md_cell(row.get("year")),
                pub=_md_cell(row.get("publication")),
                title=_md_cell(row.get("title")),
                doi=_md_cell(row.get("doi")),
                status=_md_cell(row.get("zotero_sync_status")),
            )
        )
    md_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return csv_path, jsonl_path, md_path, context_files


def _write_combined_library_context_parts(ws: Path, rows: list[dict[str, str]], *, batch_size: int = INTRODUCTION_COMBINED_LIBRARY_BATCH_SIZE) -> list[Path]:
    inputs = ws / "01_inputs"
    out: list[Path] = []
    total = len(rows)
    if total == 0:
        path = inputs / "INTRO_combined_library_part_001.md"
        path.write_text(
            "# Introduction combined library part 001\n\nNo section-tagged project records or adopted review records were available. Run Zotero library table sync and introduction review queueing before making the online pack.\n",
            encoding="utf-8",
        )
        return [path]
    for idx, start in enumerate(range(0, total, batch_size), start=1):
        batch = rows[start : start + batch_size]
        path = inputs / f"INTRO_combined_library_part_{idx:03d}.md"
        lines = [
            f"# Introduction combined library part {idx:03d}",
            "",
            f"Records {start + 1}-{start + len(batch)} of {total}.",
            "",
            "Use these records like ordinary Stage4 MCP seed context. Formal citations must use the listed `[REXXX]`; abstracts and Step06/section-tag fields are provided for literature analysis and paragraph outline construction.",
            "",
            "## Records",
            "",
        ]
        for row in batch:
            lines.append(_format_intro_combined_library_record(row))
        path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
        out.append(path)
    return out


def _format_intro_combined_library_record(row: dict[str, str]) -> str:
    abstract = clean_text(row.get("abstract", ""))
    if len(abstract) > 1600:
        abstract = abstract[:1600].rstrip() + " ..."
    tags = clean_text(row.get("tags"))
    direct_sections = clean_text(row.get("direct_sections"))
    indirect_sections = clean_text(row.get("indirect_sections"))
    return f"""### {row.get('ref_id', '')}｜{row.get('library_origin', '')}｜{row.get('title', '')}
- ZoteroKey: {row.get('zotero_key', '')}
- DOI: {row.get('doi', '')}
- Year: {row.get('year', '')}
- Authors: {row.get('authors', '')}
- Journal: {row.get('publication', '')}
- Document type: {row.get('document_type', '')}
- Zotero tags: {tags}
- Direct sections: {direct_sections}
- Indirect sections: {indirect_sections}
- Contribution/application point: {row.get('contribution', '')}
- Classification/adoption reason: {row.get('classification_reason', '')}
- Zotero sync status: {row.get('zotero_sync_status', '')}
- Abstract: {abstract}
"""


def _combined_library_sort_key(row: dict[str, str]) -> tuple[int, tuple[Any, ...], str]:
    origin = row.get("library_origin", "")
    review_rank = 0 if "scopus_top_review" in origin else 1
    ref = row.get("ref_id", "")
    return (review_rank, _section_sort_key(ref), row.get("title", ""))


def _write_merged_body_sections(ws: Path, *, body_root: Path) -> Path:
    out = ws / INTRODUCTION_MERGED_BODY_MD
    sections: list[tuple[tuple[Any, ...], str, str, Path, str]] = []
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
            if is_introduction_manifest(manifest):
                continue
            section = clean_text(manifest.get("section") or child.name)
            title = clean_text(manifest.get("section_title"))
            draft = child / OUTPUT_TARGETS["09_section_draft"]
            text = ""
            source = draft
            if draft.exists():
                text = draft.read_text(encoding="utf-8", errors="ignore").strip()
            if not _meaningful_body_text(text):
                para_dir = child / "03_outputs" / "09_paragraphs"
                parts = []
                if para_dir.exists():
                    for p in sorted(para_dir.glob("P*.md")):
                        t = p.read_text(encoding="utf-8", errors="ignore").strip()
                        if _meaningful_body_text(t):
                            parts.append(t)
                text = "\n\n".join(parts)
                source = para_dir
            if _meaningful_body_text(text):
                sections.append((_section_sort_key(section), section, title, source, text))
    lines = [
        "# Merged body sections for introduction writing",
        "",
        "This file concatenates completed Stage4 body section drafts so the introduction can preview the paper's actual content without drifting from later sections.",
        "",
    ]
    if not sections:
        lines.extend([
            "> No completed body section drafts were found. The online AI should rely on the outline and mark this as a local TODO if body continuity cannot be judged.",
            "",
        ])
    for _, section, title, source, text in sorted(sections, key=lambda item: item[0]):
        rel_source = _safe_rel(source, body_root)
        lines.extend([f"## {section} {title}".strip(), "", f"_Source: `{rel_source}`_", "", text.strip(), ""])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return out


def _selected_exemplar_rows(ws: Path, rows: list[dict[str, str]]) -> list[dict[str, str]]:
    selection_file = ws / INTRODUCTION_EXEMPLAR_SELECTION_JSON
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


def _parse_exemplar_selection_requests(*, selections_json: str, dois_csv: str) -> list[dict[str, Any]]:
    raw = clean_text(selections_json)
    requests: list[dict[str, Any]] = []
    if raw:
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"selections_json must be valid JSON: {exc}") from exc
        if isinstance(payload, dict):
            payload = payload.get("selected_exemplars") or payload.get("selections") or payload.get("items") or []
        if not isinstance(payload, list):
            raise ValueError("selections_json must be a JSON list or an object containing selected_exemplars/selections/items.")
        for item in payload:
            if isinstance(item, dict):
                requests.append(item)
            else:
                requests.append({"doi": clean_text(item)})
    if dois_csv.strip():
        requests.extend({"doi": clean_text(x)} for x in dois_csv.split(",") if clean_text(x))
    return requests


def _match_review_row(rows: list[dict[str, str]], request: dict[str, Any]) -> dict[str, str] | None:
    wanted_doi = _normalize_doi(request.get("doi", ""))
    wanted_ref = clean_text(request.get("ref_id") or request.get("reference_id")).upper()
    wanted_plan = clean_text(request.get("library_ops_plan_id") or request.get("plan_id"))
    wanted_title = _title_key(clean_text(request.get("title")))
    for row in rows:
        if wanted_doi and _normalize_doi(row.get("doi", "")) == wanted_doi:
            return row
        if wanted_ref and clean_text(row.get("ref_id")).upper() == wanted_ref:
            return row
        if wanted_plan and clean_text(row.get("library_ops_plan_id")) == wanted_plan:
            return row
        if wanted_title and _title_key(row.get("title", "")) == wanted_title:
            return row
    return None


def _review_row_key(row: dict[str, str]) -> str:
    return _normalize_doi(row.get("doi", "")) or clean_text(row.get("ref_id")) or _title_key(row.get("title", ""))


def _title_key(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", clean_text(title).casefold())


def _write_exemplar_introductions(ws: Path, rows: list[dict[str, str]], *, client: Any, fetch_fulltext: bool) -> list[Path]:
    out_dir = ws / INTRODUCTION_EXEMPLAR_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("EXEMPLAR_*_introduction.md"):
        old.unlink()
    current_todo_ids = {
        f"INTRO_EXEMPLAR_{idx}_{row.get('ref_id') or f'EX{idx}'}"
        for idx, row in enumerate(rows, start=1)
    }
    _mark_stale_intro_exemplar_todos(ws, current_todo_ids)
    files: list[Path] = []
    for idx, row in enumerate(rows, start=1):
        ref_id = row.get("ref_id") or f"EX{idx}"
        out = out_dir / f"EXEMPLAR_{idx}_{ref_id}_introduction.md"
        doi = row.get("doi") or ""
        todo_id = f"INTRO_EXEMPLAR_{idx}_{ref_id}"
        intro_text, status = _extract_exemplar_introduction_text(row, client=client, fetch_fulltext=fetch_fulltext)
        body = [
            f"# Exemplar introduction {idx}: {ref_id}",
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
        if intro_text:
            body.extend(["## Introduction Text", "", intro_text.strip(), ""])
            _append_intro_online_todo(ws, {
                "todo_id": todo_id,
                "paragraph_id": "INTRO",
                "todo_type": "exemplar_introduction_fulltext",
                "target_ref_or_doi": doi or ref_id,
                "title": row.get("title", ""),
                "reason": "Exemplar introduction section extracted and ready for online blueprint analysis.",
                "required_local_tool": "resolved_by_prepare_introduction_materials",
                "blocking_level": "not_required",
                "status": "resolved",
                "resolved_file": str(out.relative_to(ws)),
            })
        else:
            fetch_plan_id = _queue_exemplar_fulltext_fetch(ws, row)
            body.extend([
                "> [NEEDS_MANUAL_EXEMPLAR_INTRODUCTION]",
                "> ReviewFlow could not automatically extract this article's introduction. Before final introduction drafting, supply the introduction text/PDF locally or replace this exemplar with an extracted one.",
                "",
            ])
            if fetch_plan_id:
                body.extend([
                    f"- Fulltext fetch plan queued: `{fetch_plan_id}`",
                    "- Next: wait for the library-ops watcher, then click `2I, 准备引言材料` again.",
                    "",
                ])
            _append_intro_online_todo(ws, {
                "todo_id": todo_id,
                "paragraph_id": "INTRO",
                "todo_type": "exemplar_introduction_fulltext",
                "target_ref_or_doi": doi or ref_id,
                "title": row.get("title", ""),
                "reason": "Need the actual introduction section for exemplar analysis before final introduction writing.",
                "required_local_tool": "library_ops_watcher_fulltext_fetch_then_prepare_introduction_again" if fetch_plan_id else "zotero_fetch_include_pdf_text_or_manual_exemplar_intro_supply",
                "blocking_level": "recommended_before_step9",
                "status": "waiting_for_watcher" if fetch_plan_id else "open",
                "related_plan_id": fetch_plan_id,
                "next_action": "Wait for watcher/fulltext fetch, then click 2I, 准备引言材料 again." if fetch_plan_id else "Supply a readable PDF/fulltext or choose another exemplar.",
                "ui_primary_action": "watcher_or_ai" if fetch_plan_id else "manual_pdf",
            })
        out.write_text("\n".join(body).strip() + "\n", encoding="utf-8")
        files.append(out)
    return files


def _extract_exemplar_introduction_text(row: dict[str, str], *, client: Any, fetch_fulltext: bool) -> tuple[str, str]:
    if not fetch_fulltext:
        return "", "not_fetched"
    doi = row.get("doi") or ""
    status_parts: list[str] = []
    if doi and hasattr(client, "article_by_doi"):
        try:
            payload = client.article_by_doi(doi, max_chars=160000)
            intro = _extract_introduction_section(str(payload.get("text") or ""), title=row.get("title", ""))
            if intro:
                return intro, "extracted_from_publisher_fulltext"
            status_parts.append("publisher_fulltext_found_intro_not_detected")
        except Exception as exc:
            status_parts.append(f"publisher_fulltext_failed:{type(exc).__name__}")

    item_key = clean_text(row.get("zotero_key"))
    try:
        if not item_key and doi:
            found = find_item_by_doi(doi)
            item_key = clean_text(((found or {}).get("metadata") or {}).get("zotero_key"))
        if item_key:
            ctx = fetch_item_context(item_key, include_pdf_text=True, max_chars=180000, max_pages=40)
            texts: list[str] = []
            for att in ctx.get("attachments") or []:
                if isinstance(att, dict) and str(att.get("pdf_text") or "").strip():
                    texts.append(str(att.get("pdf_text") or ""))
            for text in texts:
                intro = _extract_introduction_section(text, title=row.get("title", ""))
                if intro:
                    return intro, "extracted_from_zotero_pdf"
            if texts:
                status_parts.append("zotero_pdf_text_found_intro_not_detected")
            else:
                status_parts.append("zotero_item_found_no_pdf_text")
        else:
            status_parts.append("zotero_item_not_found")
    except Exception as exc:
        status_parts.append(f"zotero_pdf_extract_failed:{type(exc).__name__}")

    return "", ";".join(status_parts) if status_parts else "fulltext_not_available"


def _queue_exemplar_fulltext_fetch(ws: Path, row: dict[str, str]) -> str:
    doi = _normalize_doi(row.get("doi", ""))
    title = clean_text(row.get("title"))
    if not doi:
        return ""
    existing = _pending_exemplar_fulltext_plan_id(doi)
    if existing:
        return existing
    manifest = _load_manifest(ws)
    section = clean_text(manifest.get("section") or ws.name)
    collection = clean_text(manifest.get("target_collection")) or os.environ.get("REVIEWFLOW_TARGET_COLLECTION") or os.environ.get("REVIEWFLOW_ZOTERO_COLLECTION") or ""
    ref_id = clean_text(row.get("ref_id"))
    tags = _stage4_target_tags(
        section,
        ["AI引言综述", "stage4:introduction", ref_id],
        relation_to_section="direct",
        core_relevance="core",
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
                    "special_section_type": INTRODUCTION_SECTION_TYPE,
                    "ref_id": ref_id,
                    "purpose": "introduction_exemplar_fulltext",
                },
            },
            source="stage4_introduction",
            profile="local",
        )
    except Exception:
        return ""
    return plan_path.stem


def _pending_exemplar_fulltext_plan_id(doi: str) -> str:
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


def _publisher_hint_for_exemplar(row: dict[str, str]) -> str:
    publication = clean_text(row.get("publication")).lower()
    doi = _normalize_doi(row.get("doi", ""))
    if "nature" in publication or doi.startswith("10.1038/"):
        return "nature"
    if "joule" in publication or doi.startswith("10.1016/"):
        return "sciencedirect"
    if "acs" in publication or doi.startswith("10.1021/"):
        return "acs"
    if "wiley" in publication or doi.startswith("10.1002/"):
        return "wiley"
    return publication or "auto"


def _metadata_from_entry(entry: dict[str, Any]) -> dict[str, Any]:
    doi = _normalize_doi(entry.get("doi", ""))
    fields = {
        "title": clean_text(entry.get("title")),
        "DOI": doi,
        "date": clean_text(entry.get("date") or entry.get("year")),
        "publicationTitle": clean_text(entry.get("publication")),
        "url": f"https://doi.org/{doi}" if doi else "",
        "abstractNote": clean_text(entry.get("abstract") or entry.get("description")),
    }
    return {"itemType": "journalArticle", "fields": fields, "creators": _creators_from_entry(entry), "source": clean_text(entry.get("source") or "scopus")}


def _enrich_review_entry_metadata(client: Any, entry: dict[str, Any]) -> dict[str, Any]:
    """Fill review rows with Abstract Retrieval metadata before queueing Zotero sync.

    Scopus search results often contain only the first author and no abstract.
    The Abstract Retrieval endpoint is much richer and prevents half-empty
    Zotero records when watcher applies ingest_candidate plans.
    """
    enriched = dict(entry)
    if not hasattr(client, "scopus_abstract"):
        return enriched
    identifiers = [
        ("doi", _normalize_doi(enriched.get("doi", ""))),
        ("eid", clean_text(enriched.get("eid"))),
        ("scopus_id", clean_text(enriched.get("scopus_id"))),
    ]
    for identifier_type, identifier in identifiers:
        if not identifier:
            continue
        try:
            payload = client.scopus_abstract(identifier, identifier_type=identifier_type)
        except Exception:
            continue
        meta = _metadata_from_scopus_abstract_payload(payload)
        if not meta:
            continue
        for key in ("title", "year", "date", "publication", "doi", "eid", "scopus_id", "document_type", "openaccess"):
            if clean_text(meta.get(key)) and not clean_text(enriched.get(key)):
                enriched[key] = clean_text(meta.get(key))
        if clean_text(meta.get("abstract")) and not clean_text(enriched.get("abstract") or enriched.get("description")):
            enriched["abstract"] = clean_text(meta.get("abstract"))
        if clean_text(meta.get("authors")):
            enriched["authors"] = clean_text(meta.get("authors"))
        if meta.get("creators"):
            enriched["creators"] = meta["creators"]
        enriched["metadata_source"] = "scopus_abstract"
        return enriched
    return enriched


def _metadata_from_scopus_abstract_payload(payload: dict[str, Any]) -> dict[str, Any]:
    response = payload.get("abstracts-retrieval-response") if isinstance(payload, dict) else {}
    if not isinstance(response, dict):
        response = payload if isinstance(payload, dict) else {}
    core = response.get("coredata") if isinstance(response.get("coredata"), dict) else {}
    authors_obj = response.get("authors") if isinstance(response.get("authors"), dict) else {}
    raw_authors = authors_obj.get("author") or response.get("author") or []
    creators = _creators_from_scopus_authors(raw_authors)
    author_names = _creator_names(creators)
    title = _first_metadata_value(core.get("dc:title") or core.get("title"))
    cover_date = _first_metadata_value(core.get("prism:coverDate") or core.get("coverDate") or core.get("date"))
    doi = _normalize_doi(_first_metadata_value(core.get("prism:doi") or core.get("doi")))
    scopus_id = _first_metadata_value(core.get("dc:identifier") or core.get("scopus-id"))
    if scopus_id.startswith("SCOPUS_ID:"):
        scopus_id = scopus_id.split(":", 1)[1]
    return {
        "title": clean_text(title),
        "authors": "; ".join(author_names),
        "creators": creators,
        "year": clean_text(cover_date)[:4],
        "date": clean_text(cover_date),
        "publication": clean_text(_first_metadata_value(core.get("prism:publicationName") or core.get("source-title"))),
        "doi": doi,
        "eid": clean_text(_first_metadata_value(core.get("eid"))),
        "scopus_id": clean_text(scopus_id),
        "document_type": clean_text(_first_metadata_value(core.get("subtypeDescription") or core.get("subtype"))),
        "openaccess": clean_text(_first_metadata_value(core.get("openaccess"))),
        "abstract": clean_text(_first_metadata_value(core.get("dc:description") or core.get("description") or core.get("abstract"))),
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
    return str(value)


def _creators_from_entry(entry: dict[str, Any]) -> list[dict[str, str]]:
    creators = entry.get("creators")
    if isinstance(creators, list) and creators:
        return [c for c in creators if isinstance(c, dict)]
    return _creators_from_author_text(clean_text(entry.get("authors")))


def _creators_from_scopus_authors(raw_authors: Any) -> list[dict[str, str]]:
    if raw_authors is None:
        return []
    authors = raw_authors if isinstance(raw_authors, list) else [raw_authors]
    creators: list[dict[str, str]] = []
    for author in authors:
        if not isinstance(author, dict):
            creators.extend(_creators_from_author_text(clean_text(author)))
            continue
        preferred = author.get("preferred-name") if isinstance(author.get("preferred-name"), dict) else {}
        surname = clean_text(author.get("ce:surname") or author.get("surname") or preferred.get("ce:surname") or preferred.get("surname"))
        given = clean_text(author.get("ce:given-name") or author.get("given-name") or author.get("given") or preferred.get("ce:given-name") or preferred.get("given-name"))
        indexed = clean_text(author.get("ce:indexed-name") or author.get("indexed-name") or author.get("name"))
        if surname or given:
            creators.append({"creatorType": "author", "firstName": given, "lastName": surname or indexed})
        elif indexed:
            creators.append({"creatorType": "author", "name": indexed})
    return creators


def _creators_from_author_text(authors: str) -> list[dict[str, str]]:
    text = clean_text(authors)
    if not text:
        return []
    parts = [p.strip() for p in re.split(r"\s*;\s*|\s+\band\b\s+", text) if p.strip()]
    creators: list[dict[str, str]] = []
    for part in parts:
        if "," in part:
            last, first = [x.strip() for x in part.split(",", 1)]
            creators.append({"creatorType": "author", "firstName": first, "lastName": last})
        else:
            creators.append({"creatorType": "author", "name": part})
    return creators


def _creator_names(creators: list[dict[str, str]]) -> list[str]:
    names: list[str] = []
    for creator in creators:
        if creator.get("name"):
            names.append(clean_text(creator.get("name")))
        else:
            name = clean_text(" ".join([creator.get("firstName", ""), creator.get("lastName", "")]))
            if name:
                names.append(name)
    return names


def _build_intro_review_note(*, ref_id: str, section: str, section_title: str, title: str, doi: str, query: str) -> str:
    return "\n".join(
        [
            f"ReviewFlow introduction review corpus",
            f"Reference ID: {ref_id}",
            f"Section: {section} {section_title}",
            f"Title: {title}",
            f"DOI: {doi}",
            f"Scopus query: {query}",
            "Role: high-level introduction background, bottleneck framing, narrative exemplar selection, or paragraph-level citation pool.",
            "Evidence caution: review articles are context/background sources unless later verified for a specific claim.",
        ]
    )


def _append_intro_zotero_writeback(ws: Path, payload: dict[str, Any]) -> None:
    path = ws / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(payload, ensure_ascii=False) + "\n")


def _upsert_intro_supplement_register(ws: Path, row: dict[str, Any]) -> None:
    path = ws / AUDIT_TARGETS["supplement_candidate_register"]
    _upsert_csv_row(path, row, key_fields=["doi", "normalized_ref_id", "library_ops_plan_id"])


def _append_intro_online_todo(ws: Path, row: dict[str, Any]) -> None:
    path = ws / AUDIT_TARGETS["online_todo_register"]
    _upsert_csv_row(path, row, key_fields=["todo_id", "target_ref_or_doi"])


def _mark_stale_intro_exemplar_todos(ws: Path, current_todo_ids: set[str]) -> None:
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
        if not todo_id.startswith("INTRO_EXEMPLAR_") or todo_id in current_todo_ids:
            continue
        if clean_text(row.get("status")).lower() in {"resolved", "obsolete"}:
            continue
        row["status"] = "obsolete"
        row["blocking_level"] = "not_required"
        row["resolution_note"] = "Replaced by the current INTRO_EXEMPLAR_SELECTION.json exemplar set."
        changed = True
    if not changed:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def _upsert_csv_row(path: Path, row: dict[str, Any], *, key_fields: list[str]) -> None:
    headers: list[str] = []
    rows: list[dict[str, str]] = []
    if path.exists():
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            headers = list(reader.fieldnames or [])
            rows = [dict(r) for r in reader]
    for key in row:
        if key not in headers:
            headers.append(key)
    if not headers:
        headers = list(row)
    clean_row = {h: clean_text(row.get(h, "")) for h in headers}
    match_idx: int | None = None
    for i, existing in enumerate(rows):
        if any(clean_text(existing.get(k)) and clean_text(existing.get(k)) == clean_text(clean_row.get(k)) for k in key_fields):
            match_idx = i
            break
    if match_idx is None:
        rows.append(clean_row)
    else:
        merged = dict(rows[match_idx])
        merged.update({k: v for k, v in clean_row.items() if v or not merged.get(k)})
        rows[match_idx] = merged
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def _append_intro_action_log(ws: Path, phase: str, action: str, *, target: str = "", reason: str = "", output_file_or_plan_id: str = "", human_review: str = "not_required") -> None:
    path = ws / AUDIT_TARGETS["ai_action_log"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("# AI action log\n\n| time | phase | action | target | reason | output_file_or_plan_id | human_review |\n|---|---|---|---|---|---|---|\n", encoding="utf-8")
    with path.open("a", encoding="utf-8") as f:
        f.write(
            "| {time} | {phase} | {action} | {target} | {reason} | {out} | {review} |\n".format(
                time=datetime.now().isoformat(timespec="seconds"),
                phase=_md_cell(phase),
                action=_md_cell(action),
                target=_md_cell(target),
                reason=_md_cell(reason),
                out=_md_cell(output_file_or_plan_id),
                review=_md_cell(human_review),
            )
        )


@contextmanager
def _stage4_root_env(root: Path):
    old = os.environ.get("REVIEWFLOW_STAGE4_ROOT")
    os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(root.resolve())
    try:
        yield
    finally:
        if old is None:
            os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)
        else:
            os.environ["REVIEWFLOW_STAGE4_ROOT"] = old


def _extract_introduction_section(text: str, *, max_chars: int = 24000, title: str = "") -> str:
    if not text:
        return ""
    normalized = re.sub(r"\r\n?", "\n", text)
    start_match = re.search(r"(?im)^\s*(?:\d+[\.\)]\s*)?introduction\s*$", normalized)
    if not start_match:
        fallback = _extract_headerless_review_introduction(normalized, title=title, max_chars=max_chars)
        if fallback:
            return fallback
    if not start_match:
        start_match = re.search(r"(?im)\bIntroduction\b", normalized)
    if not start_match:
        return ""
    start = start_match.end()
    rest = normalized[start:]
    end_match = re.search(r"(?m)^\s*(?:2|II)[\.\)]?\s+[A-Z][^\n]{2,120}\s*$", rest)
    if not end_match:
        end_match = re.search(r"(?m)^\s*(?:abstract|keywords|references|acknowledg(?:e)?ments)\s*$", rest, flags=re.I)
    chunk = rest[: end_match.start()] if end_match else rest[:max_chars]
    chunk = re.sub(r"\n{3,}", "\n\n", chunk).strip()
    return chunk[:max_chars].strip()


def _extract_headerless_review_introduction(text: str, *, title: str = "", max_chars: int = 24000) -> str:
    """Fallback for review PDFs where the opening narrative has no Introduction heading."""
    normalized = re.sub(r"\r\n?", "\n", text)
    page1 = re.search(r"\[PDF page 1\]\s*", normalized)
    start = page1.end() if page1 else 0
    body = normalized[start:]
    parts: list[str] = []
    title_match = _find_loose_title_match(body, title)
    if title_match and title_match.start() > 400:
        parts.append(body[: title_match.start()].strip())
        page2 = re.search(r"\[PDF page 2\]\s*", body[title_match.end() :])
        if page2:
            continuation = body[title_match.end() + page2.end() :]
        else:
            continuation = body[title_match.end() :]
    else:
        continuation = body
    end_match = re.search(
        r"(?im)^\s*(?:2|II)[\.\)]?\s+[A-Z][^\n]{2,120}\s*$|^\s*(?:Interfaces in SSBs|Interface models|Background and scope|Scope and organization)\s*$",
        continuation,
    )
    if end_match:
        parts.append(continuation[: end_match.start()].strip())
    elif not parts:
        return ""
    elif continuation:
        parts.append(continuation[:max_chars].strip())
    chunk = "\n\n".join(part for part in parts if part)
    chunk = _strip_pdf_extraction_noise(chunk)
    return chunk[:max_chars].strip()


def _find_loose_title_match(text: str, title: str) -> re.Match[str] | None:
    clean_title = clean_text(title)
    if not clean_title:
        return None
    escaped = re.escape(clean_title)
    pattern = escaped.replace(r"\ ", r"\s+")
    match = re.search(pattern, text, flags=re.I)
    if match:
        return match
    words = [re.escape(w) for w in re.findall(r"[A-Za-z0-9]+", clean_title)[:8]]
    if len(words) < 4:
        return None
    return re.search(r"\s+".join(words), text, flags=re.I)


def _strip_pdf_extraction_noise(text: str) -> str:
    lines: list[str] = []
    for line in text.splitlines():
        s = line.strip()
        if not s:
            lines.append("")
            continue
        low = s.casefold()
        if re.fullmatch(r"\[PDF page \d+\]", s):
            continue
        if low in {"reviews", "review"}:
            continue
        if "www.nature.com" in low or "nature reviews" in low or "joule " in low:
            continue
        lines.append(line.rstrip())
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned).strip()
    return cleaned


def _meaningful_body_text(text: str) -> bool:
    stripped = clean_text(text)
    if not stripped:
        return False
    if PLACEHOLDER_MARKER in stripped and len(stripped) < 500:
        return False
    return True


def _section_sort_key(section: str) -> tuple[Any, ...]:
    parts: list[Any] = []
    for part in re.split(r"([0-9]+)", section):
        if not part:
            continue
        parts.append(int(part) if part.isdigit() else part)
    return tuple(parts)


def _normalize_doi(value: Any) -> str:
    text = clean_text(value)
    text = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", text, flags=re.I)
    text = re.sub(r"^doi:\s*", "", text, flags=re.I).strip()
    return text if re.match(r"^10\.\d{4,9}/\S+$", text, flags=re.I) else ""


def _safe_int(value: Any) -> int:
    try:
        return int(float(clean_text(value) or 0))
    except Exception:
        return 0


def _safe_rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except Exception:
        return str(path)


def _md_cell(value: Any) -> str:
    return clean_text(value).replace("|", "\\|")


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        s = clean_text(line.lstrip("# "))
        if s:
            return s
    return ""
