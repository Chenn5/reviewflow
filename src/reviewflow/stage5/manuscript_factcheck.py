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

from reviewflow.step10.common import clean_text

from .manuscript_language import (
    AUDIT_TARGETS as LANGUAGE_AUDIT_TARGETS,
    INPUT_TARGETS as LANGUAGE_INPUT_TARGETS,
    OUTPUT_TARGETS as LANGUAGE_OUTPUT_TARGETS,
    default_manuscript_language_workspace,
)
from .workspace import append_csv_rows, backup_if_needed, has_meaningful_markdown, read_csv_rows, write_csv_if_missing

MANUSCRIPT_FACTCHECK_WORKFLOW_STEP = "stage5_manuscript_sentence_factcheck"
MANUSCRIPT_FACTCHECK_DIRNAME = "stage5_manuscript_factcheck"
ROUNDTRIP_DIR = "07_roundtrip"
OUTPUT_PACKAGE_TEMPLATE_DIR = "OUTPUT_PACKAGE_TEMPLATE"

INPUT_TARGETS = {
    "polished_manuscript": "01_inputs/manuscript_language_polished.md",
    "language_revision_report": "01_inputs/language_logic_revision_report.md",
    "language_change_log": "01_inputs/language_logic_change_log.csv",
    "meaning_change_risk_register": "01_inputs/meaning_change_risk_register.csv",
    "language_source_index": "01_inputs/manuscript_source_index.csv",
    "language_manifest": "01_inputs/manuscript_language_manifest.json",
    "sentence_inventory": "01_inputs/sentence_inventory.csv",
}

OUTPUT_TARGETS = {
    "factcheck_plan": "03_outputs/factcheck_plan.csv",
    "sentence_evidence_audit": "03_outputs/sentence_evidence_audit.csv",
    "factchecked_manuscript": "03_outputs/manuscript_factchecked.md",
    "factcheck_summary": "03_outputs/FACTCHECK_SUMMARY.md",
}

AUDIT_TARGETS = {
    "ai_action_log": "05_audit/AI_ACTION_LOG.md",
    "claim_issue_register": "05_audit/claim_issue_register.csv",
    "fulltext_followup_register": "05_audit/fulltext_followup_register.csv",
    "local_ai_todo": "05_audit/LOCAL_AI_TODO.md",
    "human_review_checklist": "05_audit/human_review_checklist.md",
}

PROMPT_TARGETS = {
    "local_factcheck": "02_ai_prompts/MANUSCRIPT_FACTCHECK_PROMPT.md",
}

SENTENCE_INVENTORY_HEADERS = [
    "sentence_id",
    "section",
    "paragraph_index",
    "sentence_index",
    "sentence_text",
    "citations",
    "language_risk_ids",
    "priority_hint",
    "status",
]

FACTCHECK_PLAN_HEADERS = [
    "sentence_id",
    "section",
    "sentence_text",
    "sentence_type",
    "core_claim",
    "citations",
    "language_risk_ids",
    "risk_priority",
    "required_evidence",
    "check_method",
    "status",
    "notes",
]

SENTENCE_AUDIT_HEADERS = [
    "sentence_id",
    "section",
    "sentence_text",
    "citations",
    "core_claim",
    "check_result",
    "evidence_refs",
    "evidence_access",
    "evidence_quote_or_summary",
    "issue_type",
    "recommended_fix",
    "applied_fix",
    "requires_human_review",
    "status",
    "source_package",
]

CLAIM_ISSUE_HEADERS = [
    "issue_id",
    "sentence_id",
    "section",
    "issue_type",
    "severity",
    "original_text",
    "citation_or_ref",
    "problem",
    "recommended_fix",
    "status",
    "resolved_by",
    "source_package",
]

FULLTEXT_FOLLOWUP_HEADERS = [
    "request_id",
    "sentence_id",
    "ref_or_doi",
    "zotero_key",
    "title",
    "reason",
    "required_evidence",
    "status",
    "source_package",
]


