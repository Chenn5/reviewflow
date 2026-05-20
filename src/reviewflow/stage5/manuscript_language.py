from __future__ import annotations

import csv
import json
import re
import shutil
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from reviewflow.step07.section_pack import section_slug
from reviewflow.step10.common import clean_text

from .workspace import (
    append_csv_rows,
    backup_if_needed,
    has_meaningful_markdown,
    read_csv_rows,
    write_csv_if_missing,
)

MANUSCRIPT_LANGUAGE_WORKFLOW_STEP = "stage5_manuscript_language_logic_polish"
MANUSCRIPT_LANGUAGE_DIRNAME = "stage5_manuscript_language_logic"
ONLINE_ROUNDTRIP_DIR = "07_online_roundtrip"
ONLINE_OUTPUT_TEMPLATE_DIR = "OUTPUT_PACKAGE_TEMPLATE"

INPUT_TARGETS = {
    "merged_raw": "01_inputs/merged_manuscript_raw.md",
    "source_index_csv": "01_inputs/manuscript_source_index.csv",
    "source_index_jsonl": "01_inputs/manuscript_source_index.jsonl",
    "style_examples": "01_inputs/target_style_examples.md",
}

OUTPUT_TARGETS = {
    "polished_manuscript": "03_outputs/manuscript_language_polished.md",
    "revision_report": "03_outputs/language_logic_revision_report.md",
}

AUDIT_TARGETS = {
    "ai_action_log": "05_audit/AI_ACTION_LOG.md",
    "language_logic_change_log": "05_audit/language_logic_change_log.csv",
    "language_logic_issue_register": "05_audit/language_logic_issue_register.csv",
    "meaning_change_risk_register": "05_audit/meaning_change_risk_register.csv",
    "local_ai_todo": "05_audit/LOCAL_AI_TODO.md",
    "human_review_checklist": "05_audit/human_review_checklist.md",
}

PROMPT_TARGETS = {
    "online_roundtrip": "02_ai_prompts/MANUSCRIPT_LANGUAGE_LOGIC_POLISH_PROMPT.md",
}

SOURCE_INDEX_HEADERS = [
    "section",
    "section_title",
    "display_section_title",
    "special_section_type",
    "source_type",
    "source_path",
    "char_count",
    "word_count_estimate",
    "cjk_char_count",
    "included",
]

LANGUAGE_LOGIC_ISSUE_HEADERS = [
    "issue_id",
    "section",
    "location",
    "issue_type",
    "diagnosis",
    "suggested_revision_direction",
    "priority",
    "status",
    "source_package",
]

LANGUAGE_LOGIC_CHANGE_LOG_HEADERS = [
    "change_id",
    "section",
    "location",
    "original_excerpt",
    "revised_excerpt",
    "change_type",
    "reason",
    "meaning_change_risk",
    "factcheck_needed",
    "status",
    "source_package",
]

MEANING_CHANGE_RISK_HEADERS = [
    "risk_id",
    "section",
    "original_text",
    "revised_text_or_location",
    "risk_type",
    "why_risky",
    "recommended_factcheck_action",
    "priority",
    "status",
    "source_package",
]

SECTION_TITLE_TRANSLATIONS = {
    "固态电解质的高通量筛选": "High-throughput screening of solid-state electrolytes",
    "界面保护层与复合材料的智能设计": "Intelligent design of interface protection layers and composite materials",
    "离子传输动力学与空间电荷效应": "Ion-transport kinetics and space-charge effects",
    "界面反应演化与化学稳定性": "Evolution of interfacial reactions and chemical stability",
    "机械失效机制与枝晶生长调控": "Mechanical failure mechanisms and dendrite-growth regulation",
    "先进界面表征与结构分析": "Advanced interface characterization and structural analysis",
    "性能预测与制造工艺优化": "Performance prediction and manufacturing-process optimization",
}


@dataclass(frozen=True)
class ManuscriptLanguageWorkspaceResult:
    stage4_root: Path
    workspace: Path
    merged_manuscript_file: Path
    prompt_file: Path
    manifest_file: Path
    progress_file: Path
    section_count: int


@dataclass(frozen=True)
class ManuscriptLanguageOnlinePackResult:
    stage4_root: Path
    workspace: Path
    pack_dir: Path
    zip_file: Path
    prompt_file: Path
    output_template_dir: Path


@dataclass(frozen=True)
class ManuscriptLanguageOnlineMergeResult:
    workspace: Path
    source: Path
    extract_dir: Path
    copied_markdown_outputs: list[str]
    merged_csv_outputs: list[str]
    appended_todo_files: list[str]
    progress: dict[str, Any]


def default_manuscript_language_workspace(stage4_root: str | Path) -> Path:
    root = Path(stage4_root).expanduser().resolve()
    return root.parent / MANUSCRIPT_LANGUAGE_DIRNAME


