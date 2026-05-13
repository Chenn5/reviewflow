from __future__ import annotations

import csv
import json
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any

from .common import clean_text, parse_outline, read_table

LIB_ALIASES = {
    "relevance": ["相关性等级", "相关度等级", "relevance", "level"],
    "number": ["number", "编号", "RE编号", "ref_id"],
    "key": ["Key", "ZoteroKey", "Zotero Key", "item_key", "zotero_item_key"],
    "year": ["Publication Year", "发表年份", "年份", "Year", "year"],
    "author": ["Author", "作者", "Authors", "authors"],
    "title": ["Title", "标题", "论文标题"],
    "journal": ["Publication Title", "期刊", "Journal", "journal"],
    "doi": ["DOI", "doi"],
    "abstract": ["Abstract Note", "摘要", "Abstract", "abstract"],
    "tags": ["Tags", "标签", "tags"],
    "direct_sections": ["最直接相关章节", "direct_sections", "direct section", "direct_sections_from_tags"],
    "indirect_sections": ["间接相关章节", "indirect_sections", "indirect section", "indirect_sections_from_tags"],
    "contribution": ["核心贡献与应用点", "contribution", "application point"],
    "classification_reason": ["分类理由", "Step06分类理由", "classification reason"],
}

FULL_RESULT_FILENAME = "STEP06_FULL_RESULT.csv"
FULL_UPLOAD_FILENAME = "STEP06_FULL_UPLOAD_TO_GPT_PRO.md"
FULL_UPLOAD_ZIP_FILENAME = "STEP06_FULL_UPLOAD_TO_GPT_PRO.zip"
MANIFEST_FILENAME = "step06_manifest.json"

OUTPUT_COLUMNS = [
    "任务ID",
    "总序号",
    "编号",
    "ZoteroKey",
    "Zotero快速定位标识",
    "最直接相关章节",
    "间接相关章节",
    "核心贡献与应用点",
    "置信度",
    "分类理由",
]

LEGACY_OUTPUT_COLUMNS = [
    "编号",
    "ZoteroKey",
    "Zotero快速定位标识",
    "最直接相关章节",
    "间接相关章节",
    "核心贡献与应用点",
    "置信度",
    "分类理由",
]


def _find_col(columns: list[str], aliases: list[str]) -> str | None:
    lower = {str(c).strip().lower(): c for c in columns}
    for a in aliases:
        hit = lower.get(str(a).strip().lower())
        if hit is not None:
            return hit
    return None


def normalize_library(library_path: str | Path, sheet: str | int | None = None) -> list[dict[str, Any]]:
    df = read_table(library_path, sheet=sheet)
    columns = list(df.columns)
    col = {k: _find_col(columns, v) for k, v in LIB_ALIASES.items()}
    if not col.get("title") or not col.get("abstract"):
        raise ValueError(f"Library must contain title and abstract columns. Columns={columns}")
    papers: list[dict[str, Any]] = []
    for i, row in df.iterrows():
        number_value = row.get(col.get("number") or "", "") if col.get("number") else i + 1
        try:
            number = int(float(str(number_value)))
        except Exception:
            number = i + 1
        title = clean_text(row.get(col["title"], ""))
        abstract = clean_text(row.get(col["abstract"], ""))
        if not title and not abstract:
            continue
        papers.append(
            {
                "总序号": len(papers) + 1,
                "编号": f"RE{number:03d}",
                "原始number": number,
                "ZoteroKey": clean_text(row.get(col.get("key") or "", "")) if col.get("key") else "",
                "相关性等级": clean_text(row.get(col.get("relevance") or "", "")) if col.get("relevance") else "",
                "发表年份": clean_text(row.get(col.get("year") or "", "")) if col.get("year") else "",
                "作者": clean_text(row.get(col.get("author") or "", "")) if col.get("author") else "",
                "标题": title,
                "期刊": clean_text(row.get(col.get("journal") or "", "")) if col.get("journal") else "",
                "DOI": clean_text(row.get(col.get("doi") or "", "")) if col.get("doi") else "",
                "摘要": abstract,
                "Tags": clean_text(row.get(col.get("tags") or "", "")) if col.get("tags") else "",
                "最直接相关章节": clean_text(row.get(col.get("direct_sections") or "", "")) if col.get("direct_sections") else "",
                "间接相关章节": clean_text(row.get(col.get("indirect_sections") or "", "")) if col.get("indirect_sections") else "",
                "核心贡献与应用点": clean_text(row.get(col.get("contribution") or "", "")) if col.get("contribution") else "",
                "Step06分类理由": clean_text(row.get(col.get("classification_reason") or "", "")) if col.get("classification_reason") else "",
            }
        )
    return papers