@dataclass(frozen=True)
class ManuscriptFactcheckWorkspaceResult:
    language_workspace: Path
    workspace: Path
    prompt_file: Path
    manifest_file: Path
    progress_file: Path
    sentence_count: int


@dataclass(frozen=True)
class ManuscriptFactcheckMergeResult:
    workspace: Path
    source: Path
    extract_dir: Path
    copied_markdown_outputs: list[str]
    merged_csv_outputs: list[str]
    appended_todo_files: list[str]
    progress: dict[str, Any]


def default_manuscript_factcheck_workspace(language_workspace: str | Path) -> Path:
    lang = Path(language_workspace).expanduser().resolve()
    return lang.parent / MANUSCRIPT_FACTCHECK_DIRNAME


def make_manuscript_factcheck_workspace(
    language_workspace: str | Path,
    *,
    outdir: str | Path | None = None,
) -> ManuscriptFactcheckWorkspaceResult:
    """Create the manuscript-level fact-check workspace from the polished draft."""
    lang = Path(language_workspace).expanduser().resolve()
    if not lang.exists():
        raise FileNotFoundError(f"Manuscript language workspace not found: {lang}")
    polished = lang / LANGUAGE_OUTPUT_TARGETS["polished_manuscript"]
    if not _has_factcheck_input_markdown(polished):
        raise FileNotFoundError(f"Polished manuscript is required before fact-checking: {polished}")
    workspace = Path(outdir).expanduser().resolve() if outdir else default_manuscript_factcheck_workspace(lang)
    for rel in [
        "01_inputs",
        "02_ai_prompts",
        "03_outputs",
        "04_versions",
        "05_audit",
        ROUNDTRIP_DIR,
    ]:
        (workspace / rel).mkdir(parents=True, exist_ok=True)

    _copy_language_inputs(lang, workspace)
    manuscript_text = (workspace / INPUT_TARGETS["polished_manuscript"]).read_text(encoding="utf-8", errors="ignore")
    risk_rows = read_csv_rows(workspace / INPUT_TARGETS["meaning_change_risk_register"])
    inventory_rows = build_sentence_inventory(manuscript_text, risk_rows)
    _write_csv(workspace / INPUT_TARGETS["sentence_inventory"], SENTENCE_INVENTORY_HEADERS, inventory_rows)
    _write_output_placeholders(workspace, inventory_rows)
    _write_audit_placeholders(workspace)

    language_manifest = _load_json(workspace / INPUT_TARGETS["language_manifest"])
    ctx = {
        "language_workspace": str(lang),
        "workspace": str(workspace),
        "stage4_root": clean_text(language_manifest.get("stage4_root")),
        "title": clean_text(language_manifest.get("title")) or _first_heading(manuscript_text) or "Untitled review manuscript",
        "sentence_count": len(inventory_rows),
    }
    prompt_file = workspace / PROMPT_TARGETS["local_factcheck"]
    prompt_file.write_text(build_manuscript_factcheck_prompt(ctx).strip() + "\n", encoding="utf-8")

    manifest = {
        "workflow_step": MANUSCRIPT_FACTCHECK_WORKFLOW_STEP,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "language_workspace": str(lang),
        "workspace": str(workspace),
        "stage4_root": ctx["stage4_root"],
        "title": ctx["title"],
        "sentence_count": len(inventory_rows),
        "inputs": INPUT_TARGETS,
        "outputs": OUTPUT_TARGETS,
        "audit_files": AUDIT_TARGETS,
        "prompts": PROMPT_TARGETS,
        "policy": {
            "factcheck_source_text": "language_polished_manuscript",
            "must_read_language_logic_change_log": True,
            "must_read_meaning_change_risk_register": True,
            "local_first_fulltext_policy": True,
            "no_language_rewrite_except_fact_boundary": True,
            "no_remote_commercial_fulltext_upload": True,
            "human_final_academic_decision_required": True,
        },
    }
    manifest_file = workspace / "manuscript_factcheck_manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_action_log(
        workspace,
        phase="setup",
        action="make_manuscript_factcheck_workspace",
        target=str(workspace),
        reason="initialize sentence-level fact-check from manuscript_language_polished.md",
        output_file_or_plan_id="manuscript_factcheck_manifest.json",
        human_review="not_required",
    )
    progress = refresh_manuscript_factcheck_progress(workspace)
    return ManuscriptFactcheckWorkspaceResult(
        language_workspace=lang,
        workspace=workspace,
        prompt_file=prompt_file,
        manifest_file=manifest_file,
        progress_file=workspace / "manuscript_factcheck_progress.json",
        sentence_count=int(progress.get("sentence_count", len(inventory_rows))),
    )


