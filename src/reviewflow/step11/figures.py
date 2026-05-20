from __future__ import annotations

import csv
import json
import shutil
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from reviewflow.stage5.workspace import append_csv_rows, backup_if_needed, has_meaningful_markdown, read_csv_rows, write_csv_if_missing
from reviewflow.step10.common import clean_text

FIGURE_WORKFLOW_STEP = "step11_figures"
FIGURE_DIRNAME = "11_figures"
ROUNDTRIP_DIR = "07_roundtrip"
OUTPUT_PACKAGE_TEMPLATE_DIR = "OUTPUT_PACKAGE_TEMPLATE"
EXAMPLE_MATERIALS_DIR = "01_inputs/example_review_materials"
EXAMPLE_MATERIALS_INDEX = f"{EXAMPLE_MATERIALS_DIR}/EXAMPLE_MATERIALS_INDEX.md"

INPUT_TARGETS = {
    "manuscript": "01_inputs/manuscript_for_figures.md",
    "figure_examples": "01_inputs/figure_examples.md",
    "reference_map": "01_inputs/reference_id_map.csv",
    "target_requirements": "01_inputs/target_journal_figure_requirements.md",
}

PROMPT_TARGETS = {
    "example_digest": "02_ai_prompts/FIGURE_EXAMPLE_DIGEST_PROMPT.md",
    "strategy": "02_ai_prompts/FIGURE_STRATEGY_ANALYSIS_PROMPT.md",
    "roadmap": "02_ai_prompts/FIGURE_EXECUTION_ROADMAP_PROMPT.md",
    "source_trace": "02_ai_prompts/FIGURE_SOURCE_TRACE_AND_PERMISSION_PROMPT.md",
}

OUTPUT_TARGETS = {
    "strategy_report": "03_outputs/figure_strategy_report.md",
    "execution_roadmap": "03_outputs/figure_execution_roadmap.md",
    "captions": "03_outputs/figure_captions.md",
    "layout_notes": "03_outputs/figure_layout_notes.md",
}

AUDIT_TARGETS = {
    "figure_inventory": "05_audit/figure_inventory.csv",
    "source_image_register": "05_audit/source_image_register.csv",
    "permission_register": "05_audit/permission_register.csv",
    "ai_action_log": "05_audit/AI_ACTION_LOG.md",
    "local_ai_todo": "05_audit/LOCAL_AI_TODO.md",
    "human_review_checklist": "05_audit/human_review_checklist.md",
}

FIGURE_INVENTORY_HEADERS = [
    "figure_id",
    "planned_location",
    "proposed_title",
    "strategic_function",
    "recommendation",
    "source_refs_primary",
    "source_refs_backup",
    "fallback_strategy",
    "source_doi_or_zotero_key",
    "original_figure_panel",
    "asset_path",
    "caption_status",
    "layout_status",
    "permission_status",
    "status",
    "notes",
]

SOURCE_IMAGE_HEADERS = [
    "asset_id",
    "figure_id",
    "source_ref",
    "doi_or_zotero_key",
    "original_figure_panel",
    "asset_type",
    "local_path",
    "resolution_or_format",
    "copyright_status",
    "notes",
]

PERMISSION_HEADERS = [
    "permission_id",
    "figure_id",
    "source_ref",
    "publisher",
    "reuse_type",
    "permission_required",
    "permission_status",
    "permission_file",
    "license_note_for_caption",
    "requested_at",
    "completed_at",
    "notes",
]


@dataclass(frozen=True)
class FigureWorkspaceResult:
    workspace: Path
    example_digest_prompt_file: Path
    strategy_prompt_file: Path
    roadmap_prompt_file: Path
    source_trace_prompt_file: Path
    manifest_file: Path
    progress_file: Path


@dataclass(frozen=True)
class FigureMergeResult:
    workspace: Path
    source: Path
    extract_dir: Path
    copied_markdown_outputs: list[str]
    merged_csv_outputs: list[str]
    appended_todo_files: list[str]
    progress: dict[str, Any]


@dataclass(frozen=True)
class FigureStrategyOnlinePackResult:
    workspace: Path
    pack_dir: Path
    zip_file: Path
    prompt_file: Path
    output_template_dir: Path


def default_figure_workspace(project_root: str | Path = ".") -> Path:
    return Path(project_root).expanduser().resolve() / "runs" / FIGURE_DIRNAME