def make_promptpack(
    outline_path: str | Path,
    library_path: str | Path,
    outdir: str | Path,
    sheet: str | int | None = None,
    batch_size: int = 50,
    topic: str | None = None,
    *,
    single_upload: bool = True,
    fallback_batches: bool = True,
) -> Path:
    out = Path(outdir)
    (out / "upload_to_gpt").mkdir(parents=True, exist_ok=True)
    (out / "outputs").mkdir(exist_ok=True)
    if fallback_batches:
        (out / "batches").mkdir(exist_ok=True)

    outline_text = Path(outline_path).read_text(encoding="utf-8")
    sections = parse_outline(outline_path)
    papers = normalize_library(library_path, sheet=sheet)
    topic_text = topic or _first_nonempty_line(outline_text) or "未指定综述题目"
    run_id = f"STEP06_FULL_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    (out / "outline.md").write_text(outline_text, encoding="utf-8")
    with (out / "all_papers_for_gpt_pro.jsonl").open("w", encoding="utf-8") as f:
        for p in papers:
            f.write(json.dumps(p, ensure_ascii=False) + "\n")
    with (out / "ai_classification_output_template.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(OUTPUT_COLUMNS)

    manifest = {
        "workflow_step": "06_section_classification",
        "mode": "single_upload_plus_batch_fallback" if fallback_batches else "single_upload",
        "run_id": run_id,
        "topic": topic_text,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "outline_file": str(out / "outline.md"),
        "library_file": str(library_path),
        "expected_rows": len(papers),
        "expected_result_file": FULL_RESULT_FILENAME,
        "output_columns": OUTPUT_COLUMNS,
        "allowed_sections": sections,
        "expected_refs": [p["编号"] for p in papers],
        "expected_zotero_keys": {p["编号"]: p.get("ZoteroKey", "") for p in papers},
    }
    (out / MANIFEST_FILENAME).write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    if single_upload:
        full_prompt = build_full_upload_prompt(run_id, topic_text, outline_text, sections, papers)
        full_path = out / "upload_to_gpt" / FULL_UPLOAD_FILENAME
        full_path.write_text(full_prompt, encoding="utf-8")
        zip_path = out / "upload_to_gpt" / FULL_UPLOAD_ZIP_FILENAME
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.write(full_path, arcname=FULL_UPLOAD_FILENAME)
            zf.write(out / "ai_classification_output_template.csv", arcname="ai_classification_output_template.csv")
            zf.write(out / MANIFEST_FILENAME, arcname=MANIFEST_FILENAME)

    if fallback_batches:
        header = build_prompt_header(topic_text, outline_text, sections)
        for batch_id, start in enumerate(range(0, len(papers), batch_size), start=1):
            batch = papers[start : start + batch_size]
            prompt = header + "\n\n## 本批论文清单\n\n" + "\n".join(format_paper(p) for p in batch)
            (out / "batches" / f"batch_{batch_id:03d}_prompt.md").write_text(prompt, encoding="utf-8")
            with (out / "batches" / f"batch_{batch_id:03d}_papers.jsonl").open("w", encoding="utf-8") as f:
                for p in batch:
                    f.write(json.dumps(p, ensure_ascii=False) + "\n")

    batch_count = (len(papers) + batch_size - 1) // batch_size
    readme = f"""# Step 06 / Section Classification GPT Pro 任务包

文献数：{len(papers)}
章节数：{len(sections)}
单次上传任务ID：{run_id}
备用批次数：{batch_count}

## 推荐方式：单次上传、单次下载

1. 在 ChatGPT Pro / GPT Pro 中新建一个对话。
2. 只上传一个文件：`upload_to_gpt/{FULL_UPLOAD_FILENAME}`。
   - 如果你的 GPT Pro 环境更适合 zip，也可以上传：`upload_to_gpt/{FULL_UPLOAD_ZIP_FILENAME}`。
3. 点击 GUI 中“复制 GPT Pro 操作说明”，把复制出的提示词发送给 GPT Pro。
4. GPT Pro 应生成一个下载文件：`{FULL_RESULT_FILENAME}`。
5. 将下载的 `{FULL_RESULT_FILENAME}` 放入：`outputs/`。
6. 回到 ReviewFlow，执行“合并 AI 输出”和“校验合并表”。

## 备用方式：分批上传

如果 GPT Pro 提示文件过大、输出中断或无法一次生成 CSV，再使用 `batches/batch_001_prompt.md` 等分批处理。

## 边界

GPT Pro 负责：章节分类判断、间接章节判断、核心贡献提炼。
本地程序负责：任务包生成、输出合并、格式校验、Zotero 写回计划。
Zotero 插件负责：在本地 Zotero 7 写入标签与笔记。
"""
    (out / "README.md").write_text(readme, encoding="utf-8")
    return out


def build_full_upload_prompt(run_id: str, topic: str, outline_text: str, sections: dict[str, str], papers: list[dict[str, Any]]) -> str:
    section_text = "\n".join(f"- {k}: {v}" for k, v in sections.items())
    header = ",".join(OUTPUT_COLUMNS)
    paper_text = "\n".join(format_full_paper(p, expected_total=len(papers)) for p in papers)
    return f"""# ReviewFlow Step 06：GPT Pro 单次上传文献智能分类任务包

## 0. 你必须先读的任务声明

你正在执行 AI 综述写作项目中的 **Step 06 / section_classification / 文献智能分类**。

**任务ID：{run_id}**  
**预期论文总数：{len(papers)}**  
**预期结果文件名：{FULL_RESULT_FILENAME}**

本文件已经包含本任务所需的全部材料：论文题目、完整大纲、允许章节号、全部论文清单。你不需要读取用户本地路径，也不要要求用户再上传其他文件。

重要边界：

- 你负责：根据标题、摘要和相关性等级，判断每篇文献的最直接相关章节、间接相关章节、核心贡献与应用点。
- 你不负责：写入 Zotero、生成 Zotero 标签、改动本地文件。
- 不要联网补充论文事实，不要基于你记忆中的论文内容扩写；分类判断以本文件中的标题和摘要为主。
- 对摘要信息不足或跨章节争议较大的文献，应降低置信度，而不是臆测。

## 1. 用户操作方式

用户希望只上传一次、下载一次。请你完成全部 {len(papers)} 篇文献后，生成一个可下载 CSV 文件，文件名必须为：

```text
{FULL_RESULT_FILENAME}
```

如果当前界面无法创建下载文件，则退而求其次：只输出一个完整 CSV 代码块，不要输出任何解释文字。

## 2. 综述题目

{topic}

## 3. 可用章节号，只能从以下章节中选择

{section_text}

## 4. 完整大纲

{outline_text}

## 5. 输出 CSV 格式，必须完全一致

CSV 表头必须逐字等于：

```csv
{header}
```

每一列的含义：

- 任务ID：每一行都填 `{run_id}`。
- 总序号：照抄论文清单中的总序号。
- 编号：照抄 RE 编号，例如 RE001。
- ZoteroKey：逐字照抄输入，不得修改、不得为空替换。
- Zotero快速定位标识：格式为“标题前2个英文词 + 第一作者姓氏 + 年份”；如果标题或作者缺失，基于已有信息生成。
- 最直接相关章节：只能填一个 x.x 章节号；如果 D 级或无关，填“无”。
- 间接相关章节：可填“无”、一个 x.x 章节号，或多个章节号；多个用中文分号“；”分隔。
- 核心贡献与应用点：一句话说明该论文如何用于最直接相关章节写作；无关文献写“无直接应用”。
- 置信度：0-1 小数，例如 0.92、0.71、0.55。
- 分类理由：简洁说明标题/摘要中的哪些线索支持该分类。

## 6. 分类规则

1. 必须输出全部 {len(papers)} 行，不得遗漏，不得合并。
2. 行顺序必须与下方论文清单完全一致。
3. 编号、总序号、ZoteroKey 必须逐字照抄输入。
4. 判断依据主要是标题和摘要，不要臆测摘要没有的信息。
5. 最直接相关章节必须精确到 x.x 子章节，且只能从“可用章节号”中选择。
6. 间接相关章节可以用于跨章节材料；没有则填“无”。
7. 相关性等级为 D 或明显无关的文献，最直接相关章节和间接相关章节都填“无”。
8. 低置信度不等于无关。若文献可能相关但摘要不足，保留最可能章节并给 0.50-0.65 的置信度。
9. 不要输出 Markdown 表格；不要输出解释；不要在 CSV 前后添加说明文字。
10. 若生成下载文件，请在最终回复中只提供下载链接和一句“已生成 {FULL_RESULT_FILENAME}”。

## 7. 输出前强制自检

在生成最终 CSV 文件前，请自行检查：

- 行数是否正好为 {len(papers)} 行，不含表头。
- 每一行任务ID是否都是 `{run_id}`。
- 总序号是否从 1 到 {len(papers)}，且没有缺失。
- RE 编号是否与论文清单完全一致。
- ZoteroKey 是否逐字照抄，没有被改写、截断或移动。
- 最直接相关章节和间接相关章节是否只使用允许章节号或“无”。
- D 级或明显无关文献是否填“无”。
- CSV 表头是否完全一致。

## 8. 全部论文清单

{paper_text}
""".strip()


def build_prompt_header(topic: str, outline_text: str, sections: dict[str, str]) -> str:
    section_text = "\n".join(f"{k} {v}" for k, v in sections.items())
    return f"""# GPT Pro 文献智能分类任务（备用分批模式）

你正在执行 AI 综述项目中的“文献智能分类到具体章节”。

重要边界：你只负责分类判断和核心贡献提炼，不要尝试写入 Zotero；本地程序会根据你输出的表格同步 Zotero 标签和笔记。

## 综述题目

{topic}

## 可用章节号

{section_text}

## 完整大纲

{outline_text}

## 输出格式

请严格输出 CSV 代码块，不要输出解释，不要输出 Markdown 表格。CSV 首行必须是：

编号,ZoteroKey,Zotero快速定位标识,最直接相关章节,间接相关章节,核心贡献与应用点,置信度,分类理由

## 分类规则

1. 每篇文献必须输出一行，不得遗漏，不得合并。
2. 行顺序必须与输入论文清单顺序完全一致。
3. “编号”和“ZoteroKey”必须逐字照抄输入。
4. 判断依据主要是标题和摘要。
5. “最直接相关章节”必须精确到 x.x 子章节，只能从“可用章节号”里选。
6. “间接相关章节”可以填 0 个、1 个或多个 x.x 子章节；多个章节用中文分号“；”分隔；没有则填“无”。
7. 相关性等级为 D 或明显无关的文献，最直接相关章节和间接相关章节都填“无”。
8. “核心贡献与应用点”必须说明该论文如何用于最直接相关章节写作，不要只复述摘要。
9. “置信度”用 0-1 小数；低于 0.65 表示后续需要人工复核。
10. 分类理由要简洁，说明标题/摘要中的哪些线索支持该分类。
11. 不要臆测摘要中没有的信息。
""".strip()


def format_full_paper(p: dict[str, Any], expected_total: int) -> str:
    return f"""### 总序号 {p['总序号']} / {expected_total}｜{p['编号']}
- ZoteroKey: {p['ZoteroKey']}
- 相关性等级: {p['相关性等级']}
- 发表年份: {p['发表年份']}
- 作者: {p['作者']}
- 标题: {p['标题']}
- 期刊: {p['期刊']}
- DOI: {p['DOI']}
- 摘要: {p['摘要']}
"""


def format_paper(p: dict[str, Any]) -> str:
    return f"""### {p['编号']}
- ZoteroKey: {p['ZoteroKey']}
- 相关性等级: {p['相关性等级']}
- 发表年份: {p['发表年份']}
- 作者: {p['作者']}
- 标题: {p['标题']}
- 期刊: {p['期刊']}
- DOI: {p['DOI']}
- 摘要: {p['摘要']}
"""


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        if line.strip():
            return line.strip()
    return ""
