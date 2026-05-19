from __future__ import annotations

import csv
import json
import re
import shutil
import tempfile
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

from reviewflow.step10.common import clean_text

from .section_pack import section_slug
from .stage4_workspace import AUDIT_TARGETS, OUTPUT_TARGETS, PLACEHOLDER_MARKER, refresh_stage4_progress
from .stage4_introduction import (
    INTRODUCTION_PREP_SUMMARY,
    build_introduction_online_roundtrip_prompt,
    is_introduction_manifest,
    prepare_stage4_introduction_inputs,
)
from .stage4_conclusion import (
    CONCLUSION_PREP_SUMMARY,
    build_conclusion_online_roundtrip_prompt,
    is_conclusion_manifest,
    prepare_stage4_conclusion_inputs,
)

ONLINE_ROUNDTRIP_DIR = "07_online_roundtrip"
ONLINE_OUTPUT_TEMPLATE_DIR = "OUTPUT_PACKAGE_TEMPLATE"
DEFAULT_ONLINE_PHASE = "AB"

SUPPLEMENT_CANDIDATE_HEADERS = [
    "candidate_id", "paragraph_id", "title", "doi", "source", "publication_type", "study_type",
    "research_article_priority", "non_research_justification", "why_needed", "support_claim", "mcp_query",
    "decision", "status", "relation_to_section", "core_relevance", "directness", "fulltext_requirement",
    "fulltext_reason", "must_fetch_before_step9", "recommended_local_action", "evidence_access",
    "used_in_current_draft", "zotero_plan_id", "library_ops_plan_id", "zotero_sync_status", "sync_policy",
    "tags_to_apply", "ai_section_note", "ai_decision", "ai_decided_at", "human_review", "source_package",
]

FULLTEXT_REQUEST_HEADERS = [
    "request_id", "ref_or_doi", "zotero_key", "title", "paragraph_id", "reason", "requested_tool",
    "publisher_hint", "route_policy", "priority", "blocking_level", "plan_id", "library_ops_plan_id",
    "status", "evidence_access", "used_in_current_draft", "resolved_file_or_note", "failure_reason",
    "manual_supply_instruction", "sync_policy", "used_marked_at", "source_package",
]

ONLINE_TODO_HEADERS = [
    "todo_id", "paragraph_id", "todo_type", "target_ref_or_doi", "title", "reason", "required_local_tool",
    "blocking_level", "status", "resolved_by", "source_package",
]


@dataclass(frozen=True)
class Stage4OnlinePackResult:
    workspace: Path
    phase: str
    pack_dir: Path
    zip_file: Path
    prompt_file: Path
    output_template_dir: Path


@dataclass(frozen=True)
class Stage4OnlineMergeResult:
    workspace: Path
    source: Path
    extract_dir: Path
    copied_outputs: list[str]
    copied_paragraphs: list[str]
    merged_audit_files: list[str]
    appended_jsonl_files: list[str]
    appended_todo_files: list[str]
    progress: dict[str, Any]


def make_stage4_online_input_pack(
    workspace: str | Path,
    *,
    phase: str = DEFAULT_ONLINE_PHASE,
    outdir: str | Path | None = None,
    prepare_introduction: bool | None = None,
    introduction_query: str = "",
    max_introduction_reviews: int = 80,
    introduction_body_root: str | Path | None = None,
    prepare_conclusion: bool | None = None,
    conclusion_body_root: str | Path | None = None,
    conclusion_exemplar_dir: str | Path | None = None,
) -> Stage4OnlinePackResult:
    """Create a zip package for an online AI that cannot reliably call MCP.

    The package is intentionally self-contained: it includes the section seed
    context, existing A/B outputs if present, an online-specific prompt, and an
    output-package template that the online AI should fill and return.
    """
    ws = Path(workspace).expanduser().resolve()
    manifest = _load_manifest(ws)
    section = str(manifest.get("section") or ws.name)
    section_title = str(manifest.get("section_title") or "")
    phase_norm = _normalize_phase(phase)
    if is_introduction_manifest(manifest):
        prep_summary = ws / INTRODUCTION_PREP_SUMMARY
        should_prepare = prepare_introduction is True or (prepare_introduction is None and not prep_summary.exists())
        if should_prepare:
            prepare_stage4_introduction_inputs(
                ws,
                scopus_query=introduction_query,
                max_reviews=max_introduction_reviews,
                body_root=introduction_body_root,
            )
            manifest = _load_manifest(ws)
    if is_conclusion_manifest(manifest):
        prep_summary = ws / CONCLUSION_PREP_SUMMARY
        should_prepare = prepare_conclusion is True or (prepare_conclusion is None and not prep_summary.exists())
        if should_prepare:
            prepare_stage4_conclusion_inputs(
                ws,
                body_root=conclusion_body_root,
                exemplar_dir=conclusion_exemplar_dir,
            )
            manifest = _load_manifest(ws)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    root = Path(outdir).expanduser().resolve() if outdir else ws / ONLINE_ROUNDTRIP_DIR
    pack_dir = root / f"input_{section_slug(section)}_{phase_norm}_{stamp}"
    if pack_dir.exists():
        shutil.rmtree(pack_dir)
    (pack_dir / "section_context").mkdir(parents=True, exist_ok=True)
    (pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR / "03_outputs" / "09_paragraphs").mkdir(parents=True, exist_ok=True)
    (pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR / "05_audit").mkdir(parents=True, exist_ok=True)
    (pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR / "06_zotero_writeback").mkdir(parents=True, exist_ok=True)

    _copy_context_files(ws, pack_dir / "section_context")
    _write_online_readme(pack_dir, section, section_title, phase_norm)
    prompt = build_online_roundtrip_prompt(ws, manifest, phase=phase_norm)
    prompt_file = pack_dir / f"ONLINE_AI_PROMPT_SECTION_{section_slug(section)}_{phase_norm}.md"
    prompt_file.write_text(prompt.strip() + "\n", encoding="utf-8")
    _write_online_output_template(pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR, manifest, phase_norm)
    _write_online_manifest(pack_dir, manifest, phase_norm, prompt_file)

    zip_file = root / f"ONLINE_INPUT_SECTION_{section_slug(section)}_{phase_norm}_{stamp}.zip"
    zip_file.parent.mkdir(parents=True, exist_ok=True)
    if zip_file.exists():
        zip_file.unlink()
    _zip_dir(pack_dir, zip_file)
    _append_action_log(ws, phase="online_roundtrip", action="make_online_input_pack", target=str(zip_file), reason=f"phase={phase_norm}", output_file_or_plan_id=str(zip_file.name), human_review="not_required")
    refresh_stage4_progress(ws)
    return Stage4OnlinePackResult(ws, phase_norm, pack_dir, zip_file, prompt_file, pack_dir / ONLINE_OUTPUT_TEMPLATE_DIR)


