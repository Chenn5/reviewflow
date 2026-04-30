# Step 07 如何使用 Research MCP 做增强

07 的主流程不变：本地程序先根据 06 分类表生成单章节 GPT Pro 上传包。Research MCP 只作为“补充上下文”和“补充检索”能力。

## 场景 A：本地文献摘要不足

在 GPT Pro 中使用：

```text
请先基于我上传的 SECTION_2.1_UPLOAD_TO_GPT_PRO.md 完成分析。
如果某篇文献摘要不足，请通过 ReviewFlow Research MCP 调用 zotero_fetch，使用 ZoteroKey 获取该文献的 Zotero 笔记和 PDF 文本片段。不要自行联网猜测。
```

## 场景 B：章节支撑文献数量不足

先看 07 的 `section_materials_index.csv`。如果某个章节低于大纲要求，例如大纲写着“不低于 25 篇”，但 06 分类后只有 12 篇，可以让 GPT Pro 通过 MCP 补充候选：

```text
当前章节 3.2 的本地文献不足。请使用 ReviewFlow Research MCP 的 scopus_search 生成补充候选。检索目标是：
(all-solid-state batter* OR solid-state lithium batter*) AND interface AND (chemical stability OR interphase reaction OR degradation) AND (machine learning OR data-driven OR molecular dynamics)

请排除我已有 DOI 列表中的文献。输出补充候选表，列为：标题、年份、期刊、DOI、EID/PII、来源数据库、为什么适合该章节、建议加入方式。
```

## 场景 C：需要全文事实核查

对于 Elsevier / ScienceDirect 且机构有权限的 DOI：

```text
请调用 sciencedirect_fulltext_by_doi 获取全文 XML 文本片段，用于核对这篇文献是否真的支持当前论点。只根据返回文本作判断，不要凭常识扩展。
```

## 操作原则

```text
本地 Zotero 优先
摘要不足再读 PDF 片段
文献不足再查 Scopus / ScienceDirect
补充候选先人工确认
确认后再导入 Zotero 和 ReviewFlow 文献库
MCP 不直接写 Zotero
```

## 本地 CLI 补充检索

不通过 MCP，也可以直接在本地运行：

```bash
source "$HOME/.reviewflow/.env.local"
reviewflow-step07 supplement-candidates \
  --query 'TITLE-ABS-KEY("all-solid-state battery" AND interface AND "machine learning" AND (stability OR degradation))' \
  --existing-dois runs/section_materials/3.2/SECTION_3.2_selection.csv \
  --max-results 50 \
  --out runs/section_materials/3.2/supplement_candidates_elsevier.json
```

输出 JSON 中的 `candidates` 是补充候选，不会自动写入 Zotero。人工确认后，再导入 Zotero 和本地文献库。
