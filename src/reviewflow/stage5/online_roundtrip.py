from __future__ import annotations

import csv
import json
import shutil
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from reviewflow.step07.section_pack import section_slug
from reviewflow.step10.common import clean_text

from .workspace import (
    AUDIT_TARGETS,
    CLAIM_ISSUE_HEADERS,
    FACT_CHECK_HEADERS,
    OUTPUT_TARGETS,
    REVISION_HEADERS,
    STAGE5_DIRNAME,
    STYLE_HEADERS,
    append_csv_rows,
    backup_if_needed,
    build_online_ai_prompt,
    build_prompt_context,
    has_meaningful_markdown,
    load_stage4_manifest,
    make_stage5_workspace,
    read_csv_rows,
    refresh_stage5_progress,
    stage5_dir_for,
    write_csv_if_missing,
)

ONLINE_ROUNDTRIP_DIR = "07_online_roundtrip"
ONLINE_OUTPUT_TEMPLATE_DIR = "OUTPUT_PACKAGE_TEMPLATE"


@dataclass(frozen=True)
class Stage5OnlinePackResult:
    stage4_workspace: Path
    stage5_dir: Path
    pack_dir: Path
    zip_file: Path
    prompt_file: Path
    output_template_dir: Path


@dataclass(frozen=True)
class Stage5OnlineMergeResult:
    stage4_workspace: Path
    stage5_dir: Path
    source: Path
    extract_dir: Path
    copied_markdown_outputs: list[str]
    merged_csv_outputs: list[str]
    appended_todo_files: list[str]
    progress: dict[str, Any]


def make_stage5_online_input_pack(
    stage4_workspace: str | Path,
    *,
    outdir: str | Path | None = None,
    target_journal: str = "",
    style_examples: str | Path | None = None,
    writing_language: str | None = None,
) -> Stage5OnlinePackResult:
    """Create a self-contained online package for section-level Step 10."""
    ws = Path(stage4_workspace).expanduser().resolve()
    result = make_stage5_workspace(
        ws,
        target_journal=target_journal,
        style_examples=style_examples,
        writing_language=writing_language,
    )
    manifest = load_stage4_manifest(ws)
    section = clean_text(manifest.get("section")) or ws.name
    section_title = clean_text(manifest.get("section_title"))
    stage5_dir = stage5_dir_for(ws)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    root = Path(outdir).expanduser().resolve() if outdir else stage5_dir / ONLINE_ROUNDTRIP_DIR
    pack_dir = root / f"input_{section_slug(section)}_step10_{stamp}"
    if pack_dir.exists():
        shutil.rmtree(pack_dir)
    (pack_dir / "section_context").mkdir(parents=True, exist_ok=True)
    (pack_dir / "stage5_context").mkdir(parents=True, exist_ok=True)
    _copy_section_context(ws, pack_dir / "section_context")
    _copy_stage5_context(stage5_dir, pack_dir / "stage5_context")

    ctx = build_prompt_context(
        ws,
        section=section,
        section_title=section_title,
        writing_language=clean_text(writing_language) or clean_text(manifest.get("writing_language")) or "English",
        target_journal=target_journal,
        style_examples_path=_stage5_style_file(stage5_dir),
    )
    prompt_file = pack_dir / f"ONLINE_AI_PROMPT_STEP10_SECTION_{section_slug(section)}.md"
    prompt_file.write_text(build_online_ai_prompt(ctx).strip() + "\n", encoding="utf-8")
    _write_pack_readme(pack_dir, section, section_title)
    _write_output_template(pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR, section, section_title)
    _write_pack_manifest(pack_dir, section, section_title, prompt_file)

    zip_file = root / f"ONLINE_INPUT_STEP10_SECTION_{section_slug(section)}_{stamp}.zip"
    zip_file.parent.mkdir(parents=True, exist_ok=True)
    if zip_file.exists():
        zip_file.unlink()
    _zip_dir(pack_dir, zip_file)
    _append_action_log(stage5_dir, phase="online_roundtrip", action="make_online_input_pack", target=str(zip_file), reason="Step 10 online fact-check/polish package", output_file_or_plan_id=zip_file.name, human_review="not_required")
    refresh_stage5_progress(ws)
    return Stage5OnlinePackResult(ws, stage5_dir, pack_dir, zip_file, prompt_file, pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR)