def refresh_manuscript_factcheck_progress(workspace: str | Path, *, write: bool = True) -> dict[str, Any]:
    ws = Path(workspace).expanduser().resolve()
    if not ws.exists():
        return {
            "workflow_step": MANUSCRIPT_FACTCHECK_WORKFLOW_STEP,
            "overall_status": "not_created",
            "workspace": str(ws),
        }
    inventory_rows = read_csv_rows(ws / INPUT_TARGETS["sentence_inventory"])
    plan_rows = read_csv_rows(ws / OUTPUT_TARGETS["factcheck_plan"])
    audit_rows = read_csv_rows(ws / OUTPUT_TARGETS["sentence_evidence_audit"])
    claim_rows = read_csv_rows(ws / AUDIT_TARGETS["claim_issue_register"])
    followup_rows = read_csv_rows(ws / AUDIT_TARGETS["fulltext_followup_register"])
    polished_ready = _has_factcheck_input_markdown(ws / INPUT_TARGETS["polished_manuscript"])
    factchecked_ready = _has_factcheck_output_markdown(ws / OUTPUT_TARGETS["factchecked_manuscript"])
    summary_ready = _has_factcheck_output_markdown(ws / OUTPUT_TARGETS["factcheck_summary"])
    problem_rows = sum(1 for row in audit_rows if _is_factcheck_problem(row))
    open_claim_issues = sum(1 for row in claim_rows if _open_status(row.get("status")))
    open_fulltext_followups = sum(1 for row in followup_rows if _open_status(row.get("status")))
    if not polished_ready:
        status = "missing_polished_manuscript"
    elif not audit_rows:
        status = "ready_for_local_sentence_factcheck"
    elif problem_rows or open_claim_issues or open_fulltext_followups:
        status = "factcheck_issues_need_resolution"
    elif not factchecked_ready:
        status = "factcheck_done_needs_factchecked_manuscript"
    else:
        status = "manuscript_factcheck_ready_for_final_copyedit"
    progress = {
        "workflow_step": MANUSCRIPT_FACTCHECK_WORKFLOW_STEP,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "overall_status": status,
        "workspace": str(ws),
        "sentence_count": len(inventory_rows),
        "plan_rows": len(plan_rows),
        "audit_rows": len(audit_rows),
        "problem_audit_rows": problem_rows,
        "claim_issue_rows": len(claim_rows),
        "open_claim_issues": open_claim_issues,
        "fulltext_followup_rows": len(followup_rows),
        "open_fulltext_followups": open_fulltext_followups,
        "polished_manuscript_ready": polished_ready,
        "factchecked_manuscript_ready": factchecked_ready,
        "factcheck_summary_ready": summary_ready,
        "outputs": {
            key: "done" if _target_done(ws / rel) else "missing"
            for key, rel in OUTPUT_TARGETS.items()
        },
        "next_actions": _next_actions(status),
    }
    if write:
        (ws / "manuscript_factcheck_progress.json").write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
    return progress