def make_figure_workspace(
    *,
    outdir: str | Path | None = None,
    manuscript: str | Path | None = None,
    figure_examples: str | Path | None = None,
    figure_example_materials: str | Path | None = None,
    reference_map: str | Path | None = None,
    title: str = "",
    target_journal: str = "",
    figure_requirements: str = "",
) -> FigureWorkspaceResult:
    """Create a Step 11 figure-planning workspace.

    This step prepares AI prompts and local audit tables. It does not invent
    figures locally and does not grant copyright clearance; it gives the AI and
    human reviewer a traceable workspace for strategy, source tracing, layout,
    captions, and permissions.
    """
    workspace = Path(outdir).expanduser().resolve() if outdir else default_figure_workspace()
    for rel in [
        "01_inputs",
        EXAMPLE_MATERIALS_DIR,
        f"{EXAMPLE_MATERIALS_DIR}/example_review_1/figures",
        f"{EXAMPLE_MATERIALS_DIR}/example_review_2/figures",
        "02_ai_prompts",
        "03_outputs",
        "04_versions",
        "05_audit",
        "source_images",
        "draft_layouts",
        "permissions",
        ROUNDTRIP_DIR,
        f"{ROUNDTRIP_DIR}/{OUTPUT_PACKAGE_TEMPLATE_DIR}/03_outputs",
        f"{ROUNDTRIP_DIR}/{OUTPUT_PACKAGE_TEMPLATE_DIR}/05_audit",
    ]:
        (workspace / rel).mkdir(parents=True, exist_ok=True)

    manuscript_file = _copy_or_placeholder(
        manuscript,
        workspace / INPUT_TARGETS["manuscript"],
        "# Manuscript for Step 11 figures\n\nPaste or select the fact-checked manuscript here before asking AI to plan figures.\n",
        required_label="manuscript",
    )
    examples_file = _copy_or_placeholder(
        figure_examples,
        workspace / INPUT_TARGETS["figure_examples"],
        "# Figure examples\n\nPaste or merge the local-AI-generated figure example digest here: title, abstract framing, introduction framing, all figures, visual descriptions, and captions.\n",
        required_label="figure examples",
    )
    materials_dir = _prepare_example_materials(figure_example_materials, workspace / EXAMPLE_MATERIALS_DIR)
    materials_index = workspace / EXAMPLE_MATERIALS_INDEX
    reference_file = _copy_reference_map(reference_map, workspace / INPUT_TARGETS["reference_map"])
    requirements_file = workspace / INPUT_TARGETS["target_requirements"]
    requirements_file.write_text(
        (figure_requirements.strip() or "# Target journal figure requirements\n\nFill in figure width, resolution, file format, graphical abstract / TOC requirements, and permission wording.\n") + "\n",
        encoding="utf-8",
    )

    write_csv_if_missing(workspace / AUDIT_TARGETS["figure_inventory"], FIGURE_INVENTORY_HEADERS)
    write_csv_if_missing(workspace / AUDIT_TARGETS["source_image_register"], SOURCE_IMAGE_HEADERS)
    write_csv_if_missing(workspace / AUDIT_TARGETS["permission_register"], PERMISSION_HEADERS)
    _write_output_placeholders(workspace)
    _write_audit_markdown(workspace)
    _write_output_package_template(workspace)

    manuscript_title = clean_text(title) or _infer_title(manuscript_file) or "Untitled review manuscript"
    ctx = {
        "workspace": str(workspace),
        "title": manuscript_title,
        "target_journal": target_journal or "not specified",
        "manuscript": str(manuscript_file),
        "figure_examples": str(examples_file),
        "example_materials": str(materials_dir),
        "example_materials_index": str(materials_index),
        "example_material_files": str(_count_example_material_files(materials_dir)),
        "reference_map": str(reference_file),
        "requirements": str(requirements_file),
        "strategy_report": str(workspace / OUTPUT_TARGETS["strategy_report"]),
        "execution_roadmap": str(workspace / OUTPUT_TARGETS["execution_roadmap"]),
        "figure_inventory": str(workspace / AUDIT_TARGETS["figure_inventory"]),
        "permission_register": str(workspace / AUDIT_TARGETS["permission_register"]),
    }
    example_digest_prompt = workspace / PROMPT_TARGETS["example_digest"]
    strategy_prompt = workspace / PROMPT_TARGETS["strategy"]
    roadmap_prompt = workspace / PROMPT_TARGETS["roadmap"]
    source_trace_prompt = workspace / PROMPT_TARGETS["source_trace"]
    example_digest_prompt.write_text(build_example_digest_prompt(ctx).strip() + "\n", encoding="utf-8")
    strategy_prompt.write_text(build_strategy_prompt(ctx).strip() + "\n", encoding="utf-8")
    roadmap_prompt.write_text(build_execution_roadmap_prompt(ctx).strip() + "\n", encoding="utf-8")
    source_trace_prompt.write_text(build_source_trace_prompt(ctx).strip() + "\n", encoding="utf-8")

    manifest = {
        "workflow_step": FIGURE_WORKFLOW_STEP,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "workspace": str(workspace),
        "title": manuscript_title,
        "target_journal": target_journal,
        "inputs": INPUT_TARGETS,
        "example_materials_dir": EXAMPLE_MATERIALS_DIR,
        "example_materials_index": EXAMPLE_MATERIALS_INDEX,
        "prompts": PROMPT_TARGETS,
        "outputs": OUTPUT_TARGETS,
        "audit_files": AUDIT_TARGETS,
        "policy": {
            "no_unverified_figure_sources": True,
            "direct_or_adapted_figures_need_permission": True,
            "captions_must_match_manuscript": True,
            "ai_suggestions_are_not_source_verification": True,
        },
    }
    manifest_file = workspace / "figure_workspace_manifest.json"
    manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    _append_action_log(
        workspace,
        phase="setup",
        action="make_figure_workspace",
        target=str(workspace),
        reason="initialize Step 11 figure strategy, source tracing, layout, caption, and permission workspace",
        output_file_or_plan_id="figure_workspace_manifest.json",
        human_review="not_required",
    )
    progress = refresh_figure_progress(workspace)
    return FigureWorkspaceResult(
        workspace=workspace,
        example_digest_prompt_file=example_digest_prompt,
        strategy_prompt_file=strategy_prompt,
        roadmap_prompt_file=roadmap_prompt,
        source_trace_prompt_file=source_trace_prompt,
        manifest_file=manifest_file,
        progress_file=workspace / "figure_progress.json",
    )


