from __future__ import annotations

import csv
import json
import re
import zipfile
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd

from reviewflow.step10.common import clean_text, confidence_to_float, parse_outline, pick_col, read_table, split_sections
from reviewflow.step10.merge_validate import ALIASES as CLASSIFICATION_ALIASES
from reviewflow.step10.promptpack import normalize_library

OUTPUT_COLUMNS = [
    "任务ID", "章节号", "总序号", "编号", "ZoteroKey", "关联类型",
    "与子章节的关联性", "可引用的关键论据或数据", "建议使用方式", "置信度", "注意事项",
]
RESULT_SUFFIX = "ANALYSIS_RESULT.csv"
UPLOAD_SUFFIX = "UPLOAD_TO_GPT_PRO.md"
UPLOAD_ZIP_SUFFIX = "UPLOAD_TO_GPT_PRO.zip"
MANIFEST_SUFFIX = "manifest.json"
RELEVANCE_RANK = {"A": 0, "B": 1, "C": 2, "D": 3, "": 9}


@dataclass(frozen=True)
class SectionPackResult:
    section: str
    section_dir: Path
    upload_file: Path
    zip_file: Path
    manifest_file: Path
    expected_result_file: str
    selected_count: int
    candidate_count: int
    omitted_count: int


def section_slug(section: str) -> str:
    return re.sub(r"[^0-9A-Za-z_.-]+", "_", section.strip()).strip("_") or "section"


def section_prefix(section: str) -> str:
    return f"SECTION_{section_slug(section)}"


def _find_classification_cols(df: pd.DataFrame) -> dict[str, str | None]:
    return {
        "ref_id": pick_col(df, CLASSIFICATION_ALIASES["ref_id"], label="ref_id"),
        "zotero_key": pick_col(df, CLASSIFICATION_ALIASES["zotero_key"], required=False, label="zotero_key"),
        "direct": pick_col(df, CLASSIFICATION_ALIASES["direct"], label="direct"),
        "indirect": pick_col(df, CLASSIFICATION_ALIASES["indirect"], required=False, label="indirect"),
        "contribution": pick_col(df, CLASSIFICATION_ALIASES["contribution"], required=False, label="contribution"),
        "confidence": pick_col(df, CLASSIFICATION_ALIASES["confidence"], required=False, label="confidence"),
        "reason": pick_col(df, CLASSIFICATION_ALIASES["reason"], required=False, label="reason"),
    }


def _load_classification_rows(classification_path: str | Path) -> dict[str, dict[str, Any]]:
    df = read_table(classification_path)
    cols = _find_classification_cols(df)
    out: dict[str, dict[str, Any]] = {}
    for _, row in df.iterrows():
        ref = clean_text(row.get(cols["ref_id"], ""))
        if not ref:
            continue
        out[ref] = {
            "编号": ref,
            "ZoteroKey_from_classification": clean_text(row.get(cols["zotero_key"], "")) if cols.get("zotero_key") else "",
            "最直接相关章节": clean_text(row.get(cols["direct"], "")),
            "间接相关章节": clean_text(row.get(cols["indirect"], "")) if cols.get("indirect") else "",
            "核心贡献与应用点": clean_text(row.get(cols["contribution"], "")) if cols.get("contribution") else "",
            "Step06置信度": clean_text(row.get(cols["confidence"], "")) if cols.get("confidence") else "",
            "Step06分类理由": clean_text(row.get(cols["reason"], "")) if cols.get("reason") else "",
        }
    return out


def _merge_library_and_classification(library_path: str | Path, classification_path: str | Path, sheet: str | int | None = None) -> list[dict[str, Any]]:
    papers = normalize_library(library_path, sheet=sheet)
    classes = _load_classification_rows(classification_path)
    merged: list[dict[str, Any]] = []
    for p in papers:
        ref = p.get("编号", "")
        c = classes.get(ref, {})
        item = dict(p)
        if c:
            item.update(c)
            if c.get("ZoteroKey_from_classification"):
                item["ZoteroKey"] = c["ZoteroKey_from_classification"]
        else:
            item.update({
                "最直接相关章节": "", "间接相关章节": "", "核心贡献与应用点": "",
                "Step06置信度": "", "Step06分类理由": "", "_warning": "missing_classification",
            })
        merged.append(item)
    return merged


def _year_sort_value(year: object) -> int:
    text = clean_text(year)
    m = re.search(r"(19|20)\d{2}", text)
    return int(m.group(0)) if m else 0


def _relevance_sort_value(level: object) -> int:
    text = clean_text(level).upper()
    return RELEVANCE_RANK.get(text[:1] if text else "", 8)