def merge_stage5_online_output(stage4_workspace: str | Path, source: str | Path) -> Stage5OnlineMergeResult:
    """Merge an online AI Step 10 output zip/folder into the local Stage5 workspace."""
    ws = Path(stage4_workspace).expanduser().resolve()
    stage5_dir = stage5_dir_for(ws)
    if not (stage5_dir / "stage5_manifest.json").exists():
        make_stage5_workspace(ws)
    src = Path(source).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"Online output package not found: {src}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    extract_dir = stage5_dir / ONLINE_ROUNDTRIP_DIR / f"merged_online_output_{stamp}"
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
    csv_targets = {
        OUTPUT_TARGETS["section_fact_check"]: FACT_CHECK_HEADERS,
        AUDIT_TARGETS["claim_issue_register"]: CLAIM_ISSUE_HEADERS,
        AUDIT_TARGETS["revision_decision_register"]: REVISION_HEADERS,
        AUDIT_TARGETS["style_issue_register"]: STYLE_HEADERS,
    }
    markdown_targets = [
        OUTPUT_TARGETS["fact_check_summary"],
        OUTPUT_TARGETS["polished_section"],
        OUTPUT_TARGETS["revision_report"],
    ]
    for rel, headers in csv_targets.items():
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if not found:
            continue
        dest = stage5_dir / rel
        write_csv_if_missing(dest, headers)
        count = append_csv_rows(dest, found, extra_defaults={"source_package": src.name})
        if count:
            merged_csv.append(rel)
    for rel in markdown_targets:
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if found and has_meaningful_markdown(found):
            dest = stage5_dir / rel
            backup_if_needed(dest)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(found.read_text(encoding="utf-8", errors="ignore").strip() + "\n", encoding="utf-8")
            copied_markdown.append(rel)
    for found in _find_polished_paragraph_files(extract_dir):
        if not has_meaningful_markdown(found):
            continue
        rel = f"03_outputs/revised_sections/{found.name}"
        dest = stage5_dir / rel
        backup_if_needed(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(found.read_text(encoding="utf-8", errors="ignore").strip() + "\n", encoding="utf-8")
        copied_markdown.append(rel)
    for name in ["LOCAL_AI_TODO.md", "ONLINE_AI_LOCAL_TODO.md", "local_ai_todo.md"]:
        for found in extract_dir.rglob(name):
            if has_meaningful_markdown(found):
                dest = stage5_dir / AUDIT_TARGETS["local_ai_todo"]
                _append_todo_markdown(dest, found, source_name=src.name)
                appended_todos.append(str(found.relative_to(extract_dir)))
    _append_action_log(
        stage5_dir,
        phase="online_roundtrip",
        action="merge_online_output_package",
        target=str(src),
        reason=f"markdown={len(copied_markdown)}, csv={len(merged_csv)}, todos={len(appended_todos)}",
        output_file_or_plan_id=str(extract_dir.relative_to(stage5_dir)),
        human_review="pending",
    )
    progress = refresh_stage5_progress(ws)
    return Stage5OnlineMergeResult(
        stage4_workspace=ws,
        stage5_dir=stage5_dir,
        source=src,
        extract_dir=extract_dir,
        copied_markdown_outputs=copied_markdown,
        merged_csv_outputs=merged_csv,
        appended_todo_files=appended_todos,
        progress=progress,
    )


def _copy_section_context(ws: Path, dest: Path) -> None:
    rels = [
        "stage4_manifest.json",
        "stage4_progress.json",
        "00_overview",
        "01_inputs",
        "03_outputs/07_section_literature_analysis.md",
        "03_outputs/08_paragraph_outline.md",
        "03_outputs/09_section_draft.md",
        "03_outputs/09_section_completion_report.md",
        "03_outputs/09_paragraphs",
        "05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md",
        "05_audit/evidence_closure_todo_register.csv",
        "05_audit/evidence_gap_register.csv",
        "05_audit/fulltext_request_register.csv",
        "05_audit/supplement_candidate_register.csv",
        "05_audit/human_review_checklist.md",
    ]
    for rel in rels:
        src = ws / rel
        if src.is_dir():
            for path in src.rglob("*"):
                if path.is_file() and path.suffix.lower() in {".md", ".txt", ".csv", ".json", ".jsonl"}:
                    target = dest / path.relative_to(ws)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, target)
        elif src.is_file():
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)


def _copy_stage5_context(stage5_dir: Path, dest: Path) -> None:
    rels = [
        "stage5_manifest.json",
        "stage5_progress.json",
        "01_inputs",
        "02_ai_prompts",
        "03_outputs/fact_checks/section_fact_check.csv",
        "05_audit/claim_issue_register.csv",
        "05_audit/revision_decision_register.csv",
        "05_audit/style_issue_register.csv",
        "05_audit/human_review_checklist.md",
    ]
    for rel in rels:
        src = stage5_dir / rel
        if src.is_dir():
            for path in src.rglob("*"):
                if path.is_file() and path.suffix.lower() in {".md", ".txt", ".csv", ".json", ".jsonl"}:
                    target = dest / path.relative_to(stage5_dir)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, target)
        elif src.is_file():
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)


def _stage5_style_file(stage5_dir: Path) -> Path:
    inputs = stage5_dir / "01_inputs"
    matches = sorted(inputs.glob("target_style_examples*"))
    return matches[0] if matches else inputs / "target_style_examples.md"