def make_figure_strategy_online_pack(
    workspace: str | Path,
    *,
    outdir: str | Path | None = None,
    include_example_images: bool = False,
    include_manuscript: bool = False,
) -> FigureStrategyOnlinePackResult:
    """Create a safe online round-trip package for Step 11 strategy analysis.

    By default the package includes the structured figure-example digest only,
    keeping Step 11A focused on extracting narrative strategy from exemplars.
    When include_example_images=True, it also includes exemplar screenshot/image
    previews and captions, while still excluding original PDFs.
    """
    ws = Path(workspace).expanduser().resolve()
    if not (ws / "figure_workspace_manifest.json").exists():
        raise FileNotFoundError(f"Figure workspace not found: {ws}")
    figure_examples = ws / INPUT_TARGETS["figure_examples"]
    if not _input_ready(figure_examples):
        raise FileNotFoundError(f"figure_examples.md is not ready for online strategy analysis: {figure_examples}")
    manuscript = ws / INPUT_TARGETS["manuscript"]
    if include_manuscript and not _input_ready(manuscript):
        raise FileNotFoundError(f"manuscript_for_figures.md is not ready for online strategy analysis: {manuscript}")
    strategy_prompt = ws / PROMPT_TARGETS["strategy"]
    if not strategy_prompt.exists():
        raise FileNotFoundError(f"Strategy prompt not found: {strategy_prompt}")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    root = Path(outdir).expanduser().resolve() if outdir else ws / ROUNDTRIP_DIR
    pack_dir = root / f"input_figure_strategy_{stamp}"
    if pack_dir.exists():
        shutil.rmtree(pack_dir)
    (pack_dir / "01_inputs").mkdir(parents=True, exist_ok=True)
    (pack_dir / "02_ai_prompts").mkdir(parents=True, exist_ok=True)

    shutil.copyfile(figure_examples, pack_dir / INPUT_TARGETS["figure_examples"])
    if include_manuscript:
        shutil.copyfile(manuscript, pack_dir / INPUT_TARGETS["manuscript"])
    requirements = ws / INPUT_TARGETS["target_requirements"]
    if requirements.exists():
        shutil.copyfile(requirements, pack_dir / INPUT_TARGETS["target_requirements"])
    copied_example_assets = 0
    if include_example_images:
        copied_example_assets = _copy_online_example_image_materials(ws / EXAMPLE_MATERIALS_DIR, pack_dir / EXAMPLE_MATERIALS_DIR)
    shutil.copyfile(strategy_prompt, pack_dir / PROMPT_TARGETS["strategy"])
    _write_strategy_online_readme(
        pack_dir,
        ws,
        include_example_images=include_example_images,
        include_manuscript=include_manuscript,
        copied_example_assets=copied_example_assets,
    )
    output_template = pack_dir / OUTPUT_PACKAGE_TEMPLATE_DIR
    _write_strategy_output_template(output_template)
    _write_strategy_online_manifest(
        pack_dir,
        ws,
        strategy_prompt=pack_dir / PROMPT_TARGETS["strategy"],
        include_example_images=include_example_images,
        include_manuscript=include_manuscript,
        copied_example_assets=copied_example_assets,
    )

    suffix = _strategy_pack_suffix(include_manuscript=include_manuscript, include_example_images=include_example_images)
    zip_file = root / f"ONLINE_INPUT_FIGURE_STRATEGY{suffix}_{stamp}.zip"
    if zip_file.exists():
        zip_file.unlink()
    _zip_dir(pack_dir, zip_file)
    _append_action_log(
        ws,
        phase="online_strategy",
        action="make_figure_strategy_online_pack",
        target=str(zip_file),
        reason=f"safe online package for Step 11 figure narrative strategy analysis; include_manuscript={include_manuscript}; include_example_images={include_example_images}; excludes original PDFs",
        output_file_or_plan_id=zip_file.name,
        human_review="not_required",
    )
    refresh_figure_progress(ws)
    return FigureStrategyOnlinePackResult(
        workspace=ws,
        pack_dir=pack_dir,
        zip_file=zip_file,
        prompt_file=pack_dir / PROMPT_TARGETS["strategy"],
        output_template_dir=output_template,
    )


def refresh_figure_progress(workspace: str | Path, *, write: bool = True) -> dict[str, Any]:
    ws = Path(workspace).expanduser().resolve()
    if not ws.exists():
        return {"workflow_step": FIGURE_WORKFLOW_STEP, "overall_status": "not_created", "workspace": str(ws)}
    inventory_rows = read_csv_rows(ws / AUDIT_TARGETS["figure_inventory"])
    source_rows = read_csv_rows(ws / AUDIT_TARGETS["source_image_register"])
    permission_rows = read_csv_rows(ws / AUDIT_TARGETS["permission_register"])
    example_material_files = _count_example_material_files(ws / EXAMPLE_MATERIALS_DIR)
    missing_inputs: list[str] = []
    for key, rel in INPUT_TARGETS.items():
        ready = _reference_map_ready(ws) if key == "reference_map" else _input_ready(ws / rel)
        if not ready:
            missing_inputs.append(key)
    open_permissions = sum(1 for row in permission_rows if _open_status(row.get("permission_status")))
    figures_with_assets = sum(1 for row in inventory_rows if clean_text(row.get("asset_path")))
    strategy_ready = _target_done(ws / OUTPUT_TARGETS["strategy_report"])
    roadmap_ready = _target_done(ws / OUTPUT_TARGETS["execution_roadmap"])
    captions_ready = _target_done(ws / OUTPUT_TARGETS["captions"])
    if missing_inputs:
        status = "missing_required_inputs"
    elif not strategy_ready:
        status = "ready_for_strategy_analysis"
    elif not roadmap_ready:
        status = "strategy_done_ready_for_roadmap"
    elif not inventory_rows:
        status = "roadmap_done_needs_inventory"
    elif open_permissions:
        status = "figures_need_permission_closure"
    elif not captions_ready:
        status = "figures_need_captions"
    else:
        status = "figures_ready_for_submission_check"
    progress = {
        "workflow_step": FIGURE_WORKFLOW_STEP,
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "overall_status": status,
        "workspace": str(ws),
        "missing_inputs": missing_inputs,
        "figure_rows": len(inventory_rows),
        "source_image_rows": len(source_rows),
        "permission_rows": len(permission_rows),
        "example_material_files": example_material_files,
        "example_materials_ready": example_material_files > 0,
        "open_permissions": open_permissions,
        "figures_with_assets": figures_with_assets,
        "strategy_report_ready": strategy_ready,
        "execution_roadmap_ready": roadmap_ready,
        "captions_ready": captions_ready,
        "layout_notes_ready": _target_done(ws / OUTPUT_TARGETS["layout_notes"]),
        "outputs": {key: "done" if _target_done(ws / rel) else "missing" for key, rel in OUTPUT_TARGETS.items()},
        "next_actions": _next_actions(status, missing_inputs, example_material_files=example_material_files),
    }
    if write:
        (ws / "figure_progress.json").write_text(json.dumps(progress, ensure_ascii=False, indent=2), encoding="utf-8")
    return progress