def make_manuscript_language_workspace(
    stage4_root: str | Path,
    *,
    outdir: str | Path | None = None,
    title: str = "",
    target_journal: str = "",
    style_examples: str | Path | None = None,
    writing_language: str = "English",
    prefer_stage5: bool = False,
) -> ManuscriptLanguageWorkspaceResult:
    """Create a manuscript-level language and logic polishing workspace.

    This route intentionally runs before sentence-level fact-checking. It
    merges all completed title/introduction/body/conclusion material into one
    English manuscript draft, then prepares an online round-trip prompt that
    checks flow, argument continuity, redundancy, contradiction, fluency,
    terminology, and academic style without adding facts.
    """
    stage4 = Path(stage4_root).expanduser().resolve()
    if not stage4.exists():
        raise FileNotFoundError(f"Stage4 root not found: {stage4}")
    workspace = Path(outdir).expanduser().resolve() if outdir else default_manuscript_language_workspace(stage4)
    for rel in [
        "01_inputs",
        "02_ai_prompts",
        "03_outputs",
        "04_versions",
        "05_audit",
        ONLINE_ROUNDTRIP_DIR,
    ]:
        (workspace / rel).mkdir(parents=True, exist_ok=True)

    style_copy = _write_or_copy_style_examples(workspace, style_examples)
    sections, source_rows, inferred_title = _collect_stage4_sections(stage4, prefer_stage5=prefer_stage5)
    manuscript_title = clean_text(title) or inferred_title or "Untitled review manuscript"
    merged = workspace / INPUT_TARGETS["merged_raw"]
    _write_merged_manuscript(merged, manuscript_title, sections)
    _write_csv(workspace / INPUT_TARGETS["source_index_csv"], SOURCE_INDEX_HEADERS, source_rows)
    _write_jsonl(workspace / INPUT_TARGETS["source_index_jsonl"], source_rows)
    _write_output_placeholders(workspace)
    _write_audit_placeholders(workspace)

    ctx = {
        "stage4_root": str(stage4),
        "workspace": str(workspace),
        "title": manuscript_title,
        "target_journal": target_journal or "not specified",
        "writing_language": writing_language or "English",
        "section_count": len(sections),
        "merged_raw": str(merged),
        "source_index_csv": str(workspace / INPUT_TARGETS["source_index_csv"]),
        "style_examples": str(style_copy),
    }
    prompt_file = workspace / PROMPT_TARGETS["online_roundtrip"]
    prompt_file.write_text(build_manuscript_language_prompt(ctx).strip() + "\n", encoding="utf-8")

    manifest = {
        "workflow_step": MANUSCRIPT_LANGUAGE_WORKFLOW_STEP,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "stage4_root": str(stage4),
        "title": manuscript_title,
        "target_journal": target_journal,
        "writing_language": writing_language or "English",
        "prefer_stage5": prefer_stage5,
        "section_count": len(sections),
        "inputs": INPUT_TARGETS,
        "outputs": OUTPUT_TARGETS,
        "audit_files": AUDIT_TARGETS,
        "prompts": PROMPT_TARGETS,
        "policy": {
            "language_logic_before_sentence_factcheck": True,
            "merge_title_introduction_body_conclusion": True,
            "output_language": "English only",
            "no_formal_fact_check_in_this_step": True,
            "no_new_facts_during_polish": True,
            "preserve_rexxx_citation_markers": True,
            "record_fact_risks_for_later_sentence_factcheck": True,
        },
    }
    manifest_file = workspace / "manuscript_language_manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_action_log(
        workspace,
        phase="setup",
        action="make_manuscript_language_workspace",
        target=str(workspace),
        reason="merge completed manuscript parts for English language and logic polishing before sentence-level fact-checking",
        output_file_or_plan_id="manuscript_language_manifest.json",
        human_review="not_required",
    )
    progress = refresh_manuscript_language_progress(workspace)
    return ManuscriptLanguageWorkspaceResult(
        stage4_root=stage4,
        workspace=workspace,
        merged_manuscript_file=merged,
        prompt_file=prompt_file,
        manifest_file=manifest_file,
        progress_file=workspace / "manuscript_language_progress.json",
        section_count=int(progress.get("section_count", len(sections))),
    )


def refresh_manuscript_language_progress(workspace: str | Path, *, write: bool = True) -> dict[str, Any]:
    ws = Path(workspace).expanduser().resolve()
    if not ws.exists():
        return {
            "workflow_step": MANUSCRIPT_LANGUAGE_WORKFLOW_STEP,
            "overall_status": "not_created",
            "workspace": str(ws),
        }
    manifest = _load_manifest(ws)
    source_rows = read_csv_rows(ws / INPUT_TARGETS["source_index_csv"])
    issue_rows = read_csv_rows(ws / AUDIT_TARGETS["language_logic_issue_register"])
    change_rows = read_csv_rows(ws / AUDIT_TARGETS["language_logic_change_log"])
    risk_rows = read_csv_rows(ws / AUDIT_TARGETS["meaning_change_risk_register"])
    merged_ready = _has_meaningful_manuscript_markdown(ws / INPUT_TARGETS["merged_raw"])
    polished_ready = _has_meaningful_manuscript_markdown(ws / OUTPUT_TARGETS["polished_manuscript"])
    report_ready = _has_meaningful_manuscript_markdown(ws / OUTPUT_TARGETS["revision_report"])
    change_log_ready = bool(change_rows)
    polished_text = (ws / OUTPUT_TARGETS["polished_manuscript"]).read_text(encoding="utf-8", errors="ignore") if polished_ready else ""
    cjk_in_polished = _count_cjk(polished_text)
    open_issue_count = sum(1 for row in issue_rows if _open_status(row.get("status")))
    open_risk_count = sum(1 for row in risk_rows if _open_status(row.get("status")))
    if not merged_ready:
        status = "no_merged_manuscript"
    elif not polished_ready:
        status = "ready_for_online_language_logic_polish"
    elif cjk_in_polished:
        status = "polished_manuscript_contains_non_english_text"
    elif not change_log_ready:
        status = "polished_manuscript_missing_change_log"
    else:
        status = "manuscript_language_logic_ready_for_factcheck"
    progress = {
        "workflow_step": MANUSCRIPT_LANGUAGE_WORKFLOW_STEP,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "overall_status": status,
        "workspace": str(ws),
        "stage4_root": manifest.get("stage4_root", ""),
        "title": manifest.get("title", ""),
        "section_count": sum(1 for row in source_rows if clean_text(row.get("included")).lower() == "yes"),
        "source_rows": len(source_rows),
        "merged_manuscript_ready": merged_ready,
        "polished_manuscript_ready": polished_ready,
        "revision_report_ready": report_ready,
        "language_logic_change_log_ready": change_log_ready,
        "language_logic_issue_rows": len(issue_rows),
        "open_language_logic_issues": open_issue_count,
        "language_logic_change_rows": len(change_rows),
        "meaning_change_risk_rows": len(risk_rows),
        "open_meaning_change_risks": open_risk_count,
        "cjk_chars_in_polished_manuscript": cjk_in_polished,
        "outputs": {
            key: "done" if _target_done(ws / rel) else "missing"
            for key, rel in OUTPUT_TARGETS.items()
        },
        "next_actions": _next_actions(status),
    }
    if write:
        (ws / "manuscript_language_progress.json").write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
    return progress