def merge_stage4_online_output(
    workspace: str | Path,
    source: str | Path,
) -> Stage4OnlineMergeResult:
    """Merge an online AI output zip/folder into the local Stage4 workspace.

    Markdown outputs are copied into their canonical locations with backups.
    Audit CSVs are appended/expanded rather than overwritten. JSONL writeback
    plans are appended. Local TODO files are appended so the UI can surface them.
    """
    ws = Path(workspace).expanduser().resolve()
    _load_manifest(ws)
    src = Path(source).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"Online output package not found: {src}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    roundtrip_root = ws / ONLINE_ROUNDTRIP_DIR
    extract_dir = roundtrip_root / f"merged_online_output_{stamp}"
    if extract_dir.exists():
        shutil.rmtree(extract_dir)
    extract_dir.mkdir(parents=True, exist_ok=True)
    if src.is_file() and src.suffix.lower() == ".zip":
        with zipfile.ZipFile(src, "r") as zf:
            zf.extractall(extract_dir)
    elif src.is_dir():
        shutil.copytree(src, extract_dir / src.name, dirs_exist_ok=True)
    else:
        raise ValueError("source must be a .zip file or a directory")

    copied_outputs: list[str] = []
    copied_paragraphs: list[str] = []
    merged_audit_files: list[str] = []
    appended_jsonl_files: list[str] = []
    appended_todo_files: list[str] = []

    for key, rel in OUTPUT_TARGETS.items():
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if found and _has_meaningful_markdown(found):
            dest = ws / rel
            _backup_if_needed(dest)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(found.read_text(encoding="utf-8", errors="ignore").strip() + "\n", encoding="utf-8")
            copied_outputs.append(rel)

    for found in _find_paragraph_files(extract_dir):
        pid = found.stem.upper()
        if not re.fullmatch(r"P\d{2,3}", pid):
            continue
        if not _has_meaningful_markdown(found):
            continue
        rel = f"03_outputs/09_paragraphs/{pid}.md"
        dest = ws / rel
        _backup_if_needed(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(found.read_text(encoding="utf-8", errors="ignore").strip() + "\n", encoding="utf-8")
        copied_paragraphs.append(rel)

    for key, rel in AUDIT_TARGETS.items():
        if not rel.lower().endswith(".csv"):
            continue
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if found:
            appended = _append_csv_rows(ws / rel, found, extra_defaults={"source_package": src.name})
            if appended:
                merged_audit_files.append(rel)

    for rel in ["06_zotero_writeback/zotero_stage4_writeback_plan.jsonl"]:
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if found:
            count = _append_jsonl(ws / rel, found, extra_defaults={"source_package": src.name, "source": "online_ai_package"})
            if count:
                appended_jsonl_files.append(rel)

    for name in ["LOCAL_AI_TODO.md", "ONLINE_AI_LOCAL_TODO.md", "local_ai_todo.md"]:
        for found in extract_dir.rglob(name):
            if _has_meaningful_markdown(found):
                dest = ws / "05_audit" / "LOCAL_AI_TODO.md"
                _append_todo_markdown(dest, found, source_name=src.name)
                appended_todo_files.append(str(found.relative_to(extract_dir)))

    guard = _ensure_post_merge_online_supplement_guards(ws, source_name=src.name)
    if guard.get("created_fulltext_requests") and "05_audit/fulltext_request_register.csv" not in merged_audit_files:
        merged_audit_files.append("05_audit/fulltext_request_register.csv")
    if guard.get("created_online_todos") and "05_audit/online_todo_register.csv" not in merged_audit_files:
        merged_audit_files.append("05_audit/online_todo_register.csv")
    if guard.get("created_todo_markdown"):
        appended_todo_files.append("post_merge_guard:LOCAL_AI_TODO.md")

    _append_action_log(
        ws,
        phase="online_roundtrip",
        action="merge_online_output_package",
        target=str(src),
        reason=(
            f"outputs={len(copied_outputs)}, paragraphs={len(copied_paragraphs)}, audit={len(merged_audit_files)}, "
            f"post_merge_guard_fulltexts={guard.get('created_fulltext_requests', 0)}, "
            f"post_merge_guard_todos={guard.get('created_online_todos', 0)}"
        ),
        output_file_or_plan_id=str(extract_dir.relative_to(ws)) if _is_relative_to(extract_dir, ws) else str(extract_dir),
        human_review="pending",
    )
    progress = refresh_stage4_progress(ws)
    return Stage4OnlineMergeResult(
        workspace=ws,
        source=src,
        extract_dir=extract_dir,
        copied_outputs=copied_outputs,
        copied_paragraphs=copied_paragraphs,
        merged_audit_files=merged_audit_files,
        appended_jsonl_files=appended_jsonl_files,
        appended_todo_files=appended_todo_files,
        progress=progress,
    )


def build_online_roundtrip_prompt(workspace: str | Path, manifest: dict[str, Any] | None = None, *, phase: str = DEFAULT_ONLINE_PHASE) -> str:
    ws = Path(workspace).expanduser().resolve()
    manifest = manifest or _load_manifest(ws)
    section = str(manifest.get("section") or ws.name)
    title = str(manifest.get("section_title") or "")
    language = str(manifest.get("writing_language") or "English")
    min_refs = str(manifest.get("min_paragraph_refs") or "4")
    phase_norm = _normalize_phase(phase)
    if is_introduction_manifest(manifest):
        return build_introduction_online_roundtrip_prompt(manifest, phase=phase_norm)
    if is_conclusion_manifest(manifest):
        return build_conclusion_online_roundtrip_prompt(manifest, phase=phase_norm)
    return f"""# ReviewFlow online AI round-trip prompt — {section} {title}

你正在处理 ReviewFlow Stage4 的单个 section。你现在**不能可靠调用 MCP / Zotero / 本地文件工具**，因此必须采用“线上输入包 → 线上输出包 → 本地合并 → 本地 AI/MCP 证据闭环”的工作方式。

## 0. 当前任务模式

- section: `{section} {title}`
- phase: `{phase_norm}`
- writing language: `{language}`
- recommended minimum refs per paragraph: `{min_refs}`
- 你可以使用上传包中的 seed 文献、大纲、已有 A/B 输出，以及你自己可访问的公开学术知识/数据库。
- 你不能假装已经读取 Zotero、MCP、PDF 全文或远端项目 root。

## 1. 总体边界

1. seed 文献只允许使用上传包里已有的 `[REXXX]`、ZoteroKey、DOI、摘要和 Step06 信息。
2. 线上新增文献只能使用 `[ONLINE_SUPP:DOI]` 或 `[ONLINE_SUPP:NO_DOI:短标题]`，不能改写成 `[REXXX]` 或 `[SUPP:DOI]`。
3. `[ONLINE_SUPP:*]` 表示线上 AI 的“补充文献建议/待本地闭环候选”，**不是已入库或可直接引用的证据**。你可以在学术相关性层面决定 `core_direct_adopt` / `supporting_or_context_adopt`，但这只表示“建议进入本地 Step 8 证据闭环队列”；它必须在本地 Step 8 经 MCP/Zotero 检索、去重、同步、打标签、写 `AI章节分类记录` 后，才允许在 Step 9 中归一化为 `[SUPP:DOI]` / `[REXXX]` 等可引用证据。
4. 未读取全文时，不得把全文层面的具体机制、实验条件、性能数据、限制性结论写成已确认事实。
5. 输出必须填入 `OUTPUT_PACKAGE_TEMPLATE/` 的文件结构，返回 zip 或目录；不要只在聊天窗口给正文。

## 2. 线上补充文献策略

线上补文献必须采用 **local-library-first + research-article-prioritized controlled supplementation**。也就是说：先用上传包里的本地文献库和 `[REXXX]` 完成 A/B；只有在明确缺口、关键机制/方法/benchmark/反例缺失时，才提出少量 `[ONLINE_SUPP:*]`。

**补充文献类型优先级：**

1. 优先补充研究型论文：original research article、experimental / computational / clinical / field study、methods paper、benchmark dataset paper、resource/data descriptor、high-quality research preprint。
2. systematic review / meta-analysis / review article 只能作为背景、争议边界或查漏线索，通常不得作为 `core_direct_adopt`；除非本 section 本身需要综述型证据，必须在 `non_research_justification` 解释。
3. perspective、editorial、comment、news、blog、company white paper、patent、book chapter、protocol-only、supplement-only 不能作为 core 证据；一般应 `candidate_deferred` 或 `rejected_duplicate_or_not_relevant`。
4. 每条 `[ONLINE_SUPP:*]` 必须写明 `publication_type`、`study_type`、`research_article_priority`。如果不是研究型论文但仍建议采用，必须写 `non_research_justification`，并在 `online_todo_register.csv` 留给本地 Step 8 验证/替换。

线上补文献分为三类，必须逐篇判定并写清楚：

| 类别 | 何时使用 | 本地 Step 8 要求 |
|---|---|---|
| `core_direct_adopt` | 直接支撑本节核心论点、B 大纲某段核心 claim，且你建议本轮进入本地证据闭环 | 必须写入 `07_section_literature_analysis.md` 的“Online supplemental literature adopted/recommended”部分；必须写入 `supplement_candidate_register.csv`；必须写入 `fulltext_request_register.csv`，`blocking_level=blocks_step9`，Step 8 需全文/PDF 到位并挂 Zotero 后才进入 Step 9。 |
| `supporting_or_context_adopt` | 有助于补足背景、对比、边界或次要证据，且你建议本轮进入本地证据闭环，但不是段落核心 claim 的唯一支撑 | 必须写入 A 分析和 supplement register；全文可标 `recommended_before_step9` 或 `optional`，但若要写具体事实仍需全文/摘要核实。 |
| `candidate_deferred` | 可能相关但证据不足、主题偏远、重复、年份/质量不确定 | 写入 supplement register，`decision=deferred_or_rejected_by_online_ai`，不要放入 supporting_refs 作为核心证据。 |

这里的 `adopt` 是线上 AI 在学术相关性层面的“建议采用/建议进入 Step 8 闭环”，**不表示本地已查重、已入 Zotero、已读全文或已可在正文中正式引用**。

**如果你在学术相关性层面确定建议采用线上补充文献，必须同步写到 `03_outputs/07_section_literature_analysis.md`。** A 分析中至少包含：为什么补、支撑哪个 Pxx/core_claim、和 seed 文献的关系、是否直接相关、是否要求全文、本地 Step 8 应执行的 MCP 查询和 Zotero 标签/笔记要求。

Zotero 章节相关性标签必须沿用既有文献库规则：`#{section}` 表示直接相关 / core 文献，`##{section}` 表示间接相关 / 背景或上下文文献。线上 AI 不能写入字面量 `#section`、`##section`、`stage4:section` 或裸 `{section}` 作为 Zotero 标签；本地 Step 8 采用补文献时由 `stage4_accept_supplement_for_draft` 根据 `decision` / `core_relevance` / `directness` 写入 `#{section}` 或 `##{section}`，并可额外写 `stage4:{section}`、`AI补充`、`AI章节分类记录` 作为流程标签。

对于 `core_direct_adopt`，全文策略是强制的：

```text
fulltext_requirement=required_before_step9
must_fetch_before_step9=yes
blocking_level=blocks_step9
```

如果 DOI 或出版商显示为 Elsevier / ScienceDirect，必须写：

```text
publisher_hint=elsevier
route_policy=sciencedirect_mcp_api_first_then_resolver_queue_then_browser
required_local_tool=sciencedirect_fulltext_by_doi_or_resolve_fulltext_path_or_stage4_request_fulltext_for_draft
```

不要建议本地 AI 先用浏览器找 ScienceDirect；应优先走 MCP/API 或 library-ops direct resolver / queue，失败后再浏览器/机构登录。非 Elsevier 文献应先走 DOI resolver、Unpaywall、Crossref links、publisher/direct candidates 和 queue plan，最后才 browser fallback。

## 3. A/B/C0 阶段边界

- A 文献分析、B 段落大纲：线上 AI 可以完成，但所有线上新增文献和全文需求必须登记。
- C0 写作骨架：可以输出每段写作 brief、证据编织路线、需要 Step 8 完成的全文/补文献/引用归一化任务。
- C 正式逐段初稿：默认由本地 Step 9 完成。只有上传包已经包含该段所有必需摘要/notes/全文片段，且没有阻塞项时，你才可以写保守草稿；否则 `decision=pause_for_local_evidence`。

## 4. phase-specific instructions

### phase=AB

必须完成：

1. `03_outputs/07_section_literature_analysis.md`
2. `03_outputs/08_paragraph_outline.md`
3. `05_audit/evidence_gap_register.csv`
4. `05_audit/supplement_candidate_register.csv`（如有 `[ONLINE_SUPP:*]`，必须写）
5. `05_audit/fulltext_request_register.csv`（如有 core/direct 采用文献或全文需求，必须写）
6. `05_audit/online_todo_register.csv`
7. `05_audit/LOCAL_AI_TODO.md`

### phase=C0 / C / PARAGRAPH

先读取 `03_outputs/08_paragraph_outline.md`。每个段落必须先做 Evidence check：

- 已有 `[REXXX]` 证据是否足够？
- 是否含 `[ONLINE_SUPP:*]` 且还没本地同步？
- 是否有 `required_before_step9` 的全文尚未读取/挂 Zotero？

只要存在上述阻塞，输出 C0 brief 或 `decision=pause_for_local_evidence`，不要写最终段落。

## 5. 输出包必须包含的文件

请尽量按下面结构返回：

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

## 6. `07_section_literature_analysis.md` 必须包含

1. Seed refs analysis table：

| ref_id | ZoteroKey | relation_type | evidence_for_section | usable_claim_or_data | evidence_type | sufficiency | action_needed | notes |
|---|---|---|---|---|---|---|---|---|

2. Online supplemental literature table：

| online_ref | title | doi | publication_type | study_type | relation_to_section | core_relevance | paragraph_id | support_claim | decision | fulltext_requirement | local_step8_action |
|---|---|---|---|---|---|---|---|---|---|---|---|

`sufficiency` 可用：`摘要足够`、`需PDF片段`、`需全文`、`不适合本节`、`需补文献验证`。  
`decision` 可用：`core_direct_adopt`、`supporting_or_context_adopt`、`candidate_deferred`、`rejected_duplicate_or_not_relevant`。
`publication_type` 建议使用：`original_research_article`、`methods_paper`、`dataset_or_resource_paper`、`research_preprint`、`systematic_review_or_meta_analysis`、`review_article`、`perspective_editorial_comment`、`other_non_research`。
`research_article_priority` 可用：`preferred_research_article`、`acceptable_research_preprint`、`context_only_review`、`non_research_defer_or_reject`。

## 7. `08_paragraph_outline.md` 每段必须包含

```markdown
### Pxx: title
- core_claim:
- logic_relation_to_previous:
- supporting_refs: [RE001], [RE008]
- online_supplement_candidates: [ONLINE_SUPP:10.xxxx/yyyy]
- adopted_online_supplements_requiring_step8: [ONLINE_SUPP:...]
- required_fulltexts_before_step9:
- evidence_sufficiency: sufficient / needs_local_fulltext / needs_local_supplement / weak
- action_before_writing:
- local_ai_todo_id:
```

注意：`supporting_refs` 中可以列 seed `[REXXX]`。`[ONLINE_SUPP:*]` 应放在 online supplement 字段中，除非明确说明“待本地 Step 8 同步后才可作为正式 supporting ref”。

## 8. CSV 状态约定

`supplement_candidate_register.csv` 中，线上新增候选请使用：

```text
decision=core_direct_adopt / supporting_or_context_adopt / candidate_deferred
publication_type=original_research_article / methods_paper / dataset_or_resource_paper / research_preprint / systematic_review_or_meta_analysis / review_article / perspective_editorial_comment / other_non_research
study_type=experimental / computational / clinical / field / methods / benchmark / dataset / review_context / unknown
research_article_priority=preferred_research_article / acceptable_research_preprint / context_only_review / non_research_defer_or_reject
non_research_justification=仅当不是研究型论文但仍建议采用时填写
status=needs_local_mcp_sync
evidence_access=online_abstract_or_model_knowledge
used_in_current_draft=no
relation_to_section=direct / indirect / context
core_relevance=core / supporting / context
directness=direct / indirect
fulltext_requirement=required_before_step9 / recommended_before_step9 / optional
must_fetch_before_step9=yes/no
sync_policy=local_step8_mcp_zotero_required
human_review=local_ai_required
```

`fulltext_request_register.csv` 中，线上发现的全文需求请使用：

```text
status=online_todo_need_local_fulltext
used_in_current_draft=no
requested_tool=online_ai_todo
sync_policy=local_step8_required
priority=blocking/high/normal
blocking_level=blocks_step9 / recommended_before_step9 / optional
route_policy=zotero_existing_attachment_then_resolver_oa_crossref_queue_then_browser
	manual_supply_instruction=若 Step 8 的 Zotero、DOI resolver、Unpaywall/Crossref/direct、queue、browser/institutional fallback 均失败，请在当前项目 Zotero 对应条目手动添加 PDF，或放到当前 MCP/本地目录可读位置后重跑 Step 8；remote_mcp 模式不要放在 AI 客户端的影子副本。
```

`online_todo_register.csv` 建议列：

```text
todo_id,paragraph_id,todo_type,target_ref_or_doi,title,reason,required_local_tool,blocking_level,status
```

## 9. 开始

请先阅读 `section_context/` 下的 seed context、outline、existing DOI、已有 A/B 输出，然后根据 phase `{phase_norm}` 生成输出包。重点：线上补文献若确定采用，必须同时出现在 A 分析、B 大纲、supplement register、LOCAL_AI_TODO；core/direct 采用文献必须同时产生全文请求。补充文献默认应以研究型论文为主；非研究型来源不得作为 core/direct 证据，除非明确解释并交给本地 Step 8 验证或替换。
"""

def _load_manifest(ws: Path) -> dict[str, Any]:
    manifest_path = ws / "stage4_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Stage4 workspace manifest not found: {manifest_path}")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid stage4_manifest.json: {manifest_path}") from exc
    if not isinstance(manifest, dict):
        raise ValueError(f"Invalid stage4_manifest.json: {manifest_path}")
    return manifest