def merge_figure_output(workspace: str | Path, source: str | Path) -> FigureMergeResult:
    ws = Path(workspace).expanduser().resolve()
    if not (ws / "figure_workspace_manifest.json").exists():
        raise FileNotFoundError(f"Figure workspace not found: {ws}")
    src = Path(source).expanduser().resolve()
    if not src.exists():
        raise FileNotFoundError(f"Figure output package not found: {src}")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    extract_dir = ws / ROUNDTRIP_DIR / f"merged_figure_output_{stamp}"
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
    materials_found = _find_candidate_dir(extract_dir, EXAMPLE_MATERIALS_DIR, Path(EXAMPLE_MATERIALS_DIR).name)
    if materials_found:
        dest = ws / EXAMPLE_MATERIALS_DIR
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copytree(
            materials_found,
            dest,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns(".DS_Store", "__MACOSX", ".git", ".venv", "__pycache__"),
        )
        _write_example_materials_template(dest)
        _write_example_materials_index(dest)
        copied_markdown.append(f"{EXAMPLE_MATERIALS_DIR}/")

    for rel in [INPUT_TARGETS["figure_examples"]]:
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if found and _input_ready(found):
            dest = ws / rel
            backup_if_needed(dest)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(found.read_text(encoding="utf-8", errors="ignore").strip() + "\n", encoding="utf-8")
            copied_markdown.append(rel)

    for rel in OUTPUT_TARGETS.values():
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if found and has_meaningful_markdown(found):
            dest = ws / rel
            backup_if_needed(dest)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(found.read_text(encoding="utf-8", errors="ignore").strip() + "\n", encoding="utf-8")
            copied_markdown.append(rel)

    csv_targets = {
        AUDIT_TARGETS["figure_inventory"]: FIGURE_INVENTORY_HEADERS,
        AUDIT_TARGETS["source_image_register"]: SOURCE_IMAGE_HEADERS,
        AUDIT_TARGETS["permission_register"]: PERMISSION_HEADERS,
    }
    merged_csv: list[str] = []
    for rel, headers in csv_targets.items():
        found = _find_candidate_file(extract_dir, rel, Path(rel).name)
        if not found:
            continue
        dest = ws / rel
        write_csv_if_missing(dest, headers)
        count = append_csv_rows(dest, found, extra_defaults={})
        if count:
            merged_csv.append(rel)

    appended_todos: list[str] = []
    for name in ["LOCAL_AI_TODO.md", "FIGURE_TODO.md", "local_ai_todo.md"]:
        for found in extract_dir.rglob(name):
            if has_meaningful_markdown(found):
                dest = ws / AUDIT_TARGETS["local_ai_todo"]
                _append_todo_markdown(dest, found, source_name=src.name)
                appended_todos.append(str(found.relative_to(extract_dir)))

    _append_action_log(
        ws,
        phase="merge",
        action="merge_figure_output",
        target=str(src),
        reason=f"markdown={len(copied_markdown)}, csv={len(merged_csv)}, todos={len(appended_todos)}",
        output_file_or_plan_id=str(extract_dir.relative_to(ws)),
        human_review="pending",
    )
    progress = refresh_figure_progress(ws)
    return FigureMergeResult(ws, src, extract_dir, copied_markdown, merged_csv, appended_todos, progress)


def build_example_digest_prompt(ctx: dict[str, str]) -> str:
    return f"""# ReviewFlow Step 11-0 — 一站式范文材料准备与配图范文包整理（本地 AI 优先）

角色
你是一位严谨的本地学术图表资料整理员。你的任务不是评价我的论文，也不是生成最终配图策略，而是一次性完成“范文材料准备 + 配图范文包整理”：把我提供的高质量综述范文 PDF、tmp 图片、截图、图题、caption 或提取文本复制/归档到 ReviewFlow 工作区，并整理成后续 AI 可读取的《配图范文包》。

使用场景
本提示词优先用于有本地文件读写能力的本地 AI / agent。请基于我提供的范文材料工作；如果材料在 `/tmp`、`/var/folders/.../tmp...` 或下载临时目录中，必须先复制到下方目标材料包目录，不能只引用临时路径。若 tmp 图片已经由本地 AI 从范文 PDF 中整理/导出，请优先使用这些现成图片，不要重复裁图或重复导出。不要编造图片内容，不要从记忆补全文献细节。

目标输出文件
- 持久范文材料包目录：`{ctx['example_materials']}`
- 范文材料索引：`{ctx['example_materials_index']}`
- 配图范文包 Markdown：`{ctx['figure_examples']}`

材料
- 当前持久材料包目录：`{ctx['example_materials']}`
- 当前材料索引：`{ctx['example_materials_index']}`
- 当前索引到的持久材料文件数：`{ctx['example_material_files']}`
- 范文 PDF / 已由本地 AI 整理出的 tmp 图片目录 / Figure 截图 / 已提取文本：优先读取我在本轮对话中提供的路径或附件；若已有 tmp 图片，则直接复制和归档；只有在缺少图片时才尝试从 PDF/页面渲染中识别和导出 Figure 预览图，无法可靠导出时明确列出需要我补充的 Figure 截图。
- 目标期刊或风格：`{ctx['target_journal']}`

一站式执行任务
0. 默认按“从零整理模式”执行：如果我只提供范文 PDF，你需要从 PDF 开始完成材料准备，尽力提取或渲染 Figure 预览图、整理 captions，并生成下面所有目标文件。
1. 先检查我提供的路径、附件或当前工作区中是否已有范文材料。若材料在临时目录，复制到 `{ctx['example_materials']}`；若 tmp 图片已经存在，直接使用并稳定重命名，不重新提取。
2. 按以下结构归档材料，必要时创建目录并重命名副本：
   ```text
   example_review_1/
     paper.pdf
     captions.md
     figures/
       figure_01.png
       figure_02.png
   example_review_2/
     paper.pdf
     captions.md
     figures/
       figure_01.png
   ```
3. 如果原始文件名已经清楚，可保留原名；如果文件名混乱，请复制为稳定名称，并在索引中记录原始文件名。
4. 如果只有整篇 PDF 且你具备本地工具能力，必须尝试生成用于分析的 Figure 预览图或页面截图；若无法可靠裁出单图，至少保存包含 Figure 的页面截图，并在 `captions.md` 和索引中说明。
5. 创建或更新 `{ctx['example_materials_index']}`，列出每个材料文件、类型、来源路径或附件名、对应 Figure、是否需要人工补充。
6. 最后生成 `{ctx['figure_examples']}`，作为后续策略分析唯一需要读取的结构化范文包。
7. 最终必须同时产出两类结果：`figure_examples.md` 和 `{ctx['example_materials']}` 下的图片材料包。不要只产出 Markdown。

整理原则
1. 只做结构化整理，不做长篇全文复述。
2. 保留足够信息让后续 AI 判断配图叙事：标题、摘要要点、引言问题框架、Figure 顺序、caption 要点、图像类型、panel 组成、图文功能。
3. 不输出大段原文，尤其不要长篇复制商业论文正文；caption 可简要改写为要点。
4. 图像内容必须基于可见图片、caption 或我提供的说明；无法确认时写“未确认/需人工补充”。
5. 如果范文有多篇，请分别整理 Example Review 1、Example Review 2。
6. 读取图片时优先使用每张 Figure 的独立截图或导出图；PDF 用于标题、摘要、引言和上下文核对。不要把预览截图当作正式可复用素材。
7. 预览图只用于“帮助 AI 分析范文配图策略”，不进入最终论文素材库；正式复用图片后续另存到 `source_images/` 并走版权流程。

`{ctx['figure_examples']}` 请严格按以下 Markdown 结构写入：

# Figure Example Digest

## Example Review 1

### Bibliographic Info
- Title:
- Journal / Year:
- DOI:
- Review type:
- Why this is a useful figure exemplar:

### Abstract-Level Framing
- Central problem:
- Scope of the review:
- Main classification logic:

### Introduction-Level Visual Setup
- Opening problem:
- Key challenges introduced before Figure 1:
- Visual concepts that recur through the paper:

### Figure Map

| Figure | Article position | Caption gist | Visual type | Panel structure | Narrative function | Original overview or literature-sourced evidence | Notes / uncertainties |
|---|---|---|---|---|---|---|---|
| Figure 1 |  |  |  |  |  |  |  |

### Figure-by-Figure Notes

#### Figure 1
- Caption gist:
- Visible elements:
- Panel logic:
- What this figure helps readers understand:
- Why it is placed here:
- Relevance for my review:
- Missing information to confirm:

#### Figure 2
- Caption gist:
- Visible elements:
- Panel logic:
- What this figure helps readers understand:
- Why it is placed here:
- Relevance for my review:
- Missing information to confirm:

继续列出所有 Figure，禁止省略。

### Overall Figure Strategy Observed
- Opening figure pattern:
- Body composite figure pattern:
- Balance between schematics, data plots, microscopy/images, workflows, comparison tables:
- How captions connect figures to the text:
- Any permission/copyright signals visible in captions:

## Cross-Example Comparison
如果有两篇范文，请比较：
- Figure 1/2 的共同功能：
- 主体复合图的共同组合方式：
- 哪些图适合作为“原创开篇图”参考：
- 哪些图适合作为“亮点引用图”参考：

输出要求
如果你有本地文件写入能力，请实际创建/更新上述文件，然后简短汇报写入了哪些路径和仍缺什么。不要只给建议。不要宣称版权已确认。
如果你没有本地文件写入能力，请输出可直接保存为 `{ctx['figure_examples']}` 的完整 Markdown，并列出我需要手动放入 `{ctx['example_materials']}` 的文件清单。
"""