def make_manuscript_language_online_pack(
    stage4_root: str | Path,
    *,
    workspace_outdir: str | Path | None = None,
    pack_outdir: str | Path | None = None,
    title: str = "",
    target_journal: str = "",
    style_examples: str | Path | None = None,
    writing_language: str = "English",
    prefer_stage5: bool = False,
) -> ManuscriptLanguageOnlinePackResult:
    result = make_manuscript_language_workspace(
        stage4_root,
        outdir=workspace_outdir,
        title=title,
        target_journal=target_journal,
        style_examples=style_examples,
        writing_language=writing_language,
        prefer_stage5=prefer_stage5,
    )
    ws = result.workspace
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    root = Path(pack_outdir).expanduser().resolve() if pack_outdir else ws / ONLINE_ROUNDTRIP_DIR
    pack_dir = root / f"input_manuscript_language_logic_{stamp}"
    if pack_dir.exists():
        shutil.rmtree(pack_dir)
    (pack_dir / "manuscript_context").mkdir(parents=True, exist_ok=True)
    _copy_manuscript_context(ws, pack_dir / "manuscript_context")
    prompt_file = pack_dir / "ONLINE_AI_PROMPT_MANUSCRIPT_LANGUAGE_LOGIC.md"
    prompt_file.write_text((ws / PROMPT_TARGETS["online_roundtrip"]).read_text(encoding="utf-8"), encoding="utf-8")
    _write_pack_readme(pack_dir)
    _write_output_template(pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR)
    _write_pack_manifest(pack_dir, prompt_file)
    zip_file = root / f"ONLINE_INPUT_MANUSCRIPT_LANGUAGE_LOGIC_{stamp}.zip"
    zip_file.parent.mkdir(parents=True, exist_ok=True)
    if zip_file.exists():
        zip_file.unlink()
    _zip_dir(pack_dir, zip_file)
    _append_action_log(
        ws,
        phase="online_language_logic",
        action="make_online_language_logic_input_pack",
        target=str(zip_file),
        reason="package merged manuscript and language/logic polish prompt for online AI",
        output_file_or_plan_id=zip_file.name,
        human_review="not_required",
    )
    refresh_manuscript_language_progress(ws)
    return ManuscriptLanguageOnlinePackResult(
        stage4_root=result.stage4_root,
        workspace=ws,
        pack_dir=pack_dir,
        zip_file=zip_file,
        prompt_file=prompt_file,
        output_template_dir=pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR,
    )


def merge_manuscript_language_online_output(
    workspace: str | Path,
    source: str | Path,
) -> ManuscriptLanguageOnlineMergeResult:
    ws = Path(workspace).expanduser().resolve()
    if not (ws / "manuscript_language_manifest.json").exists():
        raise FileNotFoundError(f"Manuscript language workspace not found: {ws}")
    src = Path(source).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"Online output package not found: {src}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    extract_dir = ws / ONLINE_ROUNDTRIP_DIR / f"merged_online_output_{stamp}"
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)
    if src.is_file() and src.suffix.lower() == ".zip":
        with zipfile.ZipFile(src, "r") as zf:
            zf.extractall(extract_dir)
    elif src.is_dir():
        shutil.copytree(src, extract_dir / src.name, dirs_exist_ok=True)
    else:
        raise ValueError("source must be a .zip file or directory")

    copied_markdown: list[str] = []
    merged_csv: list[str] = []
    appended_todos: list[str] = []
    for rel in [OUTPUT_TARGETS["polished_manuscript"], OUTPUT_TARGETS["revision_report"]]:
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if found and _has_meaningful_manuscript_markdown(found):
            dest = ws / rel
            backup_if_needed(dest)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(found.read_text(encoding="utf-8", errors="ignore").strip() + "\n", encoding="utf-8")
            copied_markdown.append(rel)

    csv_targets = {
        AUDIT_TARGETS["language_logic_change_log"]: LANGUAGE_LOGIC_CHANGE_LOG_HEADERS,
        AUDIT_TARGETS["language_logic_issue_register"]: LANGUAGE_LOGIC_ISSUE_HEADERS,
        AUDIT_TARGETS["meaning_change_risk_register"]: MEANING_CHANGE_RISK_HEADERS,
    }
    for rel, headers in csv_targets.items():
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if not found:
            continue
        dest = ws / rel
        write_csv_if_missing(dest, headers)
        count = append_csv_rows(dest, found, extra_defaults={"source_package": src.name})
        if count:
            merged_csv.append(rel)

    for name in ["LOCAL_AI_TODO.md", "ONLINE_AI_LOCAL_TODO.md", "local_ai_todo.md"]:
        for found in extract_dir.rglob(name):
            if has_meaningful_markdown(found):
                dest = ws / AUDIT_TARGETS["local_ai_todo"]
                _append_todo_markdown(dest, found, source_name=src.name)
                appended_todos.append(str(found.relative_to(extract_dir)))

    _append_action_log(
        ws,
        phase="online_language_logic",
        action="merge_online_language_logic_output_package",
        target=str(src),
        reason=f"markdown={len(copied_markdown)}, csv={len(merged_csv)}, todos={len(appended_todos)}",
        output_file_or_plan_id=str(extract_dir.relative_to(ws)),
        human_review="pending",
    )
    progress = refresh_manuscript_language_progress(ws)
    return ManuscriptLanguageOnlineMergeResult(
        workspace=ws,
        source=src,
        extract_dir=extract_dir,
        copied_markdown_outputs=copied_markdown,
        merged_csv_outputs=merged_csv,
        appended_todo_files=appended_todos,
        progress=progress,
    )