def _normalize_phase(phase: str) -> str:
    raw = clean_text(phase or DEFAULT_ONLINE_PHASE).upper().replace("-", "_").replace(" ", "_")
    aliases = {
        "A": "A",
        "B": "B",
        "AB": "AB",
        "A_B": "AB",
        "A+B": "AB",
        "C": "C",
        "C0": "C0",
        "C_SKELETON": "C0",
        "PARAGRAPH": "PARAGRAPH",
        "P": "PARAGRAPH",
    }
    return aliases.get(raw, raw or DEFAULT_ONLINE_PHASE)


def _copy_context_files(ws: Path, dest: Path) -> None:
    files: list[Path] = []
    for rel in ["stage4_manifest.json", "stage4_progress.json"]:
        p = ws / rel
        if p.exists():
            files.append(p)
    for sub in ["00_overview", "01_inputs", "03_outputs", "05_audit"]:
        root = ws / sub
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if p.is_file() and _is_allowed_context_file(p):
                files.append(p)
    for p in files:
        rel = p.relative_to(ws)
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, target)


def _is_allowed_context_file(p: Path) -> bool:
    name = p.name.lower()
    if name.endswith((".md", ".txt", ".csv", ".json", ".jsonl")):
        return True
    return False


def _write_online_readme(pack_dir: Path, section: str, title: str, phase: str) -> None:
    (pack_dir / "README_UPLOAD_TO_ONLINE_AI.md").write_text(
        f"""# Online AI input pack — {section} {title}

1. Upload this whole package or at least `ONLINE_AI_PROMPT_SECTION_{section_slug(section)}_{phase}.md` plus `section_context/` to the online AI.
2. Ask the online AI to fill `OUTPUT_PACKAGE_TEMPLATE/` and return it as a downloadable package.
3. Put the returned zip/folder into the local app and run the merge action.
4. After merging, refresh Stage4 progress and let local AI/MCP handle `LOCAL_AI_TODO.md`, online supplement sync, and fulltext requests.

Recommended: use online AI mainly for A/B and narrative reasoning; use local AI for final C paragraphs when fulltext/PDF evidence is needed.
""".strip()
        + "\n",
        encoding="utf-8",
    )