def _candidate_rows_for_section(papers: list[dict[str, Any]], section: str, include_indirect: bool = True, min_confidence: float | None = None) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for p in papers:
        direct_sections = split_sections(p.get("最直接相关章节", ""))
        indirect_sections = split_sections(p.get("间接相关章节", ""))
        is_direct = section in direct_sections
        is_indirect = include_indirect and section in indirect_sections
        if not is_direct and not is_indirect:
            continue
        conf = confidence_to_float(p.get("Step06置信度", ""))
        if min_confidence is not None and conf is not None and conf < min_confidence:
            continue
        item = dict(p)
        item["关联类型"] = "直接" if is_direct else "间接"
        item["直接章节列表"] = "；".join(direct_sections) if direct_sections else "无"
        item["间接章节列表"] = "；".join(indirect_sections) if indirect_sections else "无"
        item["_relation_rank"] = 0 if is_direct else 1
        item["_relevance_rank"] = _relevance_sort_value(item.get("相关性等级", ""))
        item["_confidence_rank"] = conf if conf is not None else -1.0
        item["_year_rank"] = _year_sort_value(item.get("发表年份", ""))
        candidates.append(item)
    candidates.sort(key=lambda x: (x["_relation_rank"], x["_relevance_rank"], -x["_confidence_rank"], -x["_year_rank"], int(x.get("原始number") or 999999)))
    return candidates


def build_section_index(outline_path: str | Path, library_path: str | Path, classification_path: str | Path, out_csv: str | Path, *, sheet: str | int | None = None, include_indirect: bool = True) -> Path:
    sections = parse_outline(outline_path)
    papers = _merge_library_and_classification(library_path, classification_path, sheet=sheet)
    rows: list[dict[str, Any]] = []
    for code, title in sections.items():
        direct_count = sum(1 for p in papers if code in split_sections(p.get("最直接相关章节", "")))
        indirect_count = sum(1 for p in papers if code in split_sections(p.get("间接相关章节", "")))
        rows.append({"章节号": code, "章节标题": title, "直接文献数": direct_count, "间接文献数": indirect_count, "合计候选数": direct_count + (indirect_count if include_indirect else 0)})
    out = Path(out_csv)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False, encoding="utf-8-sig")
    return out