def merge_manuscript_factcheck_output(workspace: str | Path, source: str | Path) -> ManuscriptFactcheckMergeResult:
    ws = Path(workspace).expanduser().resolve()
    if not (ws / "manuscript_factcheck_manifest.json").exists():
        raise FileNotFoundError(f"Manuscript fact-check workspace not found: {ws}")
    src = Path(source).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"Fact-check output package not found: {src}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    extract_dir = ws / ROUNDTRIP_DIR / f"merged_factcheck_output_{stamp}"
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
    for rel in [OUTPUT_TARGETS["factchecked_manuscript"], OUTPUT_TARGETS["factcheck_summary"]]:
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if found and _has_factcheck_output_markdown(found):
            dest = ws / rel
            backup_if_needed(dest)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(found.read_text(encoding="utf-8", errors="ignore").strip() + "\n", encoding="utf-8")
            copied_markdown.append(rel)

    csv_targets = {
        OUTPUT_TARGETS["factcheck_plan"]: FACTCHECK_PLAN_HEADERS,
        OUTPUT_TARGETS["sentence_evidence_audit"]: SENTENCE_AUDIT_HEADERS,
        AUDIT_TARGETS["claim_issue_register"]: CLAIM_ISSUE_HEADERS,
        AUDIT_TARGETS["fulltext_followup_register"]: FULLTEXT_FOLLOWUP_HEADERS,
    }
    for rel, headers in csv_targets.items():
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if not found:
            continue
        dest = ws / rel
        if rel == OUTPUT_TARGETS["factcheck_plan"]:
            count = _replace_csv_rows(dest, found, headers)
        else:
            write_csv_if_missing(dest, headers)
            count = append_csv_rows(dest, found, extra_defaults={"source_package": src.name})
        if count:
            merged_csv.append(rel)

    for name in ["LOCAL_AI_TODO.md", "FACTCHECK_TODO.md", "local_ai_todo.md"]:
        for found in extract_dir.rglob(name):
            if has_meaningful_markdown(found):
                dest = ws / AUDIT_TARGETS["local_ai_todo"]
                _append_todo_markdown(dest, found, source_name=src.name)
                appended_todos.append(str(found.relative_to(extract_dir)))

    _append_action_log(
        ws,
        phase="factcheck_merge",
        action="merge_manuscript_factcheck_output",
        target=str(src),
        reason=f"markdown={len(copied_markdown)}, csv={len(merged_csv)}, todos={len(appended_todos)}",
        output_file_or_plan_id=str(extract_dir.relative_to(ws)),
        human_review="pending",
    )
    progress = refresh_manuscript_factcheck_progress(ws)
    return ManuscriptFactcheckMergeResult(
        workspace=ws,
        source=src,
        extract_dir=extract_dir,
        copied_markdown_outputs=copied_markdown,
        merged_csv_outputs=merged_csv,
        appended_todo_files=appended_todos,
        progress=progress,
    )


