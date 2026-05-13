from __future__ import annotations

import csv
import json
import re
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from reviewflow.step07.section_pack import section_prefix, section_slug
from reviewflow.step10.common import clean_text

STAGE5_WORKFLOW_STEP = "stage5_10_factcheck_polish"
STAGE5_DIRNAME = "10_factcheck_polish"
PLACEHOLDER_MARKER = "等待 AI 输出"

OUTPUT_TARGETS = {
    "section_fact_check": "03_outputs/fact_checks/section_fact_check.csv",
    "fact_check_summary": "03_outputs/fact_checks/FACT_CHECK_SUMMARY.md",
    "fact_checked_section": "03_outputs/fact_checks/section_factchecked_for_polish.md",
    "polished_section": "03_outputs/revised_sections/section_polished.md",
    "revision_report": "03_outputs/revision_report.md",
}

AUDIT_TARGETS = {
    "ai_action_log": "05_audit/AI_ACTION_LOG.md",
    "claim_issue_register": "05_audit/claim_issue_register.csv",
    "revision_decision_register": "05_audit/revision_decision_register.csv",
    "style_issue_register": "05_audit/style_issue_register.csv",
    "local_ai_todo": "05_audit/LOCAL_AI_TODO.md",
    "human_review_checklist": "05_audit/human_review_checklist.md",
}

PROMPT_TARGETS = {
    "local_execution": "02_ai_prompts/{prefix}_10_LOCAL_FACTCHECK_PROMPT.md",
    "online_roundtrip": "02_ai_prompts/{prefix}_10_ONLINE_POLISH_PROMPT.md",
}

FACT_CHECK_HEADERS = [
    "sentence_id",
    "paragraph_id",
    "original_sentence",
    "citations",
    "core_claim",
    "check_result",
    "evidence_refs",
    "evidence_quote_or_summary",
    "issue_type",
    "recommended_fix",
    "requires_human_review",
    "status",
    "source_package",
]