def make_section_pack(outline_path: str | Path, library_path: str | Path, classification_path: str | Path, outdir: str | Path, *, section: str, sheet: str | int | None = None, include_indirect: bool = True, max_papers: int = 80, batch_size: int = 50, min_confidence: float | None = None, topic: str | None = None) -> SectionPackResult:
    sections = parse_outline(outline_path)
    if section not in sections:
        raise ValueError(f"章节号 {section} 不在大纲中。可用章节：{', '.join(sections)}")
    out_root = Path(outdir)
    out_root.mkdir(parents=True, exist_ok=True)
    sec_dir = out_root / section_slug(section)
    sec_dir.mkdir(parents=True, exist_ok=True)
    (sec_dir / "outputs").mkdir(exist_ok=True)
    (sec_dir / "batches").mkdir(exist_ok=True)

    outline_text = Path(outline_path).read_text(encoding="utf-8")
    topic_text = topic or _first_nonempty_line(outline_text) or "未指定综述题目"
    all_papers = _merge_library_and_classification(library_path, classification_path, sheet=sheet)
    candidates = _candidate_rows_for_section(all_papers, section, include_indirect=include_indirect, min_confidence=min_confidence)
    if max_papers and len(candidates) > max_papers:
        selected, omitted = candidates[:max_papers], candidates[max_papers:]
    else:
        selected, omitted = candidates, []
    for idx, p in enumerate(selected, start=1):
        p["节内序号"] = idx
    run_id = f"STEP07_{section_slug(section)}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    prefix = section_prefix(section)
    result_name = f"{prefix}_{RESULT_SUFFIX}"
    upload_name = f"{prefix}_{UPLOAD_SUFFIX}"
    zip_name = f"{prefix}_{UPLOAD_ZIP_SUFFIX}"
    manifest_name = f"{prefix}_{MANIFEST_SUFFIX}"

    selected_refs = {p.get("编号", "") for p in selected}
    selection_rows = []
    for p in candidates:
        selection_rows.append({
            "是否纳入本次AI分析": "是" if p.get("编号") in selected_refs else "否",
            "省略原因": "超过max_papers限制" if p.get("编号") not in selected_refs else "",
            "章节号": section,
            "关联类型": p.get("关联类型", ""),
            "编号": p.get("编号", ""),
            "ZoteroKey": p.get("ZoteroKey", ""),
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
        })
    pd.DataFrame(selection_rows).to_csv(sec_dir / f"{prefix}_selection.csv", index=False, encoding="utf-8-sig")
    with (sec_dir / f"{prefix}_papers.jsonl").open("w", encoding="utf-8") as f:
        for p in selected:
            f.write(json.dumps(_json_ready_paper(p), ensure_ascii=False) + "\n")
    with (sec_dir / f"{prefix}_analysis_template.csv").open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerow(OUTPUT_COLUMNS)

    manifest = {
        "workflow_step": "07_section_material_pack",
        "run_id": run_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "topic": topic_text,
        "section": section,
        "section_title": sections[section],
        "outline_file": str(outline_path),
        "library_file": str(library_path),
        "classification_file": str(classification_path),
        "include_indirect": include_indirect,
        "max_papers": max_papers,
        "batch_size": batch_size,
        "candidate_count": len(candidates),
        "selected_count": len(selected),
        "omitted_count": len(omitted),
        "expected_result_file": result_name,
        "output_columns": OUTPUT_COLUMNS,
        "expected_refs": [p["编号"] for p in selected],
        "expected_zotero_keys": {p["编号"]: p.get("ZoteroKey", "") for p in selected},
        "selected_refs_by_relation": {"direct": [p["编号"] for p in selected if p.get("关联类型") == "直接"], "indirect": [p["编号"] for p in selected if p.get("关联类型") == "间接"]},
        "omitted_refs": [p["编号"] for p in omitted],
    }
    (sec_dir / manifest_name).write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    prompt = build_section_upload_prompt(run_id, topic_text, outline_text, section, sections[section], selected, result_name)
    upload_file = sec_dir / upload_name
    upload_file.write_text(prompt, encoding="utf-8")
    zip_file = sec_dir / zip_name
    with zipfile.ZipFile(zip_file, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.write(upload_file, arcname=upload_name)
        zf.write(sec_dir / f"{prefix}_analysis_template.csv", arcname=f"{prefix}_analysis_template.csv")
        zf.write(sec_dir / manifest_name, arcname=manifest_name)
    for batch_no, start in enumerate(range(0, len(selected), batch_size), start=1):
        batch = selected[start:start + batch_size]
        bprompt = build_section_upload_prompt(f"{run_id}_B{batch_no:03d}", topic_text, outline_text, section, sections[section], batch, f"{prefix}_B{batch_no:03d}_{RESULT_SUFFIX}", batch_note=f"这是备用分批模式第 {batch_no} 批，共 {len(batch)} 篇。")
        (sec_dir / "batches" / f"{prefix}_B{batch_no:03d}_UPLOAD_TO_GPT_PRO.md").write_text(bprompt, encoding="utf-8")
    (sec_dir / "README.md").write_text(build_section_readme(section, sections[section], result_name, upload_name, zip_name, len(selected), len(candidates), len(omitted)), encoding="utf-8")
    build_section_index(outline_path, library_path, classification_path, out_root / "section_materials_index.csv", sheet=sheet, include_indirect=include_indirect)
    return SectionPackResult(section, sec_dir, upload_file, zip_file, sec_dir / manifest_name, result_name, len(selected), len(candidates), len(omitted))


def make_all_section_packs(outline_path: str | Path, library_path: str | Path, classification_path: str | Path, outdir: str | Path, *, sheet: str | int | None = None, include_indirect: bool = True, max_papers: int = 80, batch_size: int = 50, min_confidence: float | None = None, topic: str | None = None) -> list[SectionPackResult]:
    return [make_section_pack(outline_path, library_path, classification_path, outdir, section=section, sheet=sheet, include_indirect=include_indirect, max_papers=max_papers, batch_size=batch_size, min_confidence=min_confidence, topic=topic) for section in parse_outline(outline_path)]


def build_section_upload_prompt(run_id: str, topic: str, outline_text: str, section: str, section_title: str, papers: list[dict[str, Any]], result_filename: str, *, batch_note: str | None = None) -> str:
    header = ",".join(OUTPUT_COLUMNS)
    papers_text = "\n".join(format_section_paper(p, idx=i, total=len(papers)) for i, p in enumerate(papers, start=1))
    note = f"\n**批次说明：{batch_note}**\n" if batch_note else ""
    return f"""# ReviewFlow Step 07：单章节文献素材分析任务包

## 0. 任务声明

你正在执行 AI 综述写作项目中的 **Step 07 / section_material_pack / 章节材料包分析**。{note}

这一步的目标不是写正文，也不是生成段落大纲，而是把 Step 06 已经归入本章节的文献进一步分析为“可写作素材”。

**任务ID：{run_id}**  
**目标章节：{section} {section_title}**  
**预期论文数：{len(papers)}**  
**预期结果文件名：{result_filename}**

本文件已经包含全部材料：完整大纲、目标章节、候选文献清单、Step 06 分类理由和摘要。你不需要读取用户本地路径，也不要要求用户再上传其他文件。

## 1. 你负责什么

你负责逐篇判断这些文献如何支撑目标章节 `{section} {section_title}` 的写作，提炼可直接用于后续“段落大纲与论点聚类”的论据。

你不负责：不写正式综述正文；不生成段落级大纲；不生成参考文献格式；不写入 Zotero；不联网补充论文事实。

## 2. 综述题目

{topic}

## 3. 完整大纲

{outline_text}

## 4. 当前目标子章节

```text
{section} {section_title}
```

请首先在内部理解这个子章节的核心任务：它要讨论什么科学问题、需要哪些类型的证据、哪些文献只能作为背景或对比材料。

## 5. 输出 CSV 格式，必须完全一致

请生成一个可下载 CSV 文件，文件名必须为：

```text
{result_filename}
```

CSV 表头必须逐字等于：

```csv
{header}
```

每一列的含义：

- 任务ID：每一行都填 `{run_id}`。
- 章节号：每一行都填 `{section}`。
- 总序号：照抄论文清单中的总序号。
- 编号：照抄 RE 编号。
- ZoteroKey：逐字照抄输入。
- 关联类型：照抄输入中的“直接”或“间接”。
- 与子章节的关联性：说明该文献的研究成果如何支撑 `{section} {section_title}` 的核心论点；如不适合本节，说明原因。
- 可引用的关键论据或数据：提取最具体、最可引用的一两个事实、数据、机制、方法或结论；只能基于摘要和 Step06 分类信息，不得臆造。
- 建议使用方式：从“核心论据 / 机制证据 / 方法案例 / 背景铺垫 / 对比材料 / 可跳过”中选择一个或多个。
- 置信度：0-1 小数。
- 注意事项：写明摘要不足、跨章节争议、需人工读全文核对的数据等。

## 6. 执行规则

1. 必须输出全部 {len(papers)} 行，不得遗漏，不得合并。
2. 行顺序必须与论文清单一致。
3. 总序号、编号、ZoteroKey、关联类型必须逐字照抄。
4. 只基于本文件中的标题、摘要、Step06核心贡献与分类理由进行分析，不要联网补充事实。
5. 对直接相关文献，重点提炼可支撑本节核心论点的机制、方法、数据或结论。
6. 对间接相关文献，说明它适合作为背景、对比、机制旁证还是应在本节弱化。
7. 如果摘要信息不足，请在“注意事项”中写“建议人工读全文核对”，不要编造细节。
8. 不要输出 Markdown 表格；不要输出解释；不要在 CSV 前后添加说明。
9. 如果当前界面不能生成下载文件，请只输出一个完整 CSV 代码块。

## 7. 输出前自检

请在生成最终 CSV 前自行检查：是否正好 {len(papers)} 行；每行任务ID都是 `{run_id}`；每行章节号都是 `{section}`；RE编号和 ZoteroKey 逐字照抄；没有写正式正文；没有凭空添加摘要没有的信息；CSV 表头完全一致。

## 8. 论文清单

{papers_text}
""".strip()


def format_section_paper(p: dict[str, Any], idx: int, total: int) -> str:
    return f"""### 节内序号 {idx} / {total}｜总序号 {p.get('总序号', '')}｜{p.get('编号', '')}
- ZoteroKey: {p.get('ZoteroKey', '')}
- 关联类型: {p.get('关联类型', '')}
- 相关性等级: {p.get('相关性等级', '')}
- Step06最直接相关章节: {p.get('最直接相关章节', '')}
- Step06间接相关章节: {p.get('间接相关章节', '')}
- Step06核心贡献与应用点: {p.get('核心贡献与应用点', '')}
- Step06置信度: {p.get('Step06置信度', '')}
- Step06分类理由: {p.get('Step06分类理由', '')}
- 发表年份: {p.get('发表年份', '')}
- 作者: {p.get('作者', '')}
- 标题: {p.get('标题', '')}
- 期刊: {p.get('期刊', '')}
- DOI: {p.get('DOI', '')}
- 摘要: {p.get('摘要', '')}
"""


def build_section_readme(section: str, title: str, result_name: str, upload_name: str, zip_name: str, selected_count: int, candidate_count: int, omitted_count: int) -> str:
    return f"""# Step 07 / 章节材料包：{section} {title}

候选文献数：{candidate_count}
本次纳入 GPT Pro 分析：{selected_count}
因 max_papers 限制省略：{omitted_count}

## 推荐流程

1. 上传 `{upload_name}` 到 GPT Pro。
2. 粘贴 GUI 中“复制 GPT Pro 操作说明”的提示词。
3. GPT Pro 生成 `{result_name}`。
4. 下载后放入 `outputs/`。
5. 回到 ReviewFlow 执行“合并章节分析结果”和“校验章节分析结果”。

## 下一步

校验通过后，本章节的分析结果会作为 Step 08 “段落大纲与论点聚类”的输入。
"""


def _json_ready_paper(p: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in p.items() if not str(k).startswith("_")}


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""