def build_manuscript_language_prompt(ctx: dict[str, Any]) -> str:
    return f"""# ReviewFlow manuscript-level language and logic polishing prompt

You are performing **manuscript-level language and logic polishing** before formal sentence-level fact-checking.

## 0. Manuscript context

- manuscript title: `{ctx['title']}`
- writing language: `{ctx['writing_language']}`
- target journal/style: `{ctx['target_journal']}`
- completed sections merged: `{ctx['section_count']}`

## 1. Required input files

Read these files from the uploaded package:

1. `manuscript_context/01_inputs/merged_manuscript_raw.md`
2. `manuscript_context/01_inputs/manuscript_source_index.csv`
3. `manuscript_context/01_inputs/target_style_examples.md`

If a target-style example is empty or only a placeholder, perform general high-quality academic English editing rather than pretending to imitate a specific journal.

## 2. Core task

Rewrite the merged manuscript into a polished English manuscript that includes title, introduction, main body sections, and conclusion/outlook. Check and improve:

1. paragraph flow;
2. argument continuity and broken reasoning chains;
3. redundancy, contradiction, or repeated claims across sections;
4. sentence fluency and readability;
5. terminology, abbreviation, tense, and citation-marker consistency;
6. natural academic English expression.

## 3. Hard boundaries

1. Output English only. Do not leave Chinese comments, Chinese headings, or bilingual explanations in the polished manuscript.
2. Preserve the scientific meaning, evidence scope, citation markers such as `[RE001]`, figure/table references, and section hierarchy unless a structural change is clearly needed for coherence.
3. Do not add new facts, citations, mechanisms, numerical values, materials systems, performance claims, or literature interpretations.
4. Do not perform formal fact-checking in this step. If a sentence looks factually risky, overclaimed, internally inconsistent, or likely to need source verification, keep the wording conservative and record it in `meaning_change_risk_register.csv`.
5. If a rewrite might change scientific meaning, record the original and revised location in `meaning_change_risk_register.csv` so the later fact-check stage can prioritize it.
6. Do not delete citation markers merely to improve style. If a citation appears misplaced, record it as a risk rather than silently removing it.

## 4. Output package

Fill and return `OUTPUT_PACKAGE_TEMPLATE/` as a zip or folder. Do not only answer in chat. Required files:

```text
03_outputs/manuscript_language_polished.md
03_outputs/language_logic_revision_report.md
05_audit/language_logic_change_log.csv
05_audit/language_logic_issue_register.csv
05_audit/meaning_change_risk_register.csv
05_audit/LOCAL_AI_TODO.md
ONLINE_AI_OUTPUT_MANIFEST.json
```

CSV files must keep their headers exactly as provided in the template.

## 5. Required change log

Fill `language_logic_change_log.csv` with one row for each substantive edit or merged group of closely related edits. This is the reader-facing "what changed where" audit trail.

Required interpretation of columns:

1. `change_id`: stable ID such as `C001`.
2. `section`: manuscript section heading or paragraph ID.
3. `location`: precise local anchor, e.g. `2.1 P03 sentence 2`, `Introduction P04`, or `global terminology`.
4. `original_excerpt`: short original excerpt. Keep it concise; do not paste long paragraphs.
5. `revised_excerpt`: corresponding revised excerpt or a concise description if the edit is structural.
6. `change_type`: use values such as `flow`, `logic_bridge`, `redundancy`, `contradiction`, `fluency`, `terminology`, `academic_style`, `structure`, or `risk_softening`.
7. `reason`: why the edit was made.
8. `meaning_change_risk`: `yes`, `no`, or `uncertain`.
9. `factcheck_needed`: `yes`, `no`, or `priority`.
10. `status`: usually `applied`; use `flagged_only` if you intentionally did not revise because the science could change.

Record all edits that change sentence meaning, claim strength, paragraph order, cross-section logic, terminology, or citation-marker placement. You may group purely mechanical grammar changes by paragraph, but do not hide any potentially meaningful revision.

## 6. Revision report requirements

In `language_logic_revision_report.md`, summarize:

1. global narrative changes;
2. section-order or paragraph-order changes;
3. duplicated or contradictory claims that were merged, softened, or flagged;
4. terminology and abbreviation normalization;
5. sentences or passages requiring later fact-checking;
6. how many rows were recorded in `language_logic_change_log.csv`;
7. any locations where you intentionally avoided a rewrite because it could change the science.

The polished manuscript is not the final paper. It is the English language and logic base for the next stage: sentence-level fact-checking and evidence audit.
"""


