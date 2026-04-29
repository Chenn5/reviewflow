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
    "human_review_checklist": "05_audit/human_review_checklist.md",
}

PROMPT_TARGETS = {
    "master": "02_ai_prompts/{prefix}_AI_MASTER_PROMPT.md",
    "step07": "02_ai_prompts/{prefix}_07_SECTION_ANALYSIS_PROMPT.md",
    "step08": "02_ai_prompts/{prefix}_08_PARAGRAPH_OUTLINE_PROMPT.md",
    "step09": "02_ai_prompts/{prefix}_09_PARAGRAPH_WRITING_PROMPT_TEMPLATE.md",
    "protocol": "02_ai_prompts/{prefix}_MCP_ZOTERO_PROTOCOL.md",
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
            "write_audit": ["stage4_append_audit_row", "stage4_append_action_log", "stage4_append_zotero_writeback_plan"],
            "ai_decision_and_auto_sync": ["stage4_accept_supplement_for_draft", "stage4_request_fulltext_for_draft", "stage4_mark_fulltext_used"],
            "refresh": "stage4_refresh_progress",
            "security": "restricted to REVIEWFLOW_STAGE4_ROOT and this section workspace; no arbitrary path writes",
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
                "Zotero同步队列中": pending.get("pending_zotero_writeback_plans", 0),
                "最后刷新": progress.get("updated_at", ""),
            }
        )
    out = out_root / "stage4_sections_index.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig")
    return out


OPEN_QUEUE_STATUSES = {"", "open", "pending", "proposed", "candidate", "requested", "planned", "plan_created", "todo", "needs_action", "needs_review", "queued", "queued_for_watcher", "watcher_queued", "in_progress", "auto_sync_pending"}
RESOLVED_QUEUE_STATUSES = {"resolved", "closed", "done", "fetched", "downloaded", "available", "used", "used_in_current_draft", "accepted_for_draft", "synced", "applied"}
REJECTED_QUEUE_STATUSES = {"rejected", "reject", "duplicate", "deferred", "defer", "not_needed", "failed", "error"}