def build_strategy_prompt(ctx: dict[str, str]) -> str:
    return f"""# ReviewFlow Step 11A — 配图叙事策略分析

角色
你是一位顶尖学术期刊的资深图表编辑，拥有洞察学术叙事和视觉逻辑的敏锐眼光。你的任务不是对图片进行僵硬分类，而是发现一篇成功综述如何战略性组织视觉元素。

背景
我正在撰写综述论文：`{ctx['title']}`。目标期刊/风格：`{ctx['target_journal']}`。
我观察到优秀综述通常先用 1-2 张高度概括的原创示意图开篇，然后主体部分由多张复合图构成；复合图内容往往由关键文献中的“亮点图”驱动。请你验证并深化这一观察。

材料
- 配图范文：`{ctx['figure_examples']}`
- 目标期刊图表要求：`{ctx['requirements']}`

任务
请基于配图范文输出一份《综述配图叙事策略报告》，建议写入：
`{ctx['strategy_report']}`

必须分析：
1. Figure 1 和 Figure 2 是否为原创、高度概括的概念图或流程图；它们如何定调、搭建路线图或界定问题。
2. Figure 3 之后是否多为复合图，以及复合图如何呼应正文关键文献。
3. 当范文重点讨论某篇文献时，复合图子图是否来自该文献的代表性亮点图。
4. 复合图组合模式：单一文献深度解析、多文献横向对比、机制/数据/形貌混合等。
5. 输出可迁移的宏观策略：建议图表总数范围、是否需要 1-2 张原创开篇图、主体图是否采用亮点驱动、何时用单文献深度图、何时用多文献对比图。
6. 明确本报告只总结范文策略，不做基于我论文全文的逐图定位；逐图位置、章节分布、首选/备选/兜底文献应留给 Step 11B 路线图提示处理。

输出要求
使用清晰 Markdown。不要生成正式图片，不要编造范文中不存在的图。若材料缺失，请列出必须补充的范文信息。
"""


def build_execution_roadmap_prompt(ctx: dict[str, str]) -> str:
    return f"""# ReviewFlow Step 11B — 配图执行路线图

角色
你是一位顶尖的学术视觉策略顾问和执行总监。你的任务是融合《综述配图叙事策略报告》和我的论文全文，输出具备决策智能和风险预案的终极配图执行路线图。

材料
- 论文全文：`{ctx['manuscript']}`
- 配图策略报告：`{ctx['strategy_report']}`
- 参考文献编号表 / RE map：`{ctx['reference_map']}`
- 目标期刊图表要求：`{ctx['requirements']}`

输出文件建议
- 配图执行路线图：`{ctx['execution_roadmap']}`
- 配图清单 CSV：`{ctx['figure_inventory']}`
- 权限清单 CSV：`{ctx['permission_register']}`

全局规划原则
1. 从整篇论文宏观结构出发，让图表均衡分布在引言、各核心主题章节、结论与展望。
2. 严格避免图表扎堆。每张图都必须服务所在章节的叙事目标。
3. 主动识别最需要图表增强论证或提升理解效率的位置。

每张建议图表必须包含：
1. 图表定位：插入的具体章节/段落位置，以及建议 Figure 编号。
2. 战略判断：核心功能是什么，更适合原创还是引用，并说明理由。
3. 原创方案：若建议原创，说明元素、风格、信息层级、叙事逻辑和子图安排。
4. 引用方案：若建议引用，说明图片类型、组合方式和图注重点。
5. 引用兜底策略：任何需要从参考文献找图的位置，都必须给出：
   - 首选方案：图片类型 + 2-3 个最可能含有此图的 [REXXX]。
   - 备选文献：首选找不到时的其他 [REXXX]。
   - 最终兜底：找不到特定类型图片时，在首选文献中寻找能支撑同一论点的另一类图片。

输出格式
请完整输出所有建议图表，禁止“同理不再赘述”“以下略”“后续格式同上”等省略。不要把 AI 建议当作已验证来源；所有引用图必须等待本地/人工回到原始论文核对。
"""