def _collect_stage4_sections(stage4_root: Path, *, prefer_stage5: bool) -> tuple[list[dict[str, str]], list[dict[str, str]], str]:
    sections: list[dict[str, str]] = []
    rows: list[dict[str, str]] = []
    inferred_title = ""
    for child in sorted(p for p in stage4_root.iterdir() if p.is_dir()):
        manifest_path = child / "stage4_manifest.json"
        if not manifest_path.exists():
            continue
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            manifest = {}
        if not isinstance(manifest, dict):
            manifest = {}
        if not inferred_title:
            inferred_title = clean_text(manifest.get("topic"))
        section = clean_text(manifest.get("section") or child.name)
        title = clean_text(manifest.get("section_title"))
        special = clean_text(manifest.get("special_section_type") or manifest.get("section_type"))
        text, source, source_type, source_heading = _best_section_text(child, section=section, title=title, prefer_stage5=prefer_stage5)
        display_title = _display_title_for_section(section=section, title=title, special=special, source_heading=source_heading)
        index_title = display_title or _safe_english_title(title)
        included = _meaningful_text(text)
        row = {
            "section": section,
            "section_title": index_title,
            "display_section_title": display_title,
            "special_section_type": special,
            "source_type": source_type,
            "source_path": _safe_rel(source, stage4_root),
            "char_count": str(len(text)),
            "word_count_estimate": str(len(re.findall(r"\b\w+\b", text))),
            "cjk_char_count": str(_count_cjk(text)),
            "included": "yes" if included else "no",
        }
        rows.append(row)
        if included:
            sections.append(
                {
                    "section": section,
                    "section_title": title,
                    "display_section_title": display_title,
                    "special_section_type": special,
                    "text": text,
                }
            )
    return sorted(sections, key=_section_sort_key), sorted(rows, key=_section_sort_key), inferred_title


def _best_section_text(section_dir: Path, *, section: str, title: str, prefer_stage5: bool) -> tuple[str, Path, str, str]:
    candidates: list[tuple[Path, str]] = []
    stage5_candidates = [
        (section_dir / "10_factcheck_polish" / "03_outputs" / "revised_sections" / "section_polished.md", "stage5_polished_section"),
        (section_dir / "10_factcheck_polish" / "03_outputs" / "fact_checks" / "section_factchecked_for_polish.md", "stage5_factchecked_section"),
    ]
    stage4_candidates = [(section_dir / "03_outputs" / "09_section_draft.md", "stage4_section_draft")]
    candidates.extend(stage5_candidates if prefer_stage5 else stage4_candidates)
    candidates.extend(stage4_candidates if prefer_stage5 else stage5_candidates)
    for path, source_type in candidates:
        if path.exists():
            raw = path.read_text(encoding="utf-8", errors="ignore")
            source_heading = _extract_english_section_heading(raw, section=section)
            text = _clean_manuscript_text(raw, section=section, title=title)
            if _meaningful_text(text):
                return text, path, source_type, source_heading
    para_dir = section_dir / "03_outputs" / "09_paragraphs"
    parts: list[str] = []
    if para_dir.exists():
        for path in sorted(para_dir.glob("P*.md")):
            if re.fullmatch(r"P\d{2,3}\.md", path.name, flags=re.I):
                text = _clean_manuscript_text(path.read_text(encoding="utf-8", errors="ignore"), section=section, title=title)
                if _meaningful_text(text):
                    parts.append(text)
    return "\n\n".join(parts), para_dir, "stage4_paragraph_files", ""


def _write_merged_manuscript(path: Path, title: str, sections: list[dict[str, str]]) -> None:
    lines = [f"# {title}", ""]
    if not sections:
        lines.extend([
            "> No completed Stage4 section drafts were found. Generate introduction, body, and conclusion drafts before language polishing.",
            "",
        ])
    for item in sections:
        heading = _display_heading(item)
        lines.extend([f"## {heading}", "", item["text"].strip(), ""])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def _display_heading(item: dict[str, str]) -> str:
    section = clean_text(item.get("section"))
    title = clean_text(item.get("section_title"))
    display_title = clean_text(item.get("display_section_title"))
    special = clean_text(item.get("special_section_type")).lower()
    if special == "introduction" or section.lower() in {"intro", "introduction"} or title.lower() == "introduction":
        return "Introduction"
    if special == "conclusion_outlook" or section.lower() in {"conclusion", "outlook", "conclusion_outlook"}:
        return display_title or _safe_english_title(title) or "Conclusion and outlook"
    if display_title:
        section_norm = _normalize_heading(section)
        display_norm = _normalize_heading(display_title)
        if section_norm and display_norm.startswith(section_norm):
            return display_title
        return f"{section} {display_title}".strip()
    return section or "Untitled section"


def _clean_manuscript_text(text: str, *, section: str, title: str) -> str:
    normalized = re.sub(r"\r\n?", "\n", text or "")
    if not normalized.strip():
        return ""
    lines: list[str] = []
    skip_management_block = False
    for raw in normalized.splitlines():
        line = raw.rstrip()
        heading = _markdown_heading(line)
        if heading:
            _, heading_title = heading
            if _is_management_heading(heading_title):
                skip_management_block = _is_management_block_heading(heading_title)
                continue
            skip_management_block = False
        if skip_management_block:
            continue
        if _is_management_line(line) or _is_placeholder_line(line):
            continue
        lines.append(line)
    cleaned = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    cleaned = _drop_leading_duplicate_heading(cleaned, section=section, title=title)
    return re.sub(r"\n{3,}", "\n\n", cleaned).strip()


def _drop_leading_duplicate_heading(text: str, *, section: str, title: str) -> str:
    lines = text.splitlines()
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return ""
    heading = _markdown_heading(lines[0])
    if not heading:
        return text
    heading_title = _normalize_heading(heading[1])
    title_norm = _normalize_heading(title)
    section_norm = _normalize_heading(section)
    if title_norm and (heading_title == title_norm or title_norm in heading_title):
        return "\n".join(lines[1:]).strip()
    if section_norm and heading_title.startswith(section_norm):
        return "\n".join(lines[1:]).strip()
    return text