def summarize_stage4_queues(section_dir: str | Path) -> dict[str, Any]:
    """Summarise evidence gaps, fulltext requests, supplemental papers and Zotero writeback plans.

    AI, not the user, decides during A/B/C whether a candidate is adopted for
    the current draft. Proposed rows are not evidence. Adopted supplemental
    papers are automatically queued for Zotero sync through library-ops watcher.
    """
    sec_dir = Path(section_dir)
    audit = sec_dir / "05_audit"
    zplan = sec_dir / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl"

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

    writeback_rows = _read_jsonl_objects(zplan)
    writeback_pending: list[dict[str, Any]] = []
    writeback_synced: list[dict[str, Any]] = []
    writeback_rejected: list[dict[str, Any]] = []
    for obj in writeback_rows:
        plan_status = _library_ops_effective_status(obj.get("library_ops_plan_id") or obj.get("plan_id") or obj.get("zotero_plan_id") or "")
        status = _queue_status(obj.get("status", ""))
        if plan_status in {"synced", "applied"} or status == "resolved":
            writeback_synced.append(obj)
        elif plan_status == "failed" or status == "rejected":
            writeback_rejected.append(obj)
        else:
            writeback_pending.append(obj)

    pending_work = {
        "open_evidence_gaps": len(evidence_open),
        "proposed_supplements": len(supplement_proposed),
        "accepted_or_used_supplements_pending_zotero": len(supplement_accepted) + len(supplement_used),
        "pending_fulltext_requests": len(fulltext_pending),
        "pending_zotero_writeback_plans": len(writeback_pending),
    }
    needs_attention = any(v > 0 for v in pending_work.values())
    if needs_attention:
        attention_text = (
            f"待处理：证据缺口 {pending_work['open_evidence_gaps']}；"
            f"补文献AI未决/待查 {pending_work['proposed_supplements']}；"
            f"补文献已采用同步中 {pending_work['accepted_or_used_supplements_pending_zotero']}；"
            f"全文请求/获取中 {pending_work['pending_fulltext_requests']}；"
            f"Zotero同步队列中 {pending_work['pending_zotero_writeback_plans']}。"
        )
    else:
        attention_text = "当前没有待处理的证据缺口、AI未决补文献、全文请求或 Zotero 同步队列。"

    return {
        "policy": "AI decides adoption during A/B/C. Proposed rows are not evidence; adopted supplemental papers are queued to library-ops watcher for automatic Zotero sync.",
        "needs_attention": needs_attention,
        "attention_text": attention_text,
        "pending_work": pending_work,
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
            "file": "05_audit/fulltext_request_register.csv",
        },
        "zotero_writeback": {
            "total": len(writeback_rows),
            "pending": len(writeback_pending),
            "synced_or_applied": len(writeback_synced),
            "rejected_or_deferred": len(writeback_rejected),
            "file": "06_zotero_writeback/zotero_stage4_writeback_plan.jsonl",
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
    progress = {
        "workflow_step": STAGE4_WORKFLOW_STEP,
        "section": manifest.get("section") or sec_dir.name,
        "section_title": manifest.get("section_title", ""),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "overall_status": overall,
        "outputs": output_status,
        "audit": {name: _audit_status(sec_dir / rel) for name, rel in AUDIT_TARGETS.items()},
        "queues": summarize_stage4_queues(sec_dir),
        "workspace": str(sec_dir),
    }
    if write and sec_dir.exists():
        (sec_dir / "stage4_progress.json").write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
        _write_progress_markdown(sec_dir, progress)
    return progress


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
        ["paragraph_id", "core_claim", "current_refs", "required_min_refs", "gap_type", "action_plan", "plan_id", "status", "used_in_current_draft", "resolved_by"],
        rows=[{"required_min_refs": min_paragraph_refs, "status": "template"}],
    )
    _write_csv_if_missing(
        audit / "supplement_candidate_register.csv",
        ["candidate_id", "paragraph_id", "title", "doi", "source", "why_needed", "support_claim", "mcp_query", "decision", "status", "evidence_access", "used_in_current_draft", "zotero_plan_id", "library_ops_plan_id", "zotero_sync_status", "sync_policy", "tags_to_apply", "ai_section_note", "ai_decision", "ai_decided_at", "human_review"],
    )
    _write_csv_if_missing(
        audit / "fulltext_request_register.csv",
        ["request_id", "ref_or_doi", "zotero_key", "title", "paragraph_id", "reason", "requested_tool", "plan_id", "library_ops_plan_id", "status", "evidence_access", "used_in_current_draft", "resolved_file_or_note", "sync_policy", "used_marked_at"],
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
- [ ] 09 初稿中每个具体机制、数据、性能声明都有 `[REXXX]` 或 `[SUPP:DOI]`。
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
            "tags": [section, f"stage4:{section}", "AI章节分类记录"],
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

如果 MCP 中存在 `stage4_*` 工具，你必须优先用这些工具把结果直接写回本地 section 工作区，而不是只在聊天窗口输出大段 Markdown。`stage4_*` 工具是白名单文件工具，只能读写当前 Stage4 section workspace 里的输出、段落和 audit 文件；本地 AI 与远程 AI 都可以使用。若 `stage4_get_workspace(section="{ctx['section']}")` 找不到工作区，提示用户确认运行 MCP 的终端已设置 `REVIEWFLOW_STAGE4_ROOT={ctx['stage4_root']}`。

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
- 如果仍无法获取充分证据，调用 `propose_fulltext_fetch`，并在 `05_audit/fulltext_request_register.csv` 登记。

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

如果 MCP 提供以下工具，必须使用它们写回本地文件：

- `stage4_get_queue_summary(section)`：查看本节证据缺口、补文献、全文请求、Zotero 写回计划的待办状态。
- `stage4_write_output(section, output_key, content)`：写 A/B/C 总输出。`output_key` 使用 `A_literature_analysis`、`B_paragraph_outline`、`C_section_draft`、`C_completion_report`。
- `stage4_read_paragraph(section, paragraph_id)`：读取已写好的 `P01/P02/...`，用于修改或合并 section 初稿前复查。
- `stage4_write_paragraph(section, paragraph_id, content)`：写单段落 `P01/P02/...`。
- `stage4_append_audit_row(section, audit_key, row_json)`：追加审计 CSV。`audit_key` 使用 `mcp_call_log`、`evidence_gap_register`、`supplement_candidate_register`、`fulltext_request_register`。
- `stage4_append_action_log(...)`：记录关键行动。
- `stage4_accept_supplement_for_draft(...)`：AI 决定采用补充文献时调用；它会登记 used_in_current_draft，并创建 Zotero 自动同步 queue plan。
- `stage4_request_fulltext_for_draft(...)`：AI 决定需要全文时调用；它会创建 fulltext_fetch queue plan。
- `stage4_mark_fulltext_used(...)`：AI 已实际读取全文/PDF片段并用于本节时调用。
- `stage4_append_zotero_writeback_plan(section, payload_json)`：低级工具，通常由采用工具自动完成；仅在兼容场景手动追加 Zotero 写回计划。
- `stage4_refresh_progress(section)`：每完成 A、B、C 或重要段落后刷新进度。

如果这些工具不可用，才把完整 Markdown 输出给用户，并明确提示用户保存到对应文件。

### 4.4 Citation and factuality rules

- 所有具体机制、性能、数值、材料体系、实验条件必须由 `[REXXX]` 或 `[SUPP:DOI]` 支撑。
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

### B 段落大纲输出（兼容文件名 08）

保存到：`03_outputs/08_paragraph_outline.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_output(section="{ctx['section']}", output_key="B_paragraph_outline", content=...)`。

必须包含：

1. 本 section 的叙事线。
2. 段落级大纲：`paragraph_id`, `title`, `core_claim`, `supporting_refs`, `evidence_sufficiency`, `gap_plan`。
3. 被成功萃取出有效论点的 refs。
4. 零萃取 refs 与原因。
5. 需要补文献/补全文的登记表。

### C 逐段写作与 section 初稿输出（兼容文件名 09）

逐段输出保存到：`03_outputs/09_paragraphs/Pxx.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_paragraph(section="{ctx['section']}", paragraph_id="Pxx", content=...)`。

合并初稿保存到：`03_outputs/09_section_draft.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_output(section="{ctx['section']}", output_key="C_section_draft", content=...)`。

完成报告保存到：`03_outputs/09_section_completion_report.md`；如有 Stage4 MCP 文件工具，调用 `stage4_write_output(section="{ctx['section']}", output_key="C_completion_report", content=...)`。完成报告必须列出：

- 每段使用的文献。
- 仍需人工核查的事实。
- 所有补文献候选。
- 所有全文请求。
- 所有 Zotero 写回计划。

## 6. Begin now

请先执行 A 文献分析。如果你能调用 MCP，请先检查 `status`，再调用 `stage4_read_context(section="{ctx['section']}")` 获取工作区上下文，然后按 ZoteroKey 获取 seed 文献。完成 A 后用 `stage4_write_output(..., output_key="A_literature_analysis")` 写回并调用 `stage4_refresh_progress(section="{ctx['section']}")`。如果不能调用 MCP，则基于 seed list 生成保守分析，并明确哪些地方需要 MCP 或全文补充。
"""


def build_step07_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 section drafting / A — 文献分析 prompt

目标 section：`{ctx['section']} {ctx['section_title']}`

你要完成的是子章节级文献分析，而不是正文写作。核心原则是：**寻找一切可能的关联，萃取可支撑当前 section 的论点、证据和局限，而非轻易排除文献**。

## Required workflow

1. 定义当前 section 的核心科学问题与证据需求。
2. 对每篇 seed 文献，先根据 Step06 信息判断潜在用途，再通过 Zotero MCP 获取更完整 metadata/notes/摘要。
3. 如果信息不足，尝试获取 PDF text/fulltext 片段；仍不足则登记全文请求。
4. 按证据类型聚类：机制、材料/方法、性能、应用、局限、争议、背景/对比。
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

## Method

1. 定义本节“萃取过滤器”：只提取与 `{ctx['section']} {ctx['section_title']}` 直接相关的论点和证据。
2. 遍历 07 分析表，创建临时“论点—来源”清单。
3. 忽略文献编号，先看论点之间的机制、递进、对比、争议关系。
4. 聚类成段落：小簇合并，大簇拆分，独特证据可独立成段。
5. 每段判断证据是否足够；建议每段至少 {ctx['min_paragraph_refs']} 篇文献，除非该段是桥接/争议/独特案例段。
6. 不足时调用 MCP Scopus 补候选，或登记补全文请求。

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

同时把证据缺口复制到 `05_audit/evidence_gap_register.csv`；如可调用 Stage4 MCP 文件工具，对每条缺口调用 `stage4_append_audit_row(section="{ctx['section']}", audit_key="evidence_gap_register", row_json=...)`。补文献候选只能先标为 `status=proposed`；只有已读取并采用的文献才能标为 `used_in_current_draft`，并必须写 Zotero writeback plan。最后用 `stage4_write_output(section="{ctx['section']}", output_key="B_paragraph_outline", content=...)` 写回大纲。
"""


def build_step09_prompt(ctx: dict[str, Any]) -> str:
    return f"""# Stage 4 section drafting / C — 逐段写作 prompt template

目标 section：`{ctx['section']} {ctx['section_title']}`

每次只写一个段落。写作前先检查该段 evidence sufficiency；如果不足，必须先补文献/补全文或说明不能稳健写作。

## Before writing each paragraph

请读取 08 大纲中当前段落的：

- paragraph_id
- title
- core_claim
- supporting_refs
- evidence_sufficiency
- action_before_writing

然后对 supporting_refs 调用 Zotero MCP 获取摘要/notes/PDF text。摘要不足时用全文片段，不要编造。

## Writing rules

- 写作语言：{ctx['writing_language']}
- 段落开头必须直接提出分析性核心论点。
- 不要按文献逐篇罗列；要进行多文献编织。
- 优势必须对应局限或代价，保留复杂性。
- 所有具体事实、机制、数据、材料体系必须带 `[REXXX]` 或 `[SUPP:DOI]`。
- 量化声明必须直接来自文献；不得二次计算或创造。

## Required output for each paragraph

保存到 `03_outputs/09_paragraphs/Pxx.md`：

```markdown
# Pxx — title

## Evidence check
- core_claim:
- supporting_refs:
- missing_refs_or_fulltexts:
- decision: write / pause_for_evidence / write_with_caveat

## Draft paragraph
...

## Audit notes
- MCP calls:
- Zotero writeback plans:
- human review points:
```

完成每个段落后，如可调用 Stage4 MCP 文件工具，用 `stage4_write_paragraph(section="{ctx['section']}", paragraph_id="Pxx", content=...)` 写回。完成全部段落后，合并为 `03_outputs/09_section_draft.md`，并生成 `03_outputs/09_section_completion_report.md`；如可调用 Stage4 MCP 文件工具，分别用 `stage4_write_output(section="{ctx['section']}", output_key="C_section_draft", content=...)` 和 `stage4_write_output(section="{ctx['section']}", output_key="C_completion_report", content=...)` 写回，并刷新进度。
"""


def build_protocol_prompt(ctx: dict[str, Any]) -> str:
    return f"""# MCP + Zotero protocol for Stage 4 section drafting

目标 section：`{ctx['section']} {ctx['section_title']}`

## Recommended MCP tools

根据当前项目已有 Research MCP / Zotero MCP 能力，优先使用以下工具或同等功能：

- `status`：确认 MCP 连接、profile、Zotero/Elsevier 可用性。
- `zotero_fetch`：按 ZoteroKey/DOI/标题读取 metadata、notes、摘要、附件片段。
- `zotero_search`：查找 Zotero 库中可能已存在的相关文献。
- `scopus_search`：围绕段落证据缺口检索 Scopus。
- `find_supplemental_papers`：结合 existing DOI 排除重复，生成候选。
- `sciencedirect_fulltext_by_doi`：在权限允许时获取 ScienceDirect 全文。
- `propose_fulltext_fetch`：生成本地全文获取 queue plan。
- `propose_ingest_candidate`：为补充文献生成入库 queue plan。
- `propose_tag_update`：为已有或新入库文献生成标签/笔记写回 plan。
- `list_library_ops_queue`, `fetch_library_ops_plan`, `execute_library_ops_plan`：查看/执行本地 queue。
- `stage4_get_workspace`, `stage4_get_queue_summary`, `stage4_read_context`, `stage4_read_file`, `stage4_read_paragraph`：读取当前 section 工作区的 manifest、queue 状态、seed context、已完成输出和单段落草稿。
- `stage4_write_output`：写回 A 文献分析、B 段落大纲、C section 初稿、C 完成报告。
- `stage4_write_paragraph`：写回 `P01/P02/...` 单段落草稿。
- `stage4_append_audit_row`：向证据缺口、补文献、全文请求、MCP 调用日志 CSV 追加记录。
- `stage4_append_action_log`：追加 `AI_ACTION_LOG.md`。
- `stage4_accept_supplement_for_draft`：AI 采用补充文献时调用，自动创建 library-ops Zotero 同步 plan。
- `stage4_request_fulltext_for_draft`：AI 判断需要全文时调用，自动创建 fulltext_fetch plan。
- `stage4_mark_fulltext_used`：AI 实际读取并使用全文/PDF片段后调用。
- `stage4_append_zotero_writeback_plan`：追加 Zotero 写回 JSONL 计划，通常由采用工具自动处理。
- `stage4_refresh_progress`：刷新本节进度。

## Writeback policy

所有补充文献都必须进入 Zotero 闭环：

1. 入库或确认已存在。
2. 打标签：`{ctx['section']}`, `stage4:{ctx['section']}`, `AI补充`, `AI章节分类记录`。
3. 写 note，标题建议：`AI章节分类记录`。
4. note 内容必须包括：
   - 归属 section：`{ctx['section']} {ctx['section_title']}`
   - 支撑段落：Pxx
   - 支撑论点
   - 证据类型：机制/方法/性能/局限/争议/背景
   - 置信度与是否需要人工核查
5. 同步计划写入：优先由 `stage4_accept_supplement_for_draft` 创建本地 `runs/library_ops_queue/plans/*.json`；如果 watcher 已启动，会自动同步到 Zotero。`06_zotero_writeback/zotero_stage4_writeback_plan.jsonl` 用作本 section 的同步账本，模板文件仅供参考。

## Stage4 file writeback policy

优先用 Stage4 MCP 文件工具完成写回：

```text
stage4_write_output(section="{ctx['section']}", output_key="A_literature_analysis", content=...)
stage4_write_output(section="{ctx['section']}", output_key="B_paragraph_outline", content=...)
stage4_write_paragraph(section="{ctx['section']}", paragraph_id="P01", content=...)
stage4_write_output(section="{ctx['section']}", output_key="C_section_draft", content=...)
stage4_write_output(section="{ctx['section']}", output_key="C_completion_report", content=...)
stage4_refresh_progress(section="{ctx['section']}")
```

这些工具只允许读写当前 Stage4 section workspace 中的白名单文件；如果环境设置了 `REVIEWFLOW_STAGE4_WRITE_TOKEN`，写工具需要传入 `auth_token`。

## Audit file mapping

- MCP 调用：`05_audit/mcp_call_log.csv`
- 证据缺口：`05_audit/evidence_gap_register.csv`
- 补文献候选：`05_audit/supplement_candidate_register.csv`
- 全文请求：`05_audit/fulltext_request_register.csv`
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
        "choose section → generate workspace → A 文献分析 → B 段落大纲 → C 逐段初稿 → refresh article index",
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
        f"1. Copy `02_ai_prompts/{prefix}_AI_MASTER_PROMPT.md` to the online/offline AI that can access MCP.",
        "2. If the AI can see Stage4 MCP tools, let it call `stage4_read_context` first and then write outputs back with `stage4_write_output` / `stage4_write_paragraph`.",
        "3. Let AI complete A 文献分析 first; save/write it to `03_outputs/07_section_literature_analysis.md`.",
        "4. Continue B 段落大纲 and C 逐段初稿, updating audit files whenever MCP supplements literature or fulltext.",
        "5. Run `reviewflow-step07 stage4-progress --workspace <this-dir>` or `stage4_refresh_progress` to refresh status.",
        "",
        "## Files to watch",
        "",
        "- `03_outputs/07_section_literature_analysis.md`",
        "- `03_outputs/08_paragraph_outline.md`",
        "- `03_outputs/09_section_draft.md`",
        "- `05_audit/evidence_gap_register.csv`",
        "- `05_audit/supplement_candidate_register.csv`",
        "- `05_audit/fulltext_request_register.csv`",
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
        "## Outputs",
        "",
        "| output | status | file |",
        "|---|---|---|",
    ]
    for name, rel in OUTPUT_TARGETS.items():
        label = OUTPUT_DISPLAY_NAMES.get(name, name)
        lines.append(f"| {label} | {progress.get('outputs', {}).get(name, '')} | `{rel}` |")
    queues = progress.get("queues") or {}
    lines.extend([
        "",
        "## Evidence / fulltext / Zotero queue",
        "",
        f"**{queues.get('attention_text', 'No queue summary available.')}**",
        "",
        "> 规则：AI 在 A/B/C 中决定是否采用补文献。只有 `accepted_for_draft`、`used_in_current_draft` 或 `synced/applied` 可以作为正文证据；`proposed/pending/queued_for_watcher` 只是候选、请求或同步队列状态，不能被当作已读取证据。",
        "",
        "| queue | total | open/proposed/queued | used/resolved/synced | file |",
        "|---|---:|---:|---:|---|",
    ])
    ev = queues.get("evidence_gaps") or {}
    sup = queues.get("supplement_candidates") or {}
    ft = queues.get("fulltext_requests") or {}
    zw = queues.get("zotero_writeback") or {}
    lines.append(f"| 证据缺口 | {ev.get('total', 0)} | {ev.get('open', 0)} | {ev.get('resolved', 0)} | `{ev.get('file', '05_audit/evidence_gap_register.csv')}` |")
    lines.append(f"| 补文献候选 | {sup.get('total', 0)} | {sup.get('proposed', 0)} | {sup.get('used_in_current_draft_pending_zotero', 0)} used / {sup.get('synced', 0)} synced | `{sup.get('file', '05_audit/supplement_candidate_register.csv')}` |")
    lines.append(f"| 全文请求 | {ft.get('total', 0)} | {ft.get('pending_or_plan_created', 0)} | {ft.get('used_in_current_draft', 0)} used | `{ft.get('file', '05_audit/fulltext_request_register.csv')}` |")
    lines.append(f"| Zotero 写回计划 | {zw.get('total', 0)} | {zw.get('pending', 0)} | {zw.get('synced_or_applied', 0)} | `{zw.get('file', '06_zotero_writeback/zotero_stage4_writeback_plan.jsonl')}` |")

    lines.extend(["", "## Audit files", "", "| audit | status | file |", "|---|---|---|"])
    for name, rel in AUDIT_TARGETS.items():
        lines.append(f"| {name} | {progress.get('audit', {}).get(name, '')} | `{rel}` |")
    (sec_dir / "00_overview" / "STAGE4_PROGRESS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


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


def _library_ops_root_for_status() -> Path:
    return Path(os.environ.get("REVIEWFLOW_PLAN_QUEUE_DIR") or "runs/library_ops_queue").expanduser().resolve()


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
    if status in RESOLVED_QUEUE_STATUSES or any(token in status for token in ["used", "synced", "applied", "resolved", "fetched", "downloaded"]):
        return "resolved"
    if status in REJECTED_QUEUE_STATUSES or any(token in status for token in ["reject", "duplicate", "defer", "failed", "error"]):
        return "rejected"
    if status in OPEN_QUEUE_STATUSES or not status:
        return "open"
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