def build_source_trace_prompt(ctx: dict[str, str]) -> str:
    return f"""# ReviewFlow Step 11C — 引用图溯源、图注与版权闭环

角色
你是严谨的学术图表执行编辑。你的任务是把配图路线图转化为可核查的素材清单、图注草稿和版权闭环清单。

材料
- 配图执行路线图：`{ctx['execution_roadmap']}`
- 参考文献编号表 / RE map：`{ctx['reference_map']}`
- 目标期刊图表要求：`{ctx['requirements']}`

任务
1. 对每个引用或改编图位，列出必须回到原始论文核对的内容：RE 编号、DOI/ZoteroKey、原文 Figure/panel、图片类型、支撑论点。
2. 更新或生成 `figure_inventory.csv`：记录图位、来源、首选/备选/兜底、素材路径、图注状态、排版状态、版权状态。
3. 更新或生成 `source_image_register.csv`：记录每个本地素材文件来源、类型、分辨率/格式和版权状态。
4. 更新或生成 `permission_register.csv`：记录是否需要授权、出版社、reuse type、申请状态、授权文件和图注授权语。
5. 起草 `figure_captions.md`：每张图第一句说明核心论点，每个 panel 逐一解释；不要引入正文未讨论的新事实。

硬性规则
- 不得只根据 AI 描述确认图片存在，必须回到原始论文核对。
- 不得从二手综述或网络截图转引图片。
- 改编图使用 `Adapted with permission`，原样复用图使用 `Reproduced with permission`，具体措辞以授权凭证为准。
- 不确定授权状态时，不能进入投稿稿件。
"""


def _copy_or_placeholder(src: str | Path | None, dest: Path, placeholder: str, *, required_label: str) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    raw = clean_text(str(src or ""))
    if not raw:
        if not dest.exists():
            dest.write_text(placeholder, encoding="utf-8")
        return dest
    source = Path(raw).expanduser().resolve()
    if not source.exists():
        raise FileNotFoundError(f"{required_label} not found: {source}")
    if source.resolve() != dest.resolve():
        backup_if_needed(dest)
        shutil.copyfile(source, dest)
    return dest


def _prepare_example_materials(src: str | Path | None, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    raw = clean_text(str(src or ""))
    if raw:
        source = Path(raw).expanduser().resolve()
        if not source.exists():
            raise FileNotFoundError(f"figure example materials not found: {source}")
        if source.resolve() != dest.resolve():
            if source.is_dir():
                shutil.copytree(
                    source,
                    dest,
                    dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(".DS_Store", "__MACOSX", ".git", ".venv", "__pycache__"),
                )
            else:
                target = _target_for_single_example_material(source, dest)
                backup_if_needed(target)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
    _write_example_materials_template(dest)
    _write_example_materials_index(dest)
    return dest


def _target_for_single_example_material(source: Path, dest: Path) -> Path:
    suffix = source.suffix.lower()
    if suffix == ".pdf":
        return dest / "example_review_1" / "paper.pdf"
    if suffix in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".heic"}:
        return dest / "example_review_1" / "figures" / source.name
    if suffix in {".md", ".txt"}:
        return dest / "example_review_1" / "captions.md"
    return dest / source.name


def _write_example_materials_template(dest: Path) -> None:
    for rel in ["example_review_1/figures", "example_review_2/figures"]:
        (dest / rel).mkdir(parents=True, exist_ok=True)
    readme = dest / "README.md"
    if not readme.exists():
        readme.write_text(
            "# Example Review Materials\n\n"
            "Use this folder for exemplar-review materials that help local AI analyze figure strategy.\n\n"
            "Recommended structure:\n\n"
            "```text\n"
            "example_review_1/\n"
            "  paper.pdf\n"
            "  captions.md\n"
            "  figures/\n"
            "    figure_1.png\n"
            "    figure_2.png\n"
            "example_review_2/\n"
            "  paper.pdf\n"
            "  captions.md\n"
            "  figures/\n"
            "    figure_1.png\n"
            "```\n\n"
            "These images are analysis previews only. Formal reusable figure assets belong in `source_images/` after the roadmap is approved.\n",
            encoding="utf-8",
        )
    for review in ["example_review_1", "example_review_2"]:
        captions = dest / review / "captions.md"
        if not captions.exists():
            captions.write_text(
                f"# {review} Captions\n\n"
                "Paste or summarize the exemplar review title, abstract, introduction notes, and every Figure caption here.\n",
                encoding="utf-8",
            )


def _write_example_materials_index(dest: Path) -> Path:
    files = _example_material_files(dest)
    index = dest / Path(EXAMPLE_MATERIALS_INDEX).name
    lines = [
        "# Example Materials Index",
        "",
        f"- material_dir: `{dest}`",
        f"- file_count: {len(files)}",
        "",
        "| file | kind | size_bytes |",
        "|---|---|---|",
    ]
    for path in files:
        rel = path.relative_to(dest).as_posix()
        lines.append(f"| `{rel}` | {_material_kind(path)} | {path.stat().st_size} |")
    index.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return index


def _example_material_files(dest: Path) -> list[Path]:
    if not dest.exists():
        return []
    skip = {"README.md", Path(EXAMPLE_MATERIALS_INDEX).name}
    files: list[Path] = []
    for path in sorted(dest.rglob("*")):
        if not path.is_file() or path.name in skip or path.name.startswith(".") or "__MACOSX" in path.parts:
            continue
        if path.name == "captions.md":
            text = path.read_text(encoding="utf-8", errors="ignore")
            if "Paste or summarize the exemplar review" in text:
                continue
        files.append(path)
    return files


def _count_example_material_files(dest: Path) -> int:
    return len(_example_material_files(dest))


def _material_kind(path: Path) -> str:
    suffix = path.suffix.lower().lstrip(".")
    if suffix == "pdf":
        return "pdf"
    if suffix in {"png", "jpg", "jpeg", "tif", "tiff", "webp", "heic"}:
        return "image"
    if suffix in {"md", "txt"}:
        return "caption_or_text"
    return suffix or "file"


def _copy_online_example_image_materials(src: Path, dest: Path) -> int:
    if not src.exists():
        return 0
    copied = 0
    allowed_suffixes = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".heic", ".md", ".txt"}
    for path in _example_material_files(src):
        if path.suffix.lower() not in allowed_suffixes:
            continue
        rel = path.relative_to(src)
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        copied += 1
    if copied:
        _write_online_example_materials_index(dest)
    return copied


def _write_online_example_materials_index(dest: Path) -> None:
    files = _example_material_files(dest)
    index = dest / Path(EXAMPLE_MATERIALS_INDEX).name
    lines = [
        "# Online Example Image Materials Index",
        "",
        "This online pack contains only exemplar preview images/screenshots and captions/text files.",
        "Original PDFs are intentionally excluded.",
        "",
        f"- file_count: {len(files)}",
        "",
        "| file | kind | size_bytes |",
        "|---|---|---|",
    ]
    for path in files:
        rel = path.relative_to(dest).as_posix()
        lines.append(f"| `{rel}` | {_material_kind(path)} | {path.stat().st_size} |")
    index.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")