def _display_title_for_section(*, section: str, title: str, special: str, source_heading: str) -> str:
    special_norm = clean_text(special).lower()
    title_safe = _safe_english_title(title)
    heading_safe = _safe_english_title(source_heading)
    if special_norm == "introduction" or clean_text(section).lower() in {"intro", "introduction"}:
        return "Introduction"
    if special_norm == "conclusion_outlook" or clean_text(section).lower() in {"conclusion", "outlook", "conclusion_outlook"}:
        return heading_safe or title_safe or "Conclusion and outlook"
    return heading_safe or title_safe


def _safe_english_title(value: str) -> str:
    title = clean_text(value)
    if not title:
        return ""
    translated = SECTION_TITLE_TRANSLATIONS.get(title)
    if translated:
        return translated
    if _contains_cjk(title):
        return ""
    title = _strip_section_draft_suffix(title)
    return title if _looks_like_english_heading(title) else ""


def _extract_english_section_heading(text: str, *, section: str) -> str:
    for raw in (text or "").splitlines():
        heading = _markdown_heading(raw)
        if not heading:
            continue
        _, heading_title = heading
        if _is_management_heading(heading_title):
            continue
        if re.fullmatch(r"p\d{2,3}(?:\b.*)?", _normalize_heading(heading_title)):
            continue
        candidate = _strip_section_prefix(heading_title, section=section)
        candidate = _strip_section_draft_suffix(candidate)
        if _safe_english_title(candidate):
            return candidate
    return ""


def _strip_section_prefix(value: str, *, section: str) -> str:
    text = clean_text(value)
    section_text = clean_text(section)
    if not text or not section_text:
        return text
    pattern = rf"^(?:section\s+)?{re.escape(section_text)}(?:\s*[:.\-–—]\s*|\s+)"
    return re.sub(pattern, "", text, flags=re.I).strip()


def _strip_section_draft_suffix(value: str) -> str:
    text = clean_text(value)
    text = re.sub(r"\s*[—–-]\s*section draft\s*$", "", text, flags=re.I)
    text = re.sub(r"\bsection draft\b\s*$", "", text, flags=re.I)
    text = re.sub(r"\s*[—–-]\s*[A-Z]\s*$", "", text)
    return text.strip(" \t:-–—")


def _looks_like_english_heading(value: str) -> bool:
    text = clean_text(value)
    if not text or _contains_cjk(text):
        return False
    letters = re.findall(r"[A-Za-z]", text)
    return len(letters) >= 3


def _contains_cjk(value: str) -> bool:
    return _count_cjk(value) > 0


def _markdown_heading(line: str) -> tuple[int, str] | None:
    match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
    if not match:
        return None
    return len(match.group(1)), clean_text(match.group(2))


def _is_management_heading(value: str) -> bool:
    title = _normalize_heading(value)
    if title in {
        "draft",
        "draft status",
        "section draft",
        "section status",
        "draft paragraph",
        "assembly status",
        "completed paragraph drafts",
        "planned paragraphs",
        "remaining planned paragraphs",
        "completion status",
        "fact checked section",
        "fact checked section for polish",
        "polished section",
        "revision report",
    }:
        return True
    return bool(re.fullmatch(r"p\d{2,3}(?: polished draft)?", title))


def _is_management_block_heading(value: str) -> bool:
    title = _normalize_heading(value)
    return title in {
        "draft status",
        "section status",
        "assembly status",
        "planned paragraphs",
        "remaining planned paragraphs",
        "completion status",
    }


def _is_management_line(line: str) -> bool:
    stripped = clean_text(line).strip("-* \t").strip(":")
    if not stripped:
        return False
    field = re.split(r"\s*[:=]\s*", stripped.casefold(), maxsplit=1)[0].strip().replace("-", "_")
    return field in {
        "paragraph_id",
        "current_paragraph_id",
        "current_step9_paragraph",
        "current_decision",
        "supporting_refs",
        "source",
        "section",
        "section_title",
        "status",
        "draft_status",
        "completed_paragraphs",
        "not_yet_written",
        "not_yet_drafted_paragraphs",
        "remaining_planned_paragraphs_not_assembled_here",
        "section_complete",
        "human_review",
        "required_report",
    }


def _is_placeholder_line(line: str) -> bool:
    lowered = clean_text(line).casefold()
    placeholders = [
        "等待 ai 输出",
        "awaiting online ai output",
        "awaiting local ai output",
        "no completed stage4 section drafts were found",
        "not written because evidence is not closed",
        "this c-stage section draft assembles only completed step 9 paragraph files",
        "no missing paragraph text has been invented",
        "all planned step 9 paragraphs for section",
        "remaining planned paragraphs not assembled here",
        "no planned paragraph is missing or paused",
        "section-level draft now assembles completed step 9 paragraphs",
    ]
    return any(marker in lowered for marker in placeholders)


def _meaningful_text(text: str) -> bool:
    cleaned = clean_text(text)
    if not cleaned:
        return False
    if len(cleaned) < 20:
        return False
    if _is_placeholder_line(cleaned):
        return False
    return True


def _section_sort_key(item: dict[str, str]) -> tuple[Any, ...]:
    section = clean_text(item.get("section")).lower()
    title = clean_text(item.get("section_title")).lower()
    special = clean_text(item.get("special_section_type")).lower()
    if special == "introduction" or section in {"intro", "introduction"} or title == "introduction":
        return (0, 0)
    if special == "conclusion_outlook" or section in {"conclusion", "outlook", "conclusion_outlook"} or "conclusion" in title:
        return (9, 0)
    nums = [int(part) for part in re.findall(r"\d+", section)]
    if nums:
        return (1, *nums)
    return (5, section)