CLAIM_ISSUE_HEADERS = [
    "issue_id",
    "paragraph_id",
    "sentence_id",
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

REVISION_HEADERS = [
    "revision_id",
    "paragraph_id",
    "sentence_id",
    "change_type",
    "original_text",
    "revised_text",
    "reason",
    "fact_check_status",
    "human_decision",
    "status",
    "source_package",
]

STYLE_HEADERS = [
    "issue_id",
    "paragraph_id",
    "text_span",
    "style_dimension",
    "diagnosis",
    "suggested_direction",
    "priority",
    "status",
    "source_package",
]


@dataclass(frozen=True)
class Stage5WorkspaceResult:
    stage4_workspace: Path
    stage5_dir: Path
    section: str
    section_title: str
    local_prompt_file: Path
    online_prompt_file: Path
    manifest_file: Path
    progress_file: Path
    paragraph_count: int


def stage5_dir_for(stage4_workspace: str | Path) -> Path:
    return Path(stage4_workspace).expanduser().resolve() / STAGE5_DIRNAME


def make_stage5_workspace(
    stage4_workspace: str | Path,
    *,
    target_journal: str = "",
    style_examples: str | Path | None = None,
    writing_language: str | None = None,
) -> Stage5WorkspaceResult:
    """Create the section-level Step 10 fact-check and polish workspace.

    Stage 5 intentionally lives under each Stage 4 section workspace so the
    fact-checking context remains close to the exact paragraphs, evidence
    closure report, and audit registers that produced the draft.
    """
    stage4_ws = Path(stage4_workspace).expanduser().resolve()
    manifest = load_stage4_manifest(stage4_ws)
    section = clean_text(manifest.get("section")) or stage4_ws.name
    section_title = clean_text(manifest.get("section_title"))
    language = clean_text(writing_language) or clean_text(manifest.get("writing_language")) or "English"
    stage5_dir = stage5_dir_for(stage4_ws)
    for rel in [
        "01_inputs",
        "02_ai_prompts",
        "03_outputs/fact_checks",
        "03_outputs/revised_sections",
        "04_versions",
        "05_audit",
        "07_online_roundtrip",
    ]:
        (stage5_dir / rel).mkdir(parents=True, exist_ok=True)

    style_copy = _write_or_copy_style_examples(stage5_dir, style_examples)
    _write_input_readme(stage5_dir, stage4_ws, section, section_title, target_journal, style_copy)
    _write_output_placeholders(stage5_dir, stage4_ws, section, section_title)
    _write_audit_placeholders(stage5_dir, section, section_title)

    prefix = section_prefix(section)
    context = build_prompt_context(
        stage4_ws,
        section=section,
        section_title=section_title,
        writing_language=language,
        target_journal=target_journal,
        style_examples_path=style_copy,
    )
    local_prompt = stage5_dir / PROMPT_TARGETS["local_execution"].format(prefix=prefix)
    online_prompt = stage5_dir / PROMPT_TARGETS["online_roundtrip"].format(prefix=prefix)
    local_prompt.write_text(build_local_ai_prompt(context).strip() + "\n", encoding="utf-8")
    online_prompt.write_text(build_online_ai_prompt(context).strip() + "\n", encoding="utf-8")

    manifest_payload = {
        "workflow_step": STAGE5_WORKFLOW_STEP,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "section": section,
        "section_title": section_title,
        "stage4_workspace": str(stage4_ws),
        "target_journal": target_journal,
        "writing_language": language,
        "style_examples_file": str(style_copy.relative_to(stage5_dir)) if _is_relative_to(style_copy, stage5_dir) else str(style_copy),
        "paragraph_files": [str(p.relative_to(stage4_ws)) for p in list_stage4_paragraph_files(stage4_ws)],
        "source_section_draft": "03_outputs/09_section_draft.md",
        "outputs": OUTPUT_TARGETS,
        "audit_files": AUDIT_TARGETS,
        "prompts": {
            "local_factcheck": str(local_prompt),
            "online_language_polish": str(online_prompt),
        },
        "execution_routes": ["local_ai_factcheck_prompt", "online_ai_language_polish_package"],
        "policy": {
            "fact_check_before_polish": True,
            "local_ai_owns_factcheck": True,
            "online_ai_owns_language_polish": True,
            "section_level_first": True,
            "whole_manuscript_pass": "only after all section-level fact checks are closed",
            "no_new_facts_during_polish": True,
        },
    }
    manifest_file = stage5_dir / "stage5_manifest.json"
    manifest_file.write_text(json.dumps(manifest_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_action_log(stage5_dir, phase="setup", action="make_stage5_workspace", target=str(stage5_dir), reason="initialize Step 10 split local fact-check / online polish workspace", output_file_or_plan_id="stage5_manifest.json", human_review="not_required")
    progress = refresh_stage5_progress(stage4_ws)
    return Stage5WorkspaceResult(
        stage4_workspace=stage4_ws,
        stage5_dir=stage5_dir,
        section=section,
        section_title=section_title,
        local_prompt_file=local_prompt,
        online_prompt_file=online_prompt,
        manifest_file=manifest_file,
        progress_file=stage5_dir / "stage5_progress.json",
        paragraph_count=int(progress.get("paragraph_count", 0)),
    )


def refresh_stage5_progress(stage4_workspace: str | Path, *, write: bool = True) -> dict[str, Any]:
    stage4_ws = Path(stage4_workspace).expanduser().resolve()
    stage5_dir = stage5_dir_for(stage4_ws)
    if not stage5_dir.exists():
        return {"workflow_step": STAGE5_WORKFLOW_STEP, "overall_status": "not_created", "stage5_dir": str(stage5_dir)}
    manifest = _load_stage5_manifest(stage5_dir)
    paragraph_files = list_stage4_paragraph_files(stage4_ws)
    fact_rows = read_csv_rows(stage5_dir / OUTPUT_TARGETS["section_fact_check"])
    claim_rows = read_csv_rows(stage5_dir / AUDIT_TARGETS["claim_issue_register"])
    revision_rows = read_csv_rows(stage5_dir / AUDIT_TARGETS["revision_decision_register"])
    style_rows = read_csv_rows(stage5_dir / AUDIT_TARGETS["style_issue_register"])
    revised_files = sorted((stage5_dir / "03_outputs" / "revised_sections").glob("*.md"))
    meaningful_revised = [p for p in revised_files if has_meaningful_markdown(p)]
    fact_checked_ready = has_meaningful_markdown(stage5_dir / OUTPUT_TARGETS["fact_checked_section"])
    polished_ready = has_meaningful_markdown(stage5_dir / OUTPUT_TARGETS["polished_section"])
    open_claim_issues = sum(1 for row in claim_rows if _open_status(row.get("status")))
    open_revision_decisions = sum(1 for row in revision_rows if _open_status(row.get("human_decision") or row.get("status")))
    open_style_issues = sum(1 for row in style_rows if _open_status(row.get("status")))
    unmatched = sum(1 for row in fact_rows if _is_factcheck_problem(row))
    if not fact_rows:
        status = "ready_for_local_factcheck"
    elif unmatched or open_claim_issues:
        status = "local_factcheck_issues_need_revision"
    elif not fact_checked_ready:
        status = "local_factcheck_done_needs_factchecked_draft"
    elif not polished_ready:
        status = "local_factcheck_done_ready_for_online_polish"
    elif open_revision_decisions or open_style_issues:
        status = "online_polish_needs_human_review"
    else:
        status = "section_stage5_ready_for_human_final_read"
    progress = {
        "workflow_step": STAGE5_WORKFLOW_STEP,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "overall_status": status,
        "stage5_dir": str(stage5_dir),
        "section": manifest.get("section", ""),
        "section_title": manifest.get("section_title", ""),
        "paragraph_count": len(paragraph_files),
        "fact_check_rows": len(fact_rows),
        "problem_fact_check_rows": unmatched,
        "open_claim_issues": open_claim_issues,
        "revision_decision_rows": len(revision_rows),
        "open_revision_decisions": open_revision_decisions,
        "style_issue_rows": len(style_rows),
        "open_style_issues": open_style_issues,
        "fact_checked_section_ready": fact_checked_ready,
        "polished_section_ready": polished_ready,
        "revised_markdown_files": [str(p.relative_to(stage5_dir)) for p in meaningful_revised],
        "outputs": {
            key: "done" if _target_done(stage5_dir / rel) else "missing"
            for key, rel in OUTPUT_TARGETS.items()
        },
        "next_actions": _next_actions(status),
    }
    if write:
        (stage5_dir / "stage5_progress.json").write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
    return progress


def load_stage4_manifest(stage4_ws: Path) -> dict[str, Any]:
    path = stage4_ws / "stage4_manifest.json"
    if not path.exists():
        raise FileNotFoundError(f"Stage4 workspace manifest not found: {path}")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid stage4_manifest.json: {path}") from exc
    if not isinstance(payload, dict):
        raise ValueError(f"Invalid stage4_manifest.json: {path}")
    return payload


def list_stage4_paragraph_files(stage4_ws: str | Path) -> list[Path]:
    root = Path(stage4_ws).expanduser().resolve() / "03_outputs" / "09_paragraphs"
    if not root.exists():
        return []
    out = []
    for path in sorted(root.glob("P*.md")):
        if re.fullmatch(r"P\d{2,3}\.md", path.name, flags=re.I) and has_meaningful_markdown(path):
            out.append(path)
    return out


def build_prompt_context(
    stage4_ws: str | Path,
    *,
    section: str,
    section_title: str,
    writing_language: str,
    target_journal: str,
    style_examples_path: Path,
) -> dict[str, Any]:
    stage4_ws = Path(stage4_ws).expanduser().resolve()
    stage5_dir = stage5_dir_for(stage4_ws)
    paragraph_files = list_stage4_paragraph_files(stage4_ws)
    paragraph_rows = []
    for path in paragraph_files:
        text = path.read_text(encoding="utf-8", errors="ignore")
        paragraph_rows.append(
            {
                "paragraph_id": path.stem.upper(),
                "relative_path": str(path.relative_to(stage4_ws)),
                "citations": ", ".join(extract_re_refs(text)),
                "chars": len(text),
            }
        )
    return {
        "section": section,
        "section_title": section_title,
        "writing_language": writing_language,
        "target_journal": target_journal or "未指定",
        "stage4_workspace": str(stage4_ws),
        "stage5_dir": str(stage5_dir),
        "section_draft": str(stage4_ws / "03_outputs" / "09_section_draft.md"),
        "paragraph_files": paragraph_rows,
        "paragraph_count": len(paragraph_rows),
        "literature_analysis": str(stage4_ws / "03_outputs" / "07_section_literature_analysis.md"),
        "paragraph_outline": str(stage4_ws / "03_outputs" / "08_paragraph_outline.md"),
        "evidence_report": str(stage4_ws / "05_audit" / "STEP8_EVIDENCE_RESOLUTION_REPORT.md"),
        "evidence_todo": str(stage4_ws / "05_audit" / "evidence_closure_todo_register.csv"),
        "human_checklist": str(stage4_ws / "05_audit" / "human_review_checklist.md"),
        "style_examples": str(style_examples_path),
    }


def build_local_ai_prompt(ctx: dict[str, Any]) -> str:
    paragraph_list = "\n".join(
        f"- `{row['paragraph_id']}`: `{row['relative_path']}`; refs: {row['citations'] or 'none detected'}; chars={row['chars']}"
        for row in ctx["paragraph_files"]
    ) or "- 未发现 `03_outputs/09_paragraphs/Pxx.md`；请先检查 Stage4 C 初稿是否完成。"
    return f"""# ReviewFlow Step 10 local AI prompt — fact-check only

你正在执行 ReviewFlow **Step 10A：本地事实核查**，对象是单个 section，而不是整篇合并稿。

本轮只做事实核查和事实层面的保守修订交接稿；**不要做目标期刊风格润色，不要追求句式漂亮**。语言精修会在 Step 10B 交给线上 AI，但线上 AI 只能基于你产出的事实核查表和事实修订稿工作。

## 0. Section context

- section: `{ctx['section']} {ctx['section_title']}`
- writing language: `{ctx['writing_language']}`
- Stage4 workspace: `{ctx['stage4_workspace']}`
- Step10 workspace: `{ctx['stage5_dir']}`

## 1. 必读输入

请按顺序读取这些本地文件：

1. Section draft: `{ctx['section_draft']}`
2. Paragraph files:
{paragraph_list}
3. Literature analysis: `{ctx['literature_analysis']}`
4. Paragraph outline: `{ctx['paragraph_outline']}`
5. Evidence closure report: `{ctx['evidence_report']}`
6. Evidence closure TODO table: `{ctx['evidence_todo']}`
7. Human review checklist: `{ctx['human_checklist']}`

如果某个文件不存在，请在 `05_audit/LOCAL_AI_TODO.md` 记录缺口，不要假装已经读取。

## 2. 逐句事实核查

对每个 `Pxx.md` 逐句拆分并核查，尤其是带 `[REXXX]` 引用的句子。只能基于本 section 的 Stage4 文献分析、段落文件、证据闭环报告和已登记全文/摘要状态，不得联网补充新事实，不得凭模型记忆给事实背书。

每个句子必须写入：

`{ctx['stage5_dir']}/03_outputs/fact_checks/section_fact_check.csv`

列名必须使用：

```csv
{','.join(FACT_CHECK_HEADERS)}
```

`check_result` 只能使用：`强匹配`、`部分匹配`、`不匹配或幻觉`、`N/A`。
`N/A` 只用于过渡句、段落导入句或作者概括句；必须说明它是否由后文文献群组合理支撑。

发现任何问题时，同时写入：

`{ctx['stage5_dir']}/05_audit/claim_issue_register.csv`

列名必须使用：

```csv
{','.join(CLAIM_ISSUE_HEADERS)}
```

## 3. 事实层面的保守修订交接稿

事实核查完成后，请输出一个只解决事实边界的交接稿：

`{ctx['stage5_dir']}/03_outputs/fact_checks/section_factchecked_for_polish.md`

这个文件是给线上 AI 做语言精修的唯一正文底稿。要求：

- 只做事实层面的删除、降级、加限制条件、拆分体系/条件、替换为已核实引用，或保留人工复核标记。
- 不做风格润色；不要把句子改得更“高级”。
- 对 `部分匹配` 和 `不匹配或幻觉`，不能静默保留；必须在 fact-check row、claim issue 或 TODO 中留下可追溯解释。
- 如果证据不足，宁可保守表达或保留 TODO，不要扩写。

同时输出：

`{ctx['stage5_dir']}/03_outputs/fact_checks/FACT_CHECK_SUMMARY.md`

必须列出：

- 逐句总数、强匹配、部分匹配、不匹配或幻觉、N/A 数量。
- 已删除/降级/加限制条件的核心 claim。
- 仍需人工读 PDF、表格、图注或补充材料的问题。
- 哪些段落已经可以进入线上语言精修。

## 4. 硬性边界

1. 事实核查以 section/paragraph 为单位完成；整篇合并稿只用于后续全局一致性检查。
2. 本地 AI 不做目标期刊风格润色；语言精修由线上 AI 在 Step 10B 完成。
3. 每个具体事实、材料体系、性能数据、机制解释、限制条件都必须有 `[REXXX]` 或明确写入人工复核。
4. 不得把 `[ONLINE_SUPP:*]`、raw DOI、未同步补文献写成正式引用。
5. 不得修改 Zotero、`.env.local`、PDF、密钥或 `zotero.sqlite`。
6. 保留作者原创表达空间：本轮只给事实核查结果和事实修订交接稿，方便后续精修和人工逐项接受或拒绝。

## 5. 完成后

最后运行或提示用户运行：

```bash
reviewflow-step10 stage5-progress --workspace "{ctx['stage4_workspace']}"
```
"""


def build_online_ai_prompt(ctx: dict[str, Any]) -> str:
    return f"""# ReviewFlow Step 10 online round-trip prompt — language polish only

你正在处理 ReviewFlow **Step 10B：线上语言精修** 的输入包。事实核查已经由本地 AI 在 Step 10A 完成；你不能重新做事实判断，也不能覆盖本地 fact-check 结论。

你不能访问用户本地 Zotero、MCP、PDF 或项目根目录；只能使用上传包内的 `section_context/`、`stage5_context/` 和 `target_style_examples`。

## 0. 当前 section

- section: `{ctx['section']} {ctx['section_title']}`
- writing language: `{ctx['writing_language']}`
- target journal/style: `{ctx['target_journal']}`

## 1. 任务边界

1. 只做语言精修：表达、衔接、段落节奏、术语一致性、目标期刊风格。
2. 不要逐句事实核查；不要修改 `section_fact_check.csv`；不要基于模型记忆或联网知识纠正事实。
3. 不要新增引用、机制、数据、性能结论或材料体系。
4. 对本地 fact-check 标记为不确定或需人工复核的句子，只能保守表达或保留 TODO，不能用漂亮语言掩盖。
5. 线上输出是“待本地合并和人工审查”的语言建议稿，不是最终稿。

## 2. 输入文件

请读取上传包中的：

- `stage5_context/03_outputs/fact_checks/section_factchecked_for_polish.md`，这是本轮语言精修的主正文底稿。
- `stage5_context/03_outputs/fact_checks/section_fact_check.csv`
- `stage5_context/03_outputs/fact_checks/FACT_CHECK_SUMMARY.md`
- `stage5_context/05_audit/claim_issue_register.csv`
- `stage5_context/stage5_manifest.json`
- `stage5_context/01_inputs/target_style_examples.md` 或同目录下的 style examples 文件
- 必要时参考 `section_context/03_outputs/09_section_draft.md` 和 `section_context/03_outputs/09_paragraphs/Pxx.md`，但不得绕过本地 fact-check 结论。

## 3. 输出包结构

请填充并返回 `OUTPUT_PACKAGE_TEMPLATE/`，不要只在聊天窗口输出正文。至少包含：

```text
03_outputs/revised_sections/section_polished.md
03_outputs/revision_report.md
05_audit/revision_decision_register.csv
05_audit/style_issue_register.csv
05_audit/LOCAL_AI_TODO.md
ONLINE_AI_OUTPUT_MANIFEST.json
```

CSV 必须保留模板表头。不要返回或修改 `section_fact_check.csv`；事实核查表只由本地 AI 维护。

## 4. 精修要求

语言精修必须以 `section_factchecked_for_polish.md` 为底稿。任何可能改变事实边界的措辞都必须写入 `revision_decision_register.csv`，并把 `fact_check_status` 填为对应句子的本地核查状态。如果某句话证据不够，优先保守降级或标人工复核，不要扩写。
"""


def extract_re_refs(text: str) -> list[str]:
    refs = {f"RE{int(m.group(1)):03d}" for m in re.finditer(r"\bRE\s*[-_]?\s*(\d{1,6})\b", text, flags=re.I)}
    return sorted(refs)


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            return [{str(k): clean_text(v) for k, v in row.items() if k is not None} for row in csv.DictReader(f)]
    except Exception:
        return []


def has_meaningful_markdown(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
    except Exception:
        return False
    if not text:
        return False
    if PLACEHOLDER_MARKER in text and len(text) < 600:
        return False
    return True


def write_csv_if_missing(path: Path, headers: list[str], rows: list[dict[str, Any]] | None = None) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows or []:
            writer.writerow({h: clean_text(row.get(h, "")) for h in headers})


def append_csv_rows(dest: Path, src: Path, *, extra_defaults: dict[str, Any] | None = None) -> int:
    rows = [row for row in read_csv_rows(src) if any(clean_text(v) for v in row.values()) and clean_text(row.get("status")).lower() != "template"]
    if not rows:
        return 0
    headers, existing = read_csv_with_headers(dest)
    if not headers:
        headers = []
    defaults = extra_defaults or {}
    for row in rows:
        for key, value in defaults.items():
            row.setdefault(key, value)
        for key in row:
            if key not in headers:
                headers.append(key)
    for row in existing:
        for key in row:
            if key not in headers:
                headers.append(key)
    backup_if_needed(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in existing:
            writer.writerow({h: row.get(h, "") for h in headers})
        for row in rows:
            writer.writerow({h: row.get(h, "") for h in headers})
    return len(rows)


def read_csv_with_headers(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    if not path.exists():
        return [], []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            headers = list(reader.fieldnames or [])
            rows = [{str(k): clean_text(v) for k, v in row.items() if k is not None} for row in reader]
            return headers, rows
    except Exception:
        return [], []


def backup_if_needed(path: Path) -> Path | None:
    if not path.exists():
        return None
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stage5 = _infer_stage5_root(path)
    if stage5:
        try:
            rel = path.relative_to(stage5)
            backup = stage5 / "04_versions" / rel.parent / f"{path.name}.{stamp}.bak"
        except ValueError:
            backup = path.with_suffix(path.suffix + f".{stamp}.bak")
    else:
        backup = path.with_suffix(path.suffix + f".{stamp}.bak")
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup)
    return backup


def _load_stage5_manifest(stage5_dir: Path) -> dict[str, Any]:
    path = stage5_dir / "stage5_manifest.json"
    if not path.exists():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return payload if isinstance(payload, dict) else {}


def _write_or_copy_style_examples(stage5_dir: Path, style_examples: str | Path | None) -> Path:
    inputs = stage5_dir / "01_inputs"
    inputs.mkdir(parents=True, exist_ok=True)
    if style_examples:
        src = Path(style_examples).expanduser().resolve()
        if not src.exists():
            raise FileNotFoundError(f"Style examples file not found: {src}")
        dest = inputs / f"target_style_examples{src.suffix or '.md'}"
        if src != dest:
            shutil.copy2(src, dest)
        return dest
    dest = inputs / "target_style_examples.md"
    if not dest.exists():
        dest.write_text(
            "# Target style examples\n\n请把目标期刊范文段落或作者认可的风格样例放在这里。没有范文时，AI 只能做通用学术英文精修，不得模仿不存在的期刊风格。\n",
            encoding="utf-8",
        )
    return dest


def _write_input_readme(stage5_dir: Path, stage4_ws: Path, section: str, title: str, target_journal: str, style_copy: Path) -> None:
    readme = stage5_dir / "01_inputs" / "README.md"
    readme.write_text(
        f"""# Step 10 inputs — {section} {title}

This workspace performs section-level fact-checking and language polish after Stage4 drafting.

- Stage4 workspace: `{stage4_ws}`
- Source draft: `03_outputs/09_section_draft.md`
- Source paragraphs: `03_outputs/09_paragraphs/Pxx.md`
- Target journal/style: `{target_journal or 'not specified'}`
- Style examples: `{style_copy.name}`

Step 10 is split into two routes: local AI performs fact-checking and writes a conservative fact-checked handoff draft; online AI performs language polish from that handoff draft. Use whole-manuscript checks only after all sections have closed their section-level fact checks.
""".strip()
        + "\n",
        encoding="utf-8",
    )


def _write_output_placeholders(stage5_dir: Path, stage4_ws: Path, section: str, title: str) -> None:
    write_csv_if_missing(stage5_dir / OUTPUT_TARGETS["section_fact_check"], FACT_CHECK_HEADERS)
    summary = stage5_dir / OUTPUT_TARGETS["fact_check_summary"]
    if not summary.exists():
        summary.write_text(
            f"""# Fact-check summary — {section} {title}

{PLACEHOLDER_MARKER}。

## Required summary

- total sentences:
- strong matches:
- partial matches:
- mismatches/hallucinations:
- N/A author-summary sentences:
- issues requiring human review:
- paragraphs safe for language polish:
""".strip()
            + "\n",
            encoding="utf-8",
        )
    fact_checked = stage5_dir / OUTPUT_TARGETS["fact_checked_section"]
    if not fact_checked.exists():
        fact_checked.write_text(f"# Fact-checked section for polish — {section} {title}\n\n{PLACEHOLDER_MARKER}。\n", encoding="utf-8")
    polished = stage5_dir / OUTPUT_TARGETS["polished_section"]
    if not polished.exists():
        polished.write_text(f"# Polished section — {section} {title}\n\n{PLACEHOLDER_MARKER}。\n", encoding="utf-8")
    report = stage5_dir / OUTPUT_TARGETS["revision_report"]
    if not report.exists():
        report.write_text(
            f"""# Revision report — {section} {title}

{PLACEHOLDER_MARKER}。

## Required report

- Source fact-checked handoff used:
- Sentences requiring human review:
- Style changes based on target examples:
- Items not changed because local fact-check marked them uncertain:
""".strip()
            + "\n",
            encoding="utf-8",
        )
    for path in list_stage4_paragraph_files(stage4_ws):
        pid = path.stem.upper()
        out = stage5_dir / "03_outputs" / "revised_sections" / f"{pid}_polished.md"
        if not out.exists():
            out.write_text(f"# {pid} polished draft — {section} {title}\n\n{PLACEHOLDER_MARKER}。\n", encoding="utf-8")


def _write_audit_placeholders(stage5_dir: Path, section: str, title: str) -> None:
    action_log = stage5_dir / AUDIT_TARGETS["ai_action_log"]
    if not action_log.exists():
        action_log.write_text(
            f"""# AI action log — Step 10 {section} {title}

| time | phase | action | target | reason | output_file_or_plan_id | human_review |
|---|---|---|---|---|---|---|
""".strip()
            + "\n",
            encoding="utf-8",
        )
    write_csv_if_missing(stage5_dir / AUDIT_TARGETS["claim_issue_register"], CLAIM_ISSUE_HEADERS)
    write_csv_if_missing(stage5_dir / AUDIT_TARGETS["revision_decision_register"], REVISION_HEADERS)
    write_csv_if_missing(stage5_dir / AUDIT_TARGETS["style_issue_register"], STYLE_HEADERS)
    local_todo = stage5_dir / AUDIT_TARGETS["local_ai_todo"]
    if not local_todo.exists():
        local_todo.write_text(
            f"""# Local AI TODO — Step 10 {section} {title}

这里记录本地事实核查或线上语言精修阶段发现但不能自动解决的问题。

- 未能从 Stage4 证据闭环材料确认的句子。
- 需要人工读原文 PDF、表格、图注或补充材料的句子。
- 线上语言精修可能改变事实边界、需要作者确认的句子。
- 合并整篇后才可判断的术语统一、重复和跨 section 逻辑问题。
""".strip()
            + "\n",
            encoding="utf-8",
        )
    checklist = stage5_dir / AUDIT_TARGETS["human_review_checklist"]
    if not checklist.exists():
        checklist.write_text(
            f"""# Human review checklist — Step 10 {section} {title}

- [ ] 每个句子都有 fact-check row。
- [ ] 所有 `部分匹配` 和 `不匹配或幻觉` 均已删除、降级、加限制条件、换引用或标记人工复核。
- [ ] `section_factchecked_for_polish.md` 已作为线上语言精修底稿。
- [ ] 精修稿没有新增未核实事实、机制、数据或文献。
- [ ] `[ONLINE_SUPP:*]`、raw DOI、未同步补文献没有进入精修稿。
- [ ] 作者已逐项接受/拒绝 `revision_decision_register.csv` 中的重要修改。
- [ ] 合并整篇前，本 section 的术语、缩写和引用格式已基本统一。
""".strip()
            + "\n",
            encoding="utf-8",
        )


def _append_action_log(stage5_dir: Path, *, phase: str, action: str, target: str, reason: str, output_file_or_plan_id: str, human_review: str) -> None:
    path = stage5_dir / AUDIT_TARGETS["ai_action_log"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text("# AI action log\n\n| time | phase | action | target | reason | output_file_or_plan_id | human_review |\n|---|---|---|---|---|---|---|\n", encoding="utf-8")
    row = "| {time} | {phase} | {action} | {target} | {reason} | {out} | {review} |\n".format(
        time=datetime.now().isoformat(timespec="seconds"),
        phase=_escape_md_cell(phase),
        action=_escape_md_cell(action),
        target=_escape_md_cell(target),
        reason=_escape_md_cell(reason),
        out=_escape_md_cell(output_file_or_plan_id),
        review=_escape_md_cell(human_review),
    )
    with path.open("a", encoding="utf-8") as f:
        f.write(row)


def _target_done(path: Path) -> bool:
    if path.suffix.lower() == ".csv":
        return bool(read_csv_rows(path))
    return has_meaningful_markdown(path)


def _open_status(value: Any) -> bool:
    text = clean_text(value).lower()
    return text in {"", "open", "pending", "todo", "needs_review", "human_review", "unresolved", "requires_human_review"}


def _is_factcheck_problem(row: dict[str, str]) -> bool:
    result = clean_text(row.get("check_result")).lower()
    status = clean_text(row.get("status")).lower()
    review = clean_text(row.get("requires_human_review")).lower()
    if any(token in result for token in ["部分", "不匹配", "幻觉", "partial", "mismatch", "hallucination"]):
        return True
    if review in {"yes", "true", "1", "需要", "required"}:
        return True
    return status in {"open", "needs_review", "unresolved"}


def _next_actions(status: str) -> list[str]:
    mapping = {
        "not_created": ["Run make-stage5-workspace for each finished Stage4 section."],
        "ready_for_local_factcheck": ["Run the local AI fact-check prompt first."],
        "local_factcheck_issues_need_revision": ["Resolve claim issues locally before creating the online polish package."],
        "local_factcheck_done_needs_factchecked_draft": ["Write section_factchecked_for_polish.md before online language polish."],
        "local_factcheck_done_ready_for_online_polish": ["Create the online polish package and ask online AI to polish language only."],
        "online_polish_needs_human_review": ["Human author should accept/reject revision decisions and unresolved style issues."],
        "section_stage5_ready_for_human_final_read": ["Use this section in the later whole-manuscript consistency pass."],
    }
    return mapping.get(status, ["Review stage5_progress.json."])


def _infer_stage5_root(path: Path) -> Path | None:
    for parent in [path.parent, *path.parents]:
        if parent.name == STAGE5_DIRNAME and (parent / "stage5_manifest.json").exists():
            return parent
    return None


def _escape_md_cell(value: Any) -> str:
    return clean_text(value).replace("|", "\\|").replace("\n", " ")


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False