def _copy_reference_map(src: str | Path | None, dest: Path) -> Path:
    raw = clean_text(str(src or ""))
    if raw:
        source = Path(raw).expanduser().resolve()
        if not source.exists():
            raise FileNotFoundError(f"reference map not found: {source}")
        if source.suffix.lower() != ".csv":
            dest = dest.with_suffix(source.suffix or ".md")
        if source.resolve() != dest.resolve():
            backup_if_needed(dest)
            shutil.copyfile(source, dest)
        return dest
    if not dest.exists():
        _write_csv(dest, ["ref_id", "doi", "title", "zotero_key", "notes"], [])
    return dest


def _write_output_placeholders(workspace: Path) -> None:
    for key, rel in OUTPUT_TARGETS.items():
        path = workspace / rel
        if not path.exists():
            title = key.replace("_", " ").title()
            path.write_text(f"# {title}\n\nPending Step 11 AI output.\n", encoding="utf-8")


def _write_audit_markdown(workspace: Path) -> None:
    action_log = workspace / AUDIT_TARGETS["ai_action_log"]
    if not action_log.exists():
        action_log.write_text("# AI action log — Step 11 figures\n\n| time | phase | action | target | reason | human_review |\n|---|---|---|---|---|---|\n", encoding="utf-8")
    todo = workspace / AUDIT_TARGETS["local_ai_todo"]
    if not todo.exists():
        todo.write_text("# Local AI TODO — Step 11 figures\n\n- [ ] Add or select figure examples.\n- [ ] Run strategy analysis.\n- [ ] Run execution roadmap.\n- [ ] Trace source figures and close permissions.\n", encoding="utf-8")
    checklist = workspace / AUDIT_TARGETS["human_review_checklist"]
    if not checklist.exists():
        checklist.write_text(
            "# Human review checklist — Step 11 figures\n\n"
            "- [ ] 每张图都有明确正文位置和叙事功能。\n"
            "- [ ] 每个引用图已回到原始论文核对。\n"
            "- [ ] 图注与正文论点一致，没有新增未讨论事实。\n"
            "- [ ] 所有直接引用或改编图完成授权并归档。\n",
            encoding="utf-8",
        )


def _write_output_package_template(workspace: Path) -> None:
    root = workspace / ROUNDTRIP_DIR / OUTPUT_PACKAGE_TEMPLATE_DIR
    figure_examples = root / INPUT_TARGETS["figure_examples"]
    if not figure_examples.exists():
        figure_examples.parent.mkdir(parents=True, exist_ok=True)
        figure_examples.write_text("# Figure Example Digest\n\nPending Step 11 example digest output.\n", encoding="utf-8")
    for rel in OUTPUT_TARGETS.values():
        path = root / rel
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"# {Path(rel).stem}\n\n", encoding="utf-8")
    for rel, headers in [
        (AUDIT_TARGETS["figure_inventory"], FIGURE_INVENTORY_HEADERS),
        (AUDIT_TARGETS["source_image_register"], SOURCE_IMAGE_HEADERS),
        (AUDIT_TARGETS["permission_register"], PERMISSION_HEADERS),
    ]:
        write_csv_if_missing(root / rel, headers)


def _write_strategy_output_template(root: Path) -> None:
    report = root / OUTPUT_TARGETS["strategy_report"]
    report.parent.mkdir(parents=True, exist_ok=True)
    if not report.exists():
        report.write_text("# Figure Strategy Report\n\n", encoding="utf-8")
    todo = root / "05_audit" / "LOCAL_AI_TODO.md"
    todo.parent.mkdir(parents=True, exist_ok=True)
    if not todo.exists():
        todo.write_text(
            "# Local AI TODO - Figure Strategy\n\n"
            "- [ ] Save the online strategy analysis in `03_outputs/figure_strategy_report.md`.\n",
            encoding="utf-8",
        )


def _strategy_pack_suffix(*, include_manuscript: bool, include_example_images: bool) -> str:
    if include_manuscript and include_example_images:
        return "_WITH_MANUSCRIPT_AND_IMAGES"
    if include_manuscript:
        return "_WITH_MANUSCRIPT"
    if include_example_images:
        return "_WITH_IMAGES"
    return ""


def _write_strategy_online_readme(
    pack_dir: Path,
    workspace: Path,
    *,
    include_example_images: bool,
    include_manuscript: bool,
    copied_example_assets: int,
) -> None:
    readme = pack_dir / "00_README_FIGURE_STRATEGY_ONLINE.md"
    manuscript_note = (
        "- `01_inputs/manuscript_for_figures.md`: your completed manuscript for tailoring the figure strategy.\n"
        if include_manuscript
        else ""
    )
    image_note = (
        f"- `01_inputs/example_review_materials/`: exemplar preview images/screenshots and captions ({copied_example_assets} files). Original PDFs are excluded.\n"
        if include_example_images
        else ""
    )
    screenshot_exclusion_note = "" if include_example_images else "- Figure screenshots / extracted images. Use the with-images pack if you want the online model to inspect visuals.\n"
    manuscript_exclusion_note = "" if include_manuscript else "- Your full manuscript.\n"
    readme.write_text(
        "# ReviewFlow Step 11 Strategy Online Pack\n\n"
        "Upload this zip/folder to an online AI only for the figure-narrative strategy analysis step.\n\n"
        "Included:\n"
        f"{manuscript_note}"
        "- `01_inputs/figure_examples.md`: structured exemplar figure digest.\n"
        "- `01_inputs/target_journal_figure_requirements.md`: optional target journal figure rules.\n"
        f"{image_note}"
        "- `02_ai_prompts/FIGURE_STRATEGY_ANALYSIS_PROMPT.md`: prompt to run.\n"
        "- `OUTPUT_PACKAGE_TEMPLATE/03_outputs/figure_strategy_report.md`: fill this and return the template folder/zip.\n\n"
        "Not included by design:\n"
        "- Original exemplar PDFs.\n"
        f"{screenshot_exclusion_note}"
        f"{manuscript_exclusion_note}\n"
        f"Local merge command after download: `python3 -m reviewflow.step11.cli merge-figure-output --workspace {workspace} --input <returned zip/folder>`\n",
        encoding="utf-8",
    )