def _write_output_template(template_dir: Path, section: str, title: str) -> None:
    write_csv_if_missing(template_dir / OUTPUT_TARGETS["section_fact_check"], FACT_CHECK_HEADERS)
    write_csv_if_missing(template_dir / AUDIT_TARGETS["claim_issue_register"], CLAIM_ISSUE_HEADERS)
    write_csv_if_missing(template_dir / AUDIT_TARGETS["revision_decision_register"], REVISION_HEADERS)
    write_csv_if_missing(template_dir / AUDIT_TARGETS["style_issue_register"], STYLE_HEADERS)
    _write_md_if_missing(
        template_dir / OUTPUT_TARGETS["fact_check_summary"],
        f"""# Fact-check summary — {section} {title}

## Counts

- total sentences:
- strong matches:
- partial matches:
- mismatches/hallucinations:
- N/A author-summary sentences:
- unresolved human-review items:

## Most important corrections

-
""",
    )
    _write_md_if_missing(
        template_dir / OUTPUT_TARGETS["polished_section"],
        f"# Polished section — {section} {title}\n\n",
    )
    _write_md_if_missing(
        template_dir / OUTPUT_TARGETS["revision_report"],
        f"""# Revision report — {section} {title}

- Fact-level corrections made:
- Claims downgraded or removed:
- Style changes:
- Human-review blockers:
""",
    )
    _write_md_if_missing(
        template_dir / "05_audit" / "LOCAL_AI_TODO.md",
        f"# Local AI TODO imported from online Step 10 package — {section} {title}\n\n",
    )
    (template_dir / "ONLINE_AI_OUTPUT_MANIFEST.json").parent.mkdir(parents=True, exist_ok=True)
    (template_dir / "ONLINE_AI_OUTPUT_MANIFEST.json").write_text(
        json.dumps(
            {
                "package_type": "stage5_step10_online_ai_output",
                "section": section,
                "section_title": title,
                "notes": "Fill this template and return it as a zip/folder. Local ReviewFlow will merge it into 10_factcheck_polish/.",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def _write_pack_readme(pack_dir: Path, section: str, title: str) -> None:
    (pack_dir / "README_UPLOAD_TO_ONLINE_AI.md").write_text(
        f"""# Step 10 online input pack — {section} {title}

1. Upload this package to the online AI.
2. Ask it to read `ONLINE_AI_PROMPT_STEP10_SECTION_{section_slug(section)}.md`.
3. It should fill `OUTPUT_PACKAGE_TEMPLATE/` and return a zip/folder.
4. Merge that returned package locally with `reviewflow-step10 stage5-merge-online-output`.

This package is section-scoped. Whole-manuscript consistency comes later, after all sections pass section-level fact-checking.
""".strip()
        + "\n",
        encoding="utf-8",
    )


def _write_pack_manifest(pack_dir: Path, section: str, title: str, prompt_file: Path) -> None:
    payload = {
        "package_type": "stage5_step10_online_ai_input",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "section": section,
        "section_title": title,
        "prompt_file": prompt_file.name,
        "output_template_dir": ONLINE_OUTPUT_TEMPLATE_DIR,
        "merge_instruction": "reviewflow-step10 stage5-merge-online-output --workspace <stage4 section workspace> --input <returned zip/folder>",
    }
    (pack_dir / "ONLINE_INPUT_MANIFEST.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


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


def _find_polished_paragraph_files(root: Path) -> list[Path]:
    out: list[Path] = []
    for path in root.rglob("*_polished.md"):
        name = path.name.upper()
        if path.is_file() and name.startswith("P") and "_POLISHED.MD" in name:
            out.append(path)
    return sorted(out)


def _append_todo_markdown(dest: Path, src: Path, *, source_name: str) -> None:
    old = dest.read_text(encoding="utf-8", errors="ignore") if dest.exists() else ""
    new = src.read_text(encoding="utf-8", errors="ignore").strip()
    if not new:
        return
    stamp = datetime.now().isoformat(timespec="seconds")
    block = f"\n\n---\n\n## Online Step 10 TODO imported at {stamp}\n\nSource package: `{source_name}`\n\n{new}\n"
    backup_if_needed(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text((old.rstrip() + block).strip() + "\n", encoding="utf-8")


def _write_md_if_missing(path: Path, text: str) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def _append_action_log(stage5_dir: Path, *, phase: str, action: str, target: str, reason: str, output_file_or_plan_id: str, human_review: str) -> None:
    path = stage5_dir / AUDIT_TARGETS["ai_action_log"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("# AI action log\n\n| time | phase | action | target | reason | output_file_or_plan_id | human_review |\n|---|---|---|---|---|---|---|\n", encoding="utf-8")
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


def _zip_dir(src: Path, dest_zip: Path) -> None:
    with zipfile.ZipFile(dest_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in src.rglob("*"):
            if path.is_file():
                zf.write(path, path.relative_to(src))


def _escape_md_cell(value: Any) -> str:
    return clean_text(value).replace("|", "\\|").replace("\n", " ")
