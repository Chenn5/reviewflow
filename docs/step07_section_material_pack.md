# Step 07：章节材料包生成（section_material_pack）

Step 07 接在 Step 06 之后使用。Step 06 已经让 GPT Pro 判断了每篇论文的“最直接相关章节 / 间接相关章节 / 核心贡献与应用点”，并把结果同步到 Zotero 标签体系。Step 07 不重新分类文献，而是为某一个目标子章节筛选出可写作材料，并生成 GPT Pro 单章节素材分析包。

## 本步边界

- GPT Pro 负责：逐篇分析这些文献如何支撑目标章节，提炼可引用论据、数据、机制或方法案例。
- 本地代码负责：读取 `step06_ai_classification_merged.csv` 和文献库表格，按章节筛选、排序、限量、生成上传包、合并并校验 GPT 输出。
- 人工负责：选择目标章节、是否纳入间接文献、max_papers；复核摘要不足或关键数据。

## 输入文件

```text
outline.txt / outline.md
library_tagged.xlsx / library_tagged.csv
step06_ai_classification_merged.csv
```

`step06_ai_classification_merged.csv` 来自 Step 06。文献库文件需要保留 `编号 / Key(ZoteroKey) / Title / Abstract Note` 等列。

## 生成章节材料包

示例：为 2.1 章节生成材料包。

```bash
reviewflow-step07 make-section-pack \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --classification runs/section_classification/step06_ai_classification_merged.csv \
  --section 2.1 \
  --outdir runs/section_materials \
  --max-papers 80 \
  --batch-size 50
```

只纳入 Step 06 判定为“最直接相关章节”的文献，不纳入“间接相关章节”：

```bash
--direct-only
```

一次为大纲中所有 x.x 子章节生成材料包：

```bash
reviewflow-step07 make-section-pack \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --classification runs/section_classification/step06_ai_classification_merged.csv \
  --section all \
  --outdir runs/section_materials
```

## 输出文件

以 2.1 为例，生成：

```text
runs/section_materials/2.1/
├── SECTION_2.1_UPLOAD_TO_GPT_PRO.md
├── SECTION_2.1_UPLOAD_TO_GPT_PRO.zip
├── SECTION_2.1_manifest.json
├── SECTION_2.1_selection.csv
├── SECTION_2.1_papers.jsonl
├── SECTION_2.1_analysis_template.csv
├── batches/
│   └── SECTION_2.1_B001_UPLOAD_TO_GPT_PRO.md
└── outputs/
```

根目录还会生成：

```text
runs/section_materials/section_materials_index.csv
```

## 给 GPT Pro 的操作

上传：

```text
SECTION_2.1_UPLOAD_TO_GPT_PRO.md
```

然后粘贴 GUI 中“复制 GPT Pro 操作说明”得到的提示词。GPT Pro 应生成：

```text
SECTION_2.1_ANALYSIS_RESULT.csv
```

下载后放到：

```text
runs/section_materials/2.1/outputs/
```

## 合并与校验

```bash
reviewflow-step07 merge-section-ai \
  --inputs runs/section_materials/2.1/outputs/SECTION_2.1_ANALYSIS_RESULT.csv \
  --out runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv

reviewflow-step07 validate-section-ai \
  --analysis-table runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv \
  --manifest runs/section_materials/2.1/SECTION_2.1_manifest.json
```

校验通过后，`SECTION_2.1_analysis_merged.csv` 就是 Step 08 “段落大纲与论点聚类”的输入。

## 为什么 Step 07 不直接生成段落大纲？

Step 07 的任务是“材料分析”，不是“论点聚类”。它把每篇文献可用于目标章节的证据提炼出来。下一步 Step 08 才会基于这些证据生成段落主题、核心主张和支撑材料列表。