def _write_online_output_template(template_dir: Path, manifest: dict[str, Any], phase: str) -> None:
    section = str(manifest.get("section") or "")
    title = str(manifest.get("section_title") or "")
    for rel in OUTPUT_TARGETS.values():
        p = template_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"# {section} {title}\n\n{PLACEHOLDER_MARKER}：online AI 可在此写入 phase={phase} 的结果。\n", encoding="utf-8")
    p = template_dir / "03_outputs" / "09_paragraphs" / "P01.md"
    p.write_text(
        f"""# P01 — {section} {title}

## Evidence check
- core_claim:
- supporting_refs:
- online_supp_refs_pending_local_sync:
- missing_fulltexts:
- decision: pause_for_local_evidence

## Draft paragraph

{PLACEHOLDER_MARKER}。

## Local AI todo

- todo_id:
""".strip()
        + "\n",
        encoding="utf-8",
    )
    _write_csv(template_dir / "05_audit" / "evidence_gap_register.csv", ["paragraph_id", "core_claim", "current_refs", "required_min_refs", "gap_type", "action_plan", "plan_id", "status", "used_in_current_draft", "resolved_by", "source_package"])
    _write_csv(template_dir / "05_audit" / "supplement_candidate_register.csv", SUPPLEMENT_CANDIDATE_HEADERS)
    _write_csv(template_dir / "05_audit" / "fulltext_request_register.csv", FULLTEXT_REQUEST_HEADERS)
    _write_csv(template_dir / "05_audit" / "online_todo_register.csv", ONLINE_TODO_HEADERS)
    _write_csv(template_dir / "05_audit" / "evidence_closure_todo_register.csv", [
        "task_id", "task_type", "paragraph_id", "target_ref_or_doi", "title", "source_register",
        "source_key", "required_path", "blocking_level", "status", "resolved_by", "resolved_at",
        "related_plan_id", "evidence_state", "next_action", "manual_instruction", "source_file",
    ])
    (template_dir / "05_audit" / "LOCAL_AI_TODO.md").write_text(
        f"""# Local AI TODO after online round-trip — {section} {title}

请线上 AI 在这里列出本地 AI/MCP 必须继续完成的事项：补文献入 Zotero、全文下载/PDF 核查、ScienceDirect/Elsevier 优先 MCP/API、[ONLINE_SUPP] 到 [RE]/[SUPP:DOI] 归一化、Step 8 证据闭环报告、以及 Step 9 之前仍阻塞的人工补充全文。线上补充文献应以研究型论文为主；非研究型 adopted 候选必须交给 Step 8 降级/替换/拒绝。

注意：`evidence_closure_todo_register.csv` 由本地合并/刷新后自动汇总生成，线上 AI 可读模板但不应把它当作已完成证据。

	对 core/direct 采用文献，请明确写：必须在 Step 8 下载/读取全文并挂到当前项目 Zotero 条目；自动获取失败时，人工应在当前项目 Zotero 条目手动添加 PDF，或放入当前 MCP/本地目录可读位置。remote_mcp 模式不要放到 AI 客户端的影子副本。
""".strip()
        + "\n",
        encoding="utf-8",
    )
    (template_dir / "06_zotero_writeback" / "zotero_stage4_writeback_plan.jsonl").write_text("", encoding="utf-8")
    (template_dir / "ONLINE_AI_OUTPUT_MANIFEST.json").write_text(
        json.dumps(
            {
                "package_type": "stage4_online_ai_output",
                "section": section,
                "section_title": title,
                "phase": phase,
                "created_by": "online_ai",
                "notes": "Return this template filled with outputs/audit/todos. Local app will merge it.",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def _write_online_manifest(pack_dir: Path, manifest: dict[str, Any], phase: str, prompt_file: Path) -> None:
    payload = {
        "package_type": "stage4_online_ai_input",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "section": manifest.get("section"),
        "section_title": manifest.get("section_title"),
        "phase": phase,
        "prompt_file": prompt_file.name,
        "output_template_dir": ONLINE_OUTPUT_TEMPLATE_DIR,
        "merge_instruction": "Return OUTPUT_PACKAGE_TEMPLATE as zip/folder, then run reviewflow-step07 stage4-merge-online-output --workspace <section workspace> --input <returned zip/folder>.",
    }
    (pack_dir / "ONLINE_INPUT_MANIFEST.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _write_csv(path: Path, headers: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()


def _zip_dir(src: Path, dest_zip: Path) -> None:
    with zipfile.ZipFile(dest_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in src.rglob("*"):
            if p.is_file():
                zf.write(p, p.relative_to(src))


def _find_candidate_file(root: Path, preferred_rel: str, basename: str) -> Path | None:
    preferred_matches = [p for p in root.rglob(Path(preferred_rel).name) if p.is_file() and _path_endswith(p, preferred_rel)]
    if preferred_matches:
        return _best_candidate(preferred_matches)
    matches = [p for p in root.rglob(basename) if p.is_file()]
    return _best_candidate(matches) if matches else None


def _path_endswith(path: Path, rel: str) -> bool:
    parts = tuple(path.parts)
    rel_parts = tuple(Path(rel).parts)
    if len(parts) < len(rel_parts):
        return False
    return tuple(parts[-len(rel_parts):]) == rel_parts


def _best_candidate(paths: list[Path]) -> Path:
    def score(p: Path) -> tuple[int, int]:
        text = " ".join(part.lower() for part in p.parts)
        template_penalty = 1 if "output_package_template" in text else 0
        size = p.stat().st_size if p.exists() else 0
        return (template_penalty, -size)

    return sorted(paths, key=score)[0]


def _find_paragraph_files(root: Path) -> Iterable[Path]:
    seen: set[Path] = set()
    for p in root.rglob("P*.md"):
        if p.is_file() and re.fullmatch(r"P\d{2,3}\.md", p.name, flags=re.I):
            if p not in seen:
                seen.add(p)
                yield p


def _has_meaningful_markdown(path: Path) -> bool:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").strip()
    except Exception:
        return False
    if not text:
        return False
    if PLACEHOLDER_MARKER in text and len(text) < 600:
        return False
    return True


def _append_csv_rows(dest: Path, src: Path, *, extra_defaults: dict[str, Any] | None = None) -> int:
    rows = _read_csv_rows(src)
    meaningful = [r for r in rows if _meaningful_row(r)]
    if not meaningful:
        return 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    headers, existing = _read_csv_with_headers(dest)
    if not headers:
        headers = []
    defaults = extra_defaults or {}
    for r in meaningful:
        for k, v in defaults.items():
            r.setdefault(k, v)
        for k in r:
            if k not in headers:
                headers.append(k)
    for r in existing:
        for k in r:
            if k not in headers:
                headers.append(k)
    _backup_if_needed(dest)
    with dest.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for r in existing:
            writer.writerow({h: r.get(h, "") for h in headers})
        for r in meaningful:
            writer.writerow({h: r.get(h, "") for h in headers})
    return len(meaningful)


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            return [{str(k): clean_text(v) for k, v in row.items() if k is not None} for row in csv.DictReader(f)]
    except Exception:
        return []


def _read_csv_with_headers(path: Path) -> tuple[list[str], list[dict[str, str]]]:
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


def _meaningful_row(row: dict[str, Any]) -> bool:
    status = clean_text(row.get("status", "")).lower()
    if status == "template":
        return False
    return any(clean_text(v) for v in row.values())


def _append_jsonl(dest: Path, src: Path, *, extra_defaults: dict[str, Any] | None = None) -> int:
    objs: list[dict[str, Any]] = []
    for line in src.read_text(encoding="utf-8", errors="ignore").splitlines():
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
        for k, v in (extra_defaults or {}).items():
            obj.setdefault(k, v)
        objs.append(obj)
    if not objs:
        return 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    _backup_if_needed(dest)
    with dest.open("a", encoding="utf-8") as f:
        for obj in objs:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    return len(objs)


def _append_todo_markdown(dest: Path, src: Path, *, source_name: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    old = dest.read_text(encoding="utf-8", errors="ignore") if dest.exists() else ""
    new = src.read_text(encoding="utf-8", errors="ignore").strip()
    stamp = datetime.now().isoformat(timespec="seconds")
    block = f"\n\n---\n\n## Online package TODO imported at {stamp}\n\nSource package: `{source_name}`\n\n{new}\n"
    _backup_if_needed(dest)
    dest.write_text((old.rstrip() + block).strip() + "\n", encoding="utf-8")


def _backup_if_needed(path: Path) -> Path | None:
    if not path.exists():
        return None
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    # If path is inside a stage4 workspace, put backups under its 04_versions.
    ws = _infer_workspace_root(path)
    if ws:
        try:
            rel = path.relative_to(ws)
            backup = ws / "04_versions" / rel.parent / f"{path.name}.{stamp}.bak"
        except ValueError:
            backup = path.with_suffix(path.suffix + f".{stamp}.bak")
    else:
        backup = path.with_suffix(path.suffix + f".{stamp}.bak")
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup)
    return backup


def _infer_workspace_root(path: Path) -> Path | None:
    for parent in [path.parent, *path.parents]:
        if (parent / "stage4_manifest.json").exists():
            return parent
    return None


def _ensure_post_merge_online_supplement_guards(ws: Path, *, source_name: str) -> dict[str, int]:
    """Create Step 8 guardrails when the online package omitted closure tasks.

    Prompt discipline is necessary but not sufficient: this post-merge audit makes
    sure adopted online supplements are visible in A, and core/direct adopted
    supplements always block Step 9 until local fulltext evidence is resolved.
    """
    audit = ws / "05_audit"
    supp_path = audit / "supplement_candidate_register.csv"
    fulltext_path = audit / "fulltext_request_register.csv"
    todo_path = audit / "online_todo_register.csv"
    local_todo_path = audit / "LOCAL_AI_TODO.md"
    a_path = ws / "03_outputs" / "07_section_literature_analysis.md"

    supplement_rows = [r for r in _read_csv_rows(supp_path) if _meaningful_row(r)]
    if not supplement_rows:
        return {"created_a_backfill_items": 0, "created_fulltext_requests": 0, "created_online_todos": 0, "created_todo_markdown": 0}

    a_text = a_path.read_text(encoding="utf-8", errors="ignore") if a_path.exists() else ""
    a_text_l = a_text.lower()
    existing_ft = _read_csv_rows(fulltext_path)
    existing_todos = _read_csv_rows(todo_path)
    created_fulltext = 0
    created_todos = 0
    a_backfill_rows: list[dict[str, str]] = []
    todo_md_lines: list[str] = []

    for row in supplement_rows:
        if not _online_supplement_is_adopted(row):
            continue
        identifier = _online_supplement_identifier(row)
        if not identifier:
            continue
        paragraph_id = clean_text(row.get("paragraph_id") or "")
        title = clean_text(row.get("title") or "")
        doi = _normalize_doi_text(row.get("doi") or identifier)
        online_ref = f"[ONLINE_SUPP:{doi}]" if doi else f"[ONLINE_SUPP:{identifier}]"
        core_direct = _online_supplement_requires_fulltext(row)

        if not _online_todo_exists(existing_todos, row, todo_type="online_supp_sync"):
            todo = {
                "todo_id": f"AUTO:SUPP_SYNC:{_safe_id(identifier)}",
                "paragraph_id": paragraph_id,
                "todo_type": "online_supp_sync",
                "target_ref_or_doi": doi or identifier,
                "title": title,
                "reason": "Adopted online supplement must be verified, deduped, synced to remote Zotero, tagged, and recorded with AI章节分类记录 during Step 8.",
                "required_local_tool": "stage4_accept_supplement_for_draft or stage4_upsert_audit_row after duplicate/rejected/deferred decision",
                "blocking_level": "blocks_step9" if core_direct else "recommended_before_step9",
                "status": "open",
                "resolved_by": "",
                "source_package": source_name,
            }
            if _upsert_csv_row_if_changed(todo_path, todo, key_fields=["todo_id", "target_ref_or_doi"]):
                created_todos += 1
                existing_todos.append(todo)
            todo_md_lines.append(f"- [ ] `{todo['todo_id']}`：Step 8 核实 {online_ref} `{title or identifier}`，查重后采用/拒绝/延期；采用时同步远端 Zotero、标签和 AI章节分类记录。")

        if not _online_supplement_is_research_article(row):
            todo = {
                "todo_id": f"AUTO:RESEARCH_TYPE:{_safe_id(identifier)}",
                "paragraph_id": paragraph_id,
                "todo_type": "research_article_type_validation",
                "target_ref_or_doi": doi or identifier,
                "title": title,
                "reason": "Online supplement was adopted without clear research-article status. Step 8 must verify publication_type/study_type; core evidence should be replaced by an original research/methods/data paper unless explicitly justified.",
                "required_local_tool": "Zotero/Crossref/Scopus metadata check + stage4_upsert_audit_row; if non-research core source, reject/defer or replace with research article",
                "blocking_level": "blocks_step9" if core_direct else "recommended_before_step9",
                "status": "open",
                "resolved_by": "",
                "source_package": source_name,
            }
            if _upsert_csv_row_if_changed(todo_path, todo, key_fields=["todo_id", "target_ref_or_doi"]):
                created_todos += 1
                existing_todos.append(todo)
            todo_md_lines.append(f"- [ ] `{todo['todo_id']}`：验证 {online_ref} `{title or identifier}` 是否为研究型论文；非研究型 core 证据应替换或降级。")

        if not _online_supplement_mentioned_in_text(row, a_text_l):
            a_backfill_rows.append(row)
            todo = {
                "todo_id": f"AUTO:A_BACKFILL:{_safe_id(identifier)}",
                "paragraph_id": paragraph_id,
                "todo_type": "a_analysis_backfill_for_online_supplement",
                "target_ref_or_doi": doi or identifier,
                "title": title,
                "reason": "Online package adopted this supplement but did not clearly include it in 07_section_literature_analysis.md; Step 8 must append local verification status.",
                "required_local_tool": "stage4_write_output_append_A_literature_analysis",
                "blocking_level": "blocks_step9" if core_direct else "recommended_before_step9",
                "status": "open",
                "resolved_by": "",
                "source_package": source_name,
            }
            if _upsert_csv_row_if_changed(todo_path, todo, key_fields=["todo_id", "target_ref_or_doi"]):
                created_todos += 1
            todo_md_lines.append(f"- [ ] `{todo['todo_id']}`：把 {online_ref} `{title or identifier}` 补入 A 文献分析的 online supplemental table，并写明 Step 8 本地核实状态。")

        if core_direct and not _fulltext_request_exists(existing_ft, row):
            publisher_hint = _publisher_hint_for_row(row)
            route_policy = "sciencedirect_mcp_api_first_then_resolver_queue_then_browser" if publisher_hint == "elsevier" else "zotero_existing_attachment_then_resolver_oa_crossref_queue_then_browser"
            ft = {
                "request_id": f"FT:{doi or _safe_id(identifier)}",
                "ref_or_doi": doi or identifier,
                "zotero_key": clean_text(row.get("zotero_key") or ""),
                "title": title,
                "paragraph_id": paragraph_id,
                "reason": "Adopted online supplement is core/direct or required for a paragraph core claim; Step 8 must fetch/read fulltext and attach it to remote Zotero before Step 9.",
                "requested_tool": "post_merge_guard_local_step8_required",
                "publisher_hint": publisher_hint,
                "route_policy": route_policy,
                "priority": "blocking",
                "blocking_level": "blocks_step9",
                "plan_id": "",
                "library_ops_plan_id": "",
                "status": "online_todo_need_local_fulltext",
                "evidence_access": "not_read",
                "used_in_current_draft": "no",
                "resolved_file_or_note": "",
                "failure_reason": "",
                "manual_supply_instruction": "若 Step 8 自动获取失败，请在当前项目 Zotero 对应条目手动添加 PDF，或放到当前 MCP/本地目录可读位置后重跑 Step 8；remote_mcp 模式不要放在 AI 客户端的影子副本。",
                "sync_policy": "local_step8_required",
                "used_marked_at": "",
                "source_package": source_name,
            }
            if _upsert_csv_row_if_changed(fulltext_path, ft, key_fields=["request_id", "ref_or_doi"]):
                created_fulltext += 1
                existing_ft.append(ft)
            todo = {
                "todo_id": f"AUTO:FULLTEXT:{_safe_id(doi or identifier)}",
                "paragraph_id": paragraph_id,
                "todo_type": "fulltext_fetch_before_step9",
                "target_ref_or_doi": doi or identifier,
                "title": title,
                "reason": "Core/direct adopted online supplement requires fulltext before Step 9.",
                "required_local_tool": "stage4_request_fulltext_for_draft + library_ops direct resolver; ScienceDirect/Elsevier MCP/API first",
                "blocking_level": "blocks_step9",
                "status": "open",
                "resolved_by": "",
                "source_package": source_name,
            }
            if _upsert_csv_row_if_changed(todo_path, todo, key_fields=["todo_id", "target_ref_or_doi"]):
                created_todos += 1
            todo_md_lines.append(f"- [ ] `{todo['todo_id']}`：Step 8 必须获取/读取 {online_ref} `{title or identifier}` 的全文，并挂到远端 Zotero；失败则标记 `failed_needs_manual_supply`。")

    if a_backfill_rows:
        _append_a_online_supplement_guard(a_path, a_backfill_rows, source_name=source_name)
    if todo_md_lines:
        _append_post_merge_guard_todo(local_todo_path, todo_md_lines, source_name=source_name)

    return {
        "created_a_backfill_items": len(a_backfill_rows),
        "created_fulltext_requests": created_fulltext,
        "created_online_todos": created_todos,
        "created_todo_markdown": 1 if todo_md_lines else 0,
    }


def _online_supplement_is_research_article(row: dict[str, str]) -> bool:
    """Return True only when the online supplement looks like a research-type paper."""
    pub = clean_text(row.get("publication_type") or row.get("type") or row.get("item_type") or "").lower().replace(" ", "_").replace("-", "_")
    study = clean_text(row.get("study_type") or "").lower().replace(" ", "_").replace("-", "_")
    priority = clean_text(row.get("research_article_priority") or "").lower().replace(" ", "_").replace("-", "_")
    text = f"{pub} {study} {priority}"
    if any(token in text for token in [
        "original_research", "research_article", "journal_article", "methods_paper", "dataset_or_resource",
        "data_descriptor", "benchmark", "experimental", "computational", "clinical", "field_study",
        "preferred_research_article", "acceptable_research_preprint", "research_preprint",
    ]):
        return True
    if any(token in text for token in ["review", "meta_analysis", "perspective", "editorial", "comment", "news", "blog", "patent", "book", "white_paper", "protocol", "supplement"]):
        return False
    # Missing publication_type is not a failure of the package merge, but it must
    # create a Step 8 validation TODO before the item can be treated as core evidence.
    return False

def _online_supplement_is_adopted(row: dict[str, str]) -> bool:
    decision = clean_text(row.get("decision") or row.get("ai_decision") or "").lower()
    status = clean_text(row.get("status") or "").lower()
    if any(token in decision or token in status for token in ["reject", "duplicate", "defer", "not_relevant"]):
        return False
    return any(token in decision or token in status for token in ["core_direct_adopt", "supporting_or_context_adopt", "adopted", "accepted", "needs_local_mcp_sync", "used_in_current_draft"])


def _online_supplement_requires_fulltext(row: dict[str, str]) -> bool:
    text = " ".join(clean_text(row.get(k) or "").lower() for k in ["decision", "core_relevance", "directness", "fulltext_requirement", "must_fetch_before_step9", "blocking_level", "recommended_local_action"])
    return any(token in text for token in ["core_direct_adopt", "core", "direct", "required_before_step9", "must_fetch", "blocks_step9"])


def _online_supplement_identifier(row: dict[str, str]) -> str:
    for key in ["doi", "candidate_id", "title"]:
        value = clean_text(row.get(key) or "")
        if value:
            return value
    return ""


def _online_supplement_mentioned_in_text(row: dict[str, str], text_l: str) -> bool:
    probes = []
    for key in ["doi", "candidate_id", "title"]:
        value = clean_text(row.get(key) or "")
        if value:
            probes.append(value.lower())
            doi = _normalize_doi_text(value)
            if doi:
                probes.append(doi.lower())
                probes.append(f"[online_supp:{doi.lower()}]")
    return any(probe and probe in text_l for probe in probes)


def _fulltext_request_exists(rows: list[dict[str, str]], supp_row: dict[str, str]) -> bool:
    probes = set()
    for value in [supp_row.get("doi"), supp_row.get("candidate_id"), supp_row.get("title")]:
        value = clean_text(value or "")
        if value:
            probes.add(value.lower())
            doi = _normalize_doi_text(value)
            if doi:
                probes.add(doi.lower())
    for row in rows:
        joined = " ".join(clean_text(row.get(k) or "").lower() for k in ["request_id", "ref_or_doi", "title", "reason"])
        if any(probe and probe in joined for probe in probes):
            return True
    return False


def _online_todo_exists(rows: list[dict[str, str]], supp_row: dict[str, str], *, todo_type: str = "") -> bool:
    probes = set()
    for value in [supp_row.get("doi"), supp_row.get("candidate_id"), supp_row.get("title")]:
        value = clean_text(value or "")
        if value:
            probes.add(value.lower())
            doi = _normalize_doi_text(value)
            if doi:
                probes.add(doi.lower())
    wanted_type = clean_text(todo_type).lower()
    for row in rows:
        row_type = clean_text(row.get("todo_type") or "").lower()
        if wanted_type and row_type and row_type != wanted_type:
            continue
        joined = " ".join(clean_text(row.get(k) or "").lower() for k in ["todo_id", "target_ref_or_doi", "title", "reason"])
        if any(probe and probe in joined for probe in probes):
            return True
    return False


def _publisher_hint_for_row(row: dict[str, str]) -> str:
    text = " ".join(clean_text(row.get(k) or "").lower() for k in ["doi", "source", "publisher_hint", "title", "recommended_local_action", "route_policy"])
    if "10.1016/" in text or "elsevier" in text or "sciencedirect" in text:
        return "elsevier"
    return clean_text(row.get("publisher_hint") or "")


def _normalize_doi_text(value: Any) -> str:
    text = clean_text(value)
    text = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", text, flags=re.I)
    text = re.sub(r"^doi:\s*", "", text, flags=re.I).strip()
    return text if re.match(r"^10\.\d{4,9}/\S+$", text, flags=re.I) else ""


def _safe_id(value: Any, max_len: int = 80) -> str:
    text = clean_text(value) or "unknown"
    text = re.sub(r"[^A-Za-z0-9_.:-]+", "_", text).strip("_")
    return (text[:max_len] or "unknown")


def _append_a_online_supplement_guard(path: Path, rows: list[dict[str, str]], *, source_name: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
    stamp = datetime.now().isoformat(timespec="seconds")
    lines = [
        "",
        "## Post-merge online supplement guard — pending Step 8 local verification",
        "",
        f"Source package: `{source_name}`; added at {stamp}.",
        "",
        "These rows were detected in `supplement_candidate_register.csv` as adopted/needs-local-sync but were not clearly visible in A analysis. Step 8 must verify, dedupe, sync to remote Zotero, and then update the status.",
        "",
        "| online_ref | title | paragraph | decision/status | fulltext requirement | Step 8 action |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        identifier = _online_supplement_identifier(row)
        doi = _normalize_doi_text(row.get("doi") or identifier)
        online_ref = f"[ONLINE_SUPP:{doi}]" if doi else f"[ONLINE_SUPP:{identifier}]"
        lines.append(
            f"| {_escape_md_cell(online_ref)} | {_escape_md_cell(row.get('title') or identifier)} | {_escape_md_cell(row.get('paragraph_id') or '')} | "
            f"{_escape_md_cell((row.get('decision') or '') + '/' + (row.get('status') or ''))} | "
            f"{_escape_md_cell(row.get('fulltext_requirement') or '')} | Verify via Step 8 MCP/Zotero or local_directory source registers; if adopted, sync tags/AI章节分类记录; core/direct requires fulltext before Step 9. |"
        )
    _backup_if_needed(path)
    path.write_text((old.rstrip() + "\n" + "\n".join(lines)).strip() + "\n", encoding="utf-8")


def _append_post_merge_guard_todo(path: Path, lines: list[str], *, source_name: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    old = path.read_text(encoding="utf-8", errors="ignore") if path.exists() else ""
    stamp = datetime.now().isoformat(timespec="seconds")
    block = "\n".join([
        "",
        "---",
        "",
        f"## Post-merge guard TODO — {stamp}",
        "",
        f"Source package: `{source_name}`",
        "",
        "这些事项由本地合并审计自动生成，用于兜底线上 AI 漏写 A 分析或漏建全文请求的情况。所有写回/全文/Zotero 操作必须在 Step 8 通过 remote_mcp、local_mcp 或 local_directory 路线完成。",
        "",
        *lines,
    ])
    _backup_if_needed(path)
    path.write_text((old.rstrip() + "\n" + block).strip() + "\n", encoding="utf-8")


def _upsert_csv_row_if_changed(path: Path, row_obj: dict[str, Any], *, key_fields: list[str]) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    row_obj = {str(k): clean_text(v) for k, v in row_obj.items()}
    headers, rows = _read_csv_with_headers(path)
    if not headers:
        headers = list(row_obj.keys())
    for key in row_obj:
        if key not in headers:
            headers.append(key)
    match_idx: int | None = None
    for i, row in enumerate(rows):
        for key in key_fields:
            val = clean_text(row_obj.get(key, ""))
            if val and clean_text(row.get(key, "")).lower() == val.lower():
                match_idx = i
                break
        if match_idx is not None:
            break
    changed = False
    if match_idx is None:
        rows.append(row_obj)
        changed = True
    else:
        merged = dict(rows[match_idx])
        for key, val in row_obj.items():
            if val and merged.get(key, "") != val:
                merged[key] = val
                changed = True
            elif key not in merged:
                merged[key] = ""
                changed = True
        rows[match_idx] = merged
    if changed:
        _backup_if_needed(path)
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for row in rows:
                writer.writerow({h: row.get(h, "") for h in headers})
    return changed


def _append_action_log(ws: Path, *, phase: str, action: str, target: str, reason: str, output_file_or_plan_id: str, human_review: str) -> None:
    path = ws / AUDIT_TARGETS["ai_action_log"]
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


def _escape_md_cell(value: Any) -> str:
    return clean_text(value).replace("|", "\\|").replace("\n", " ")


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False