def _write_strategy_online_manifest(
    pack_dir: Path,
    workspace: Path,
    *,
    strategy_prompt: Path,
    include_example_images: bool,
    include_manuscript: bool,
    copied_example_assets: int,
) -> None:
    inputs = [
        INPUT_TARGETS["figure_examples"],
        INPUT_TARGETS["target_requirements"],
    ]
    if include_manuscript:
        inputs.insert(0, INPUT_TARGETS["manuscript"])
    if include_example_images and copied_example_assets:
        inputs.append(EXAMPLE_MATERIALS_DIR)
    manifest = {
        "workflow_step": FIGURE_WORKFLOW_STEP,
        "online_phase": "figure_strategy_analysis",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "workspace": str(workspace),
        "prompt": str(strategy_prompt.relative_to(pack_dir)),
        "inputs": inputs,
        "output_template": OUTPUT_PACKAGE_TEMPLATE_DIR,
        "return_files": [
            f"{OUTPUT_PACKAGE_TEMPLATE_DIR}/{OUTPUT_TARGETS['strategy_report']}",
            f"{OUTPUT_PACKAGE_TEMPLATE_DIR}/05_audit/LOCAL_AI_TODO.md",
        ],
        "include_manuscript": include_manuscript,
        "include_example_images": include_example_images,
        "copied_example_asset_files": copied_example_assets,
        "excludes_original_pdfs": True,
        "excludes_user_full_manuscript": not include_manuscript,
        "merge_instruction": "reviewflow-step11 merge-figure-output --workspace <11_figures workspace> --input <returned zip/folder>",
    }
    (pack_dir / "online_pack_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")


def _write_csv(path: Path, headers: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in headers})


def _append_action_log(workspace: Path, *, phase: str, action: str, target: str, reason: str, output_file_or_plan_id: str, human_review: str) -> None:
    path = workspace / AUDIT_TARGETS["ai_action_log"]
    if not path.exists():
        _write_audit_markdown(workspace)
    line = f"| {datetime.now().isoformat(timespec='seconds')} | {phase} | {action} | `{target}` | {reason}; output={output_file_or_plan_id} | {human_review} |\n"
    with path.open("a", encoding="utf-8") as fh:
        fh.write(line)


def _append_todo_markdown(dest: Path, source: Path, *, source_name: str) -> None:
    block = source.read_text(encoding="utf-8", errors="ignore").strip()
    if not block:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("a", encoding="utf-8") as fh:
        fh.write(f"\n\n---\n\n## Imported figure TODO from {source_name}\n\n{block}\n")


def _find_candidate_file(root: Path, rel: str, basename: str) -> Path | None:
    direct = root / rel
    if direct.exists():
        return direct
    matches = sorted(root.rglob(basename))
    return matches[0] if matches else None


def _find_candidate_dir(root: Path, rel: str, basename: str) -> Path | None:
    direct = root / rel
    if direct.is_dir():
        return direct
    matches = sorted(path for path in root.rglob(basename) if path.is_dir())
    return matches[0] if matches else None


def _zip_dir(src: Path, dest_zip: Path) -> None:
    dest_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(src.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(src))


def _infer_title(path: Path) -> str:
    try:
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            stripped = line.strip()
            if stripped.startswith("# "):
                return clean_text(stripped.lstrip("# "))
    except Exception:
        return ""
    return ""


def _input_ready(path: Path) -> bool:
    if path.suffix.lower() == ".csv":
        rows = read_csv_rows(path)
        return bool(rows)
    if not has_meaningful_markdown(path):
        return False
    text = path.read_text(encoding="utf-8", errors="ignore")
    placeholder_markers = [
        "Pending Step 11",
        "Paste or select",
        "Paste or merge the local-AI-generated figure example digest",
        "Add 1-2 high-quality review examples here",
    ]
    if any(marker in text for marker in placeholder_markers):
        return False
    if path.name == "figure_examples.md":
        digest_markers = ["## Example Review", "### Figure Map", "| Figure |", "### Overall Figure Strategy Observed"]
        return any(marker in text for marker in digest_markers) or len(text.strip()) >= 200
    return True


def _reference_map_ready(workspace: Path) -> bool:
    primary = workspace / INPUT_TARGETS["reference_map"]
    if _input_ready(primary):
        return True
    for candidate in sorted(primary.parent.glob(f"{primary.stem}.*")):
        if candidate != primary and _input_ready(candidate):
            return True
    return False


def _target_done(path: Path) -> bool:
    return has_meaningful_markdown(path) and "Pending Step 11 AI output" not in path.read_text(encoding="utf-8", errors="ignore")


def _open_status(value: str | None) -> bool:
    status = clean_text(value).lower()
    if not status:
        return False
    return status not in {"done", "complete", "completed", "granted", "not_required", "not required", "waived", "closed", "resolved"}


def _next_actions(status: str, missing_inputs: list[str], *, example_material_files: int = 0) -> list[str]:
    if status == "missing_required_inputs":
        if "figure_examples" in missing_inputs:
            if example_material_files:
                return ["Copy FIGURE_EXAMPLE_DIGEST_PROMPT.md to local AI and point it to 01_inputs/example_review_materials/, then save or merge the returned 01_inputs/figure_examples.md."]
            return ["Add/select an exemplar material folder with PDFs, figure screenshots, and captions, then copy FIGURE_EXAMPLE_DIGEST_PROMPT.md to local AI and save or merge the returned 01_inputs/figure_examples.md."]
        return [f"Fill or select required inputs: {', '.join(missing_inputs)}."]
    mapping = {
        "ready_for_strategy_analysis": ["Copy FIGURE_STRATEGY_ANALYSIS_PROMPT.md to AI and save the returned report."],
        "strategy_done_ready_for_roadmap": ["Copy FIGURE_EXECUTION_ROADMAP_PROMPT.md to AI and save the returned roadmap."],
        "roadmap_done_needs_inventory": ["Use FIGURE_SOURCE_TRACE_AND_PERMISSION_PROMPT.md to populate figure_inventory.csv and permission_register.csv."],
        "figures_need_permission_closure": ["Close permission_register.csv rows or replace figures with original alternatives."],
        "figures_need_captions": ["Write figure_captions.md and verify each caption against the manuscript."],
        "figures_ready_for_submission_check": ["Perform final human review of figure files, captions, and permission evidence."],
    }
    return mapping.get(status, ["Review figure_progress.json."])