def _write_or_copy_style_examples(workspace: Path, style_examples: str | Path | None) -> Path:
    inputs = workspace / "01_inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    dest = inputs / "target_style_examples.md"
    if style_examples:
        src = Path(style_examples).expanduser().resolve()
        if not src.exists():
            raise FileNotFoundError(f"Style examples file not found: {src}")
        dest = inputs / f"target_style_examples{src.suffix or '.md'}"
        if src != dest:
            shutil.copy2(src, dest)
        return dest
    if not dest.exists():
        dest.write_text(
            "# Target Style Examples\n\nAdd target-journal exemplar paragraphs here. If this file remains empty, the online AI must perform general academic English polishing only.\n",
            encoding="utf-8",
        )
    return dest


def _write_output_placeholders(workspace: Path) -> None:
    polished = workspace / OUTPUT_TARGETS["polished_manuscript"]
    if not polished.exists():
        polished.write_text("# Polished Manuscript\n\nAwaiting online AI output.\n", encoding="utf-8")
    report = workspace / OUTPUT_TARGETS["revision_report"]
    if not report.exists():
        report.write_text(
            "# Language and Logic Revision Report\n\nAwaiting online AI output.\n",
            encoding="utf-8",
        )


def _write_audit_placeholders(workspace: Path) -> None:
    action_log = workspace / AUDIT_TARGETS["ai_action_log"]
    if not action_log.exists():
        action_log.write_text(
            "# AI Action Log\n\n| time | phase | action | target | reason | output_file_or_plan_id | human_review |\n|---|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    write_csv_if_missing(workspace / AUDIT_TARGETS["language_logic_issue_register"], LANGUAGE_LOGIC_ISSUE_HEADERS)
    write_csv_if_missing(workspace / AUDIT_TARGETS["language_logic_change_log"], LANGUAGE_LOGIC_CHANGE_LOG_HEADERS)
    write_csv_if_missing(workspace / AUDIT_TARGETS["meaning_change_risk_register"], MEANING_CHANGE_RISK_HEADERS)
    todo = workspace / AUDIT_TARGETS["local_ai_todo"]
    if not todo.exists():
        todo.write_text(
            "# Local AI TODO\n\nRecord unresolved manuscript-level language, logic, or meaning-change questions here.\n",
            encoding="utf-8",
        )
    checklist = workspace / AUDIT_TARGETS["human_review_checklist"]
    if not checklist.exists():
        checklist.write_text(
            """# Human Review Checklist

- [ ] The polished manuscript is English-only.
- [ ] Paragraph flow is smooth within and across sections.
- [ ] The argument chain is continuous from introduction to conclusion.
- [ ] Redundant or contradictory claims have been merged, softened, or flagged.
- [ ] Terminology, abbreviations, citation markers, and figure/table references are consistent.
- [ ] `language_logic_change_log.csv` lists substantive edits with original and revised excerpts.
- [ ] No new facts, citations, data, mechanisms, or materials systems were added during polishing.
- [ ] Meaning-change risks are ready to seed sentence-level fact-checking.
""".strip()
            + "\n",
            encoding="utf-8",
        )


def _write_output_template(template_dir: Path) -> None:
    _write_md_if_missing(template_dir / OUTPUT_TARGETS["polished_manuscript"], "# Polished Manuscript\n\n")
    _write_md_if_missing(template_dir / OUTPUT_TARGETS["revision_report"], "# Language and Logic Revision Report\n\n")
    write_csv_if_missing(template_dir / AUDIT_TARGETS["language_logic_change_log"], LANGUAGE_LOGIC_CHANGE_LOG_HEADERS)
    write_csv_if_missing(template_dir / AUDIT_TARGETS["language_logic_issue_register"], LANGUAGE_LOGIC_ISSUE_HEADERS)
    write_csv_if_missing(template_dir / AUDIT_TARGETS["meaning_change_risk_register"], MEANING_CHANGE_RISK_HEADERS)
    _write_md_if_missing(template_dir / AUDIT_TARGETS["local_ai_todo"], "# Local AI TODO\n\n")
    (template_dir / "ONLINE_AI_OUTPUT_MANIFEST.json").write_text(
        json.dumps(
            {
                "package_type": "manuscript_language_logic_output",
                "notes": "Fill this language-and-logic polishing template and return it as a zip/folder. Include language_logic_change_log.csv as the concrete what-changed-where audit trail. Do not add facts or perform formal fact-checking.",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def _copy_manuscript_context(workspace: Path, dest: Path) -> None:
    rels = [
        "manuscript_language_manifest.json",
        "manuscript_language_progress.json",
        "01_inputs",
        "05_audit/human_review_checklist.md",
    ]
    for rel in rels:
        src = workspace / rel
        if src.is_dir():
            for path in src.rglob("*"):
                if path.is_file() and path.suffix.lower() in {".md", ".txt", ".csv", ".json", ".jsonl"}:
                    target = dest / path.relative_to(workspace)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, target)
        elif src.is_file():
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)


def _write_pack_readme(pack_dir: Path) -> None:
    (pack_dir / "README_UPLOAD_TO_ONLINE_AI.md").write_text(
        """# Manuscript Language and Logic Polishing Input Pack

1. Upload this package to the online AI.
2. Ask it to read `ONLINE_AI_PROMPT_MANUSCRIPT_LANGUAGE_LOGIC.md`.
3. It should polish `manuscript_context/01_inputs/merged_manuscript_raw.md` in English only.
4. It must fill `language_logic_change_log.csv` with concrete original/revised edit records.
5. It must return the filled `OUTPUT_PACKAGE_TEMPLATE/`.
6. Merge the returned package locally with `reviewflow-step10 language-logic-merge-online-output`.
""".strip()
        + "\n",
        encoding="utf-8",
    )


def _write_pack_manifest(pack_dir: Path, prompt_file: Path) -> None:
    payload = {
        "package_type": "manuscript_language_logic_input",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "prompt_file": prompt_file.name,
        "output_template_dir": ONLINE_OUTPUT_TEMPLATE_DIR,
        "merge_instruction": "reviewflow-step10 language-logic-merge-online-output --workspace <manuscript language workspace> --input <returned zip/folder>",
    }
    (pack_dir / "ONLINE_INPUT_MANIFEST.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _append_todo_markdown(dest: Path, src: Path, *, source_name: str) -> None:
    old = dest.read_text(encoding="utf-8", errors="ignore") if dest.exists() else ""
    new = src.read_text(encoding="utf-8", errors="ignore").strip()
    if not new:
        return
    stamp = datetime.now().isoformat(timespec="seconds")
    block = f"\n\n---\n\n## Online language-logic TODO imported at {stamp}\n\nSource package: `{source_name}`\n\n{new}\n"
    backup_if_needed(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text((old.rstrip() + block).strip() + "\n", encoding="utf-8")


def _find_candidate_file(root: Path, preferred_rel: str, basename: str) -> Path | None:
    preferred = [p for p in root.rglob(Path(preferred_rel).name) if p.is_file() and _path_endswith(p, preferred_rel)]
    if preferred:
        return _best_candidate(preferred)
    matches = [p for p in root.rglob(basename) if p.is_file()]
    return _best_candidate(matches) if matches else None


def _path_endswith(path: Path, rel: str) -> bool:
    parts = tuple(path.parts)
    rel_parts = tuple(Path(rel).parts)
    if len(parts) < len(rel_parts):
        return False
    return tuple(parts[-len(rel_parts) :]) == rel_parts


def _best_candidate(paths: list[Path]) -> Path:
    def score(path: Path) -> tuple[int, int]:
        joined = " ".join(part.lower() for part in path.parts)
        template_penalty = 1 if "output_package_template" in joined else 0
        return (template_penalty, -(path.stat().st_size if path.exists() else 0))

    return sorted(paths, key=score)[0]


def _load_manifest(workspace: Path) -> dict[str, Any]:
    path = workspace / "manuscript_language_manifest.json"
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return payload if isinstance(payload, dict) else {}


def _write_csv(path: Path, headers: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow({h: clean_text(row.get(h, "")) for h in headers})


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _write_md_if_missing(path: Path, text: str) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def _append_action_log(workspace: Path, *, phase: str, action: str, target: str, reason: str, output_file_or_plan_id: str, human_review: str) -> None:
    path = workspace / AUDIT_TARGETS["ai_action_log"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("# AI Action Log\n\n| time | phase | action | target | reason | output_file_or_plan_id | human_review |\n|---|---|---|---|---|---|---|\n", encoding="utf-8")
    with path.open("a", encoding="utf-8") as f:
        f.write(
            "| {time} | {phase} | {action} | {target} | {reason} | {out} | {review} |\n".format(
                time=datetime.now().isoformat(timespec="seconds"),
                phase=_escape_md_cell(phase),
                action=_escape_md_cell(action),
                target=_escape_md_cell(target),
                reason=_escape_md_cell(reason),
                out=_escape_md_cell(output_file_or_plan_id),
                review=_escape_md_cell(human_review),
            )
        )


def _target_done(path: Path) -> bool:
    if path.suffix.lower() == ".csv":
        return bool(read_csv_rows(path))
    return _has_meaningful_manuscript_markdown(path)


def _has_meaningful_manuscript_markdown(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
    except Exception:
        return False
    if not text:
        return False
    non_heading = "\n".join(line for line in text.splitlines() if not _markdown_heading(line)).strip()
    if not non_heading:
        return False
    lowered = text.casefold()
    placeholders = [
        "awaiting online ai output",
        "awaiting local ai output",
        "no completed stage4 section drafts were found",
    ]
    if any(marker in lowered for marker in placeholders) and len(text) < 600:
        return False
    return has_meaningful_markdown(path)


def _next_actions(status: str) -> list[str]:
    mapping = {
        "not_created": ["Run make-language-logic-workspace after title, introduction, body, and conclusion drafts exist."],
        "no_merged_manuscript": ["Check the Stage4 root and make sure completed section drafts exist."],
        "ready_for_online_language_logic_polish": ["Create the online language-logic package and ask the online AI to fill the output template."],
        "polished_manuscript_contains_non_english_text": ["Remove non-English text from manuscript_language_polished.md before sentence-level fact-checking."],
        "polished_manuscript_missing_change_log": ["Fill language_logic_change_log.csv with concrete original/revised edit records before sentence-level fact-checking."],
        "manuscript_language_logic_ready_for_factcheck": ["Use manuscript_language_polished.md, language_logic_change_log.csv, and meaning_change_risk_register.csv as inputs for sentence-level fact-checking."],
    }
    return mapping.get(status, ["Review manuscript_language_progress.json."])


def _open_status(value: Any) -> bool:
    text = clean_text(value).lower()
    return text in {"", "open", "pending", "todo", "needs_review", "human_review", "unresolved", "requires_human_review"}


def _zip_dir(src: Path, dest_zip: Path) -> None:
    with zipfile.ZipFile(dest_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in src.rglob("*"):
            if path.is_file():
                zf.write(path, path.relative_to(src))


def _normalize_heading(value: str) -> str:
    return re.sub(r"\s+", " ", clean_text(value).strip("#:：").casefold())


def _count_cjk(text: str) -> int:
    return len(re.findall(r"[\u3400-\u9fff]", text or ""))


def _safe_rel(path: Path, root: Path) -> str:
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def _escape_md_cell(value: Any) -> str:
    return clean_text(value).replace("|", "\\|").replace("\n", " ")