def build_sentence_inventory(manuscript_text: str, risk_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    section = "Title"
    paragraph_index = 0
    sentence_counter = 0
    risk_index = _build_risk_index(risk_rows)
    paragraphs: list[tuple[str, str, int]] = []
    for block in re.split(r"\n\s*\n", manuscript_text or ""):
        block = block.strip()
        if not block:
            continue
        heading = _markdown_heading(block.splitlines()[0])
        if heading:
            section = heading[1]
            rest = "\n".join(block.splitlines()[1:]).strip()
            if not rest:
                continue
            block = rest
        if block.startswith("|") or block.startswith("```"):
            continue
        paragraph_index += 1
        paragraphs.append((block, section, paragraph_index))
    for paragraph, section, current_paragraph_index in paragraphs:
        sentence_index = 0
        for sentence in _split_sentences(paragraph):
            cleaned = clean_text(sentence)
            if not cleaned:
                continue
            sentence_counter += 1
            sentence_index += 1
            sentence_id = f"S{sentence_counter:04d}"
            risk_ids = _matching_risk_ids(cleaned, risk_index)
            rows.append(
                {
                    "sentence_id": sentence_id,
                    "section": section,
                    "paragraph_index": str(current_paragraph_index),
                    "sentence_index": str(sentence_index),
                    "sentence_text": cleaned,
                    "citations": ", ".join(extract_re_refs(cleaned)),
                    "language_risk_ids": ", ".join(risk_ids),
                    "priority_hint": "high" if risk_ids else "",
                    "status": "pending",
                }
            )
    return rows


def build_manuscript_factcheck_prompt(ctx: dict[str, Any]) -> str:
    stage4_root = ctx.get("stage4_root") or "not recorded"
    return f"""# ReviewFlow manuscript-level sentence fact-check prompt

You are performing **formal fact-checking after language and logic polishing**. The only manuscript text to audit is the polished draft produced by the previous step.

## 0. Context

- manuscript title: `{ctx['title']}`
- fact-check workspace: `{ctx['workspace']}`
- language workspace: `{ctx['language_workspace']}`
- Stage4 source root: `{stage4_root}`
- sentence inventory rows: `{ctx['sentence_count']}`

## 1. Required input files

Read these files first:

1. `{ctx['workspace']}/01_inputs/manuscript_language_polished.md`
2. `{ctx['workspace']}/01_inputs/sentence_inventory.csv`
3. `{ctx['workspace']}/01_inputs/language_logic_change_log.csv`
4. `{ctx['workspace']}/01_inputs/meaning_change_risk_register.csv`
5. `{ctx['workspace']}/01_inputs/manuscript_source_index.csv`
6. `{ctx['workspace']}/01_inputs/language_logic_revision_report.md`

The polished manuscript is the authoritative text for this fact-check. Use the raw Stage4 drafts only as provenance/context, not as the text to edit.

## 2. Evidence policy

1. Check every sentence in `sentence_inventory.csv`; prioritize rows with `language_risk_ids` and rows in `language_logic_change_log.csv` where `factcheck_needed` is `yes` or `priority`.
2. Use formal `[REXXX]` citations, Stage4 section workspaces, Zotero/MCP metadata, local PDFs/full text, tables, figures, and existing evidence-closure reports as evidence.
3. Do not upload commercial full-text PDFs or copyrighted full-text excerpts to remote systems.
4. If evidence is unavailable, write a row in `05_audit/fulltext_followup_register.csv` and mark the sentence as requiring human review rather than guessing.
5. Do not add new citations or facts from memory. If a claim cannot be supported, downgrade, constrain, delete, or flag it.

## 3. Required outputs

Fill these files in the fact-check workspace:

```text
03_outputs/factcheck_plan.csv
03_outputs/sentence_evidence_audit.csv
03_outputs/manuscript_factchecked.md
03_outputs/FACTCHECK_SUMMARY.md
05_audit/claim_issue_register.csv
05_audit/fulltext_followup_register.csv
05_audit/LOCAL_AI_TODO.md
```

CSV headers must remain exactly as provided in the templates.

## 4. Audit table requirements

For each sentence, write one row to `sentence_evidence_audit.csv`.

`check_result` must be one of:

- `strong_match`
- `partial_match`
- `unsupported_or_hallucinated`
- `N/A`

Use `N/A` only for headings, pure transitions, or non-factual framing. Summary and outlook sentences are not automatically N/A; they must be traceable to body content or clearly marked as outlook grounded in prior challenges.

## 5. Fact-checked manuscript requirements

Write `03_outputs/manuscript_factchecked.md` using `manuscript_language_polished.md` as the base. Do not perform another style polish. Only make fact-boundary changes:

- delete unsupported claims;
- soften overclaims;
- add necessary conditions or scope limits;
- replace unsupported comparisons with supported wording;
- mark unresolved sentences with a concise TODO comment if human evidence review is required.

Preserve good language from the polished manuscript whenever the facts are supported.

## 6. Completion summary

In `FACTCHECK_SUMMARY.md`, include:

- total sentences audited;
- strong / partial / unsupported / N/A counts;
- high-priority language-risk sentences resolved;
- claims deleted, softened, or scoped;
- full-text or human-review blockers;
- whether the manuscript can proceed to final light copyedit.
"""


def _copy_language_inputs(language_workspace: Path, factcheck_workspace: Path) -> None:
    mappings = [
        (language_workspace / LANGUAGE_OUTPUT_TARGETS["polished_manuscript"], factcheck_workspace / INPUT_TARGETS["polished_manuscript"]),
        (language_workspace / LANGUAGE_OUTPUT_TARGETS["revision_report"], factcheck_workspace / INPUT_TARGETS["language_revision_report"]),
        (language_workspace / LANGUAGE_AUDIT_TARGETS["language_logic_change_log"], factcheck_workspace / INPUT_TARGETS["language_change_log"]),
        (language_workspace / LANGUAGE_AUDIT_TARGETS["meaning_change_risk_register"], factcheck_workspace / INPUT_TARGETS["meaning_change_risk_register"]),
        (language_workspace / LANGUAGE_INPUT_TARGETS["source_index_csv"], factcheck_workspace / INPUT_TARGETS["language_source_index"]),
        (language_workspace / "manuscript_language_manifest.json", factcheck_workspace / INPUT_TARGETS["language_manifest"]),
    ]
    for src, dest in mappings:
        dest.parent.mkdir(parents=True, exist_ok=True)
        if src.exists():
            shutil.copy2(src, dest)
        elif dest.suffix.lower() == ".csv":
            dest.write_text("", encoding="utf-8")
        else:
            dest.write_text("", encoding="utf-8")


def _write_output_placeholders(workspace: Path, inventory_rows: list[dict[str, str]]) -> None:
    plan = workspace / OUTPUT_TARGETS["factcheck_plan"]
    if not plan.exists():
        rows = [
            {
                "sentence_id": row.get("sentence_id", ""),
                "section": row.get("section", ""),
                "sentence_text": row.get("sentence_text", ""),
                "citations": row.get("citations", ""),
                "language_risk_ids": row.get("language_risk_ids", ""),
                "risk_priority": row.get("priority_hint", ""),
                "status": "pending",
            }
            for row in inventory_rows
        ]
        _write_csv(plan, FACTCHECK_PLAN_HEADERS, rows)
    write_csv_if_missing(workspace / OUTPUT_TARGETS["sentence_evidence_audit"], SENTENCE_AUDIT_HEADERS)
    factchecked = workspace / OUTPUT_TARGETS["factchecked_manuscript"]
    if not factchecked.exists():
        factchecked.write_text("# Fact-checked manuscript\n\nAwaiting local fact-check output.\n", encoding="utf-8")
    summary = workspace / OUTPUT_TARGETS["factcheck_summary"]
    if not summary.exists():
        summary.write_text("# Fact-check summary\n\nAwaiting local fact-check output.\n", encoding="utf-8")
    _write_output_template(workspace / ROUNDTRIP_DIR / OUTPUT_PACKAGE_TEMPLATE_DIR)


def _write_audit_placeholders(workspace: Path) -> None:
    action_log = workspace / AUDIT_TARGETS["ai_action_log"]
    if not action_log.exists():
        action_log.write_text(
            "# AI Action Log\n\n| time | phase | action | target | reason | output_file_or_plan_id | human_review |\n|---|---|---|---|---|---|---|\n",
            encoding="utf-8",
        )
    write_csv_if_missing(workspace / AUDIT_TARGETS["claim_issue_register"], CLAIM_ISSUE_HEADERS)
    write_csv_if_missing(workspace / AUDIT_TARGETS["fulltext_followup_register"], FULLTEXT_FOLLOWUP_HEADERS)
    todo = workspace / AUDIT_TARGETS["local_ai_todo"]
    if not todo.exists():
        todo.write_text("# Local AI TODO\n\nRecord unresolved evidence, full-text, citation, table, or human-review needs here.\n", encoding="utf-8")
    checklist = workspace / AUDIT_TARGETS["human_review_checklist"]
    if not checklist.exists():
        checklist.write_text(
            """# Human Review Checklist

- [ ] Fact-check was performed on `manuscript_language_polished.md`.
- [ ] Every sentence in `sentence_inventory.csv` has a corresponding audit row.
- [ ] Every `partial_match` and `unsupported_or_hallucinated` row has a conservative fix, issue row, or human-review TODO.
- [ ] High-priority language-risk rows were checked first.
- [ ] Full-text follow-up rows are resolved or explicitly accepted as human blockers.
- [ ] `manuscript_factchecked.md` only changes factual boundaries, not style for its own sake.
- [ ] The final author has accepted or rewritten all scientific decisions.
""".strip()
            + "\n",
            encoding="utf-8",
        )


def _write_output_template(template_dir: Path) -> None:
    _write_csv(template_dir / OUTPUT_TARGETS["factcheck_plan"], FACTCHECK_PLAN_HEADERS, [])
    _write_csv(template_dir / OUTPUT_TARGETS["sentence_evidence_audit"], SENTENCE_AUDIT_HEADERS, [])
    _write_csv(template_dir / AUDIT_TARGETS["claim_issue_register"], CLAIM_ISSUE_HEADERS, [])
    _write_csv(template_dir / AUDIT_TARGETS["fulltext_followup_register"], FULLTEXT_FOLLOWUP_HEADERS, [])
    _write_md_if_missing(template_dir / OUTPUT_TARGETS["factchecked_manuscript"], "# Fact-checked manuscript\n\n")
    _write_md_if_missing(template_dir / OUTPUT_TARGETS["factcheck_summary"], "# Fact-check summary\n\n")
    _write_md_if_missing(template_dir / AUDIT_TARGETS["local_ai_todo"], "# Local AI TODO\n\n")
    (template_dir / "FACTCHECK_OUTPUT_MANIFEST.json").write_text(
        json.dumps(
            {
                "package_type": "manuscript_sentence_factcheck_output",
                "notes": "Fill this template after auditing manuscript_language_polished.md. Do not perform stylistic rewriting except where needed to fix factual boundaries.",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def _split_sentences(paragraph: str) -> list[str]:
    text = re.sub(r"\s+", " ", paragraph.strip())
    if not text:
        return []
    protected: dict[str, str] = {}

    def protect(match: re.Match[str]) -> str:
        key = f"__PROTECTED_{len(protected)}__"
        protected[key] = match.group(0)
        return key

    text = re.sub(r"\[[^\]]+\]", protect, text)
    text = re.sub(r"\b(?:Fig|Figs|Eq|Eqs|Ref|Refs|Dr|Prof|et al)\.", protect, text)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(])", text)
    out = []
    for part in parts:
        for key, value in protected.items():
            part = part.replace(key, value)
        cleaned = clean_text(part)
        if cleaned:
            out.append(cleaned)
    return out


def extract_re_refs(text: str) -> list[str]:
    refs = {f"RE{int(m.group(1)):03d}" for m in re.finditer(r"\bRE\s*[-_]?\s*(\d{1,6})\b", text or "", flags=re.I)}
    return sorted(refs)


def _build_risk_index(risk_rows: list[dict[str, str]]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for idx, row in enumerate(risk_rows, start=1):
        risk_id = clean_text(row.get("risk_id")) or f"RISK{idx:03d}"
        for key in ["original_text", "revised_text_or_location"]:
            text = clean_text(row.get(key))
            if text and len(text) >= 20:
                out.append((risk_id, text))
    return out


def _matching_risk_ids(sentence: str, risk_index: list[tuple[str, str]]) -> list[str]:
    sentence_norm = _normalize_match_text(sentence)
    matches: list[str] = []
    for risk_id, text in risk_index:
        risk_norm = _normalize_match_text(text)
        if not risk_norm:
            continue
        if risk_norm in sentence_norm or sentence_norm in risk_norm:
            matches.append(risk_id)
    return sorted(set(matches))


def _normalize_match_text(text: str) -> str:
    return re.sub(r"\W+", " ", clean_text(text).casefold()).strip()


def _markdown_heading(line: str) -> tuple[int, str] | None:
    match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
    if not match:
        return None
    return len(match.group(1)), clean_text(match.group(2))


def _first_heading(text: str) -> str:
    for line in text.splitlines():
        heading = _markdown_heading(line)
        if heading:
            return heading[1]
    return ""


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return payload if isinstance(payload, dict) else {}


def _write_csv(path: Path, headers: list[str], rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow({h: clean_text(row.get(h, "")) for h in headers})


def _replace_csv_rows(dest: Path, src: Path, headers: list[str]) -> int:
    rows = [
        row
        for row in read_csv_rows(src)
        if any(clean_text(value) for value in row.values()) and clean_text(row.get("status")).lower() != "template"
    ]
    if not rows:
        return 0
    backup_if_needed(dest)
    _write_csv(dest, headers, rows)
    return len(rows)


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


def _append_todo_markdown(dest: Path, src: Path, *, source_name: str) -> None:
    old = dest.read_text(encoding="utf-8", errors="ignore") if dest.exists() else ""
    new = src.read_text(encoding="utf-8", errors="ignore").strip()
    if not new:
        return
    stamp = datetime.now().isoformat(timespec="seconds")
    block = f"\n\n---\n\n## Fact-check TODO imported at {stamp}\n\nSource package: `{source_name}`\n\n{new}\n"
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


def _target_done(path: Path) -> bool:
    if path.suffix.lower() == ".csv":
        return bool(read_csv_rows(path))
    return _has_factcheck_output_markdown(path)


def _has_factcheck_input_markdown(path: Path) -> bool:
    return _has_meaningful_markdown_without_placeholders(path, placeholders=["awaiting online ai output", "awaiting local ai output"])


def _has_factcheck_output_markdown(path: Path) -> bool:
    return _has_meaningful_markdown_without_placeholders(path, placeholders=["awaiting local fact-check output"])


def _has_meaningful_markdown_without_placeholders(path: Path, *, placeholders: list[str]) -> bool:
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
    if any(marker in lowered for marker in placeholders) and len(text) < 600:
        return False
    return has_meaningful_markdown(path)


def _is_factcheck_problem(row: dict[str, str]) -> bool:
    result = clean_text(row.get("check_result")).lower()
    status = clean_text(row.get("status")).lower()
    review = clean_text(row.get("requires_human_review")).lower()
    if review in {"yes", "true", "1", "需要", "required"}:
        return True
    resolved = status in {"resolved", "closed", "done", "accepted"}
    applied_fix = bool(clean_text(row.get("applied_fix")) or clean_text(row.get("recommended_fix")))
    if result in {"partial_match", "unsupported_or_hallucinated"}:
        return not (resolved and applied_fix)
    if any(token in result for token in ["partial", "unsupported", "hallucinated", "不匹配", "部分"]):
        return not (resolved and applied_fix)
    return status in {"", "open", "pending", "todo", "needs_review", "human_review", "unresolved", "requires_human_review"}


def _open_status(value: Any) -> bool:
    text = clean_text(value).lower()
    return text in {"", "open", "pending", "todo", "needs_review", "human_review", "unresolved", "requires_human_review"}


def _next_actions(status: str) -> list[str]:
    mapping = {
        "not_created": ["Run make-factcheck-workspace after manuscript language polish is complete."],
        "missing_polished_manuscript": ["Finish manuscript_language_polished.md before fact-checking."],
        "ready_for_local_sentence_factcheck": ["Copy MANUSCRIPT_FACTCHECK_PROMPT.md to local AI and audit every sentence."],
        "factcheck_issues_need_resolution": ["Resolve unsupported claims, open claim issues, and fulltext follow-ups."],
        "factcheck_done_needs_factchecked_manuscript": ["Write manuscript_factchecked.md from the audit decisions."],
        "manuscript_factcheck_ready_for_final_copyedit": ["Proceed to final light copyedit without changing factual boundaries."],
    }
    return mapping.get(status, ["Review manuscript_factcheck_progress.json."])


def _escape_md_cell(value: Any) -> str:
    return clean_text(value).replace("|", "\\|").replace("\n", " ")
