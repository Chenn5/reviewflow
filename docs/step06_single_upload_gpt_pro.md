# Step 06 单次上传 / 单次下载模式

本模式参考 `AI_review_workflow_guidance.md` 中的文献智能分类流程，并在 ReviewFlow 项目中整合为 Step 06 / section_classification。

本模式用于线上 GPT Pro：用户不需要让 GPT 读取本地路径，也不需要分批手动上传多个文件。

## 文件流

```text
outline.txt + library_tagged.xlsx
        ↓
ReviewFlow make-promptpack
        ↓
upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md
        ↓
用户上传给 GPT Pro，并粘贴 GUI 复制的操作说明
        ↓
GPT Pro 生成 STEP06_FULL_RESULT.csv
        ↓
用户把 CSV 放入 outputs/
        ↓
ReviewFlow merge-ai + validate-ai
        ↓
zotero_plan/zotero_update_plan.json
        ↓
Zotero 7 Local JavaScript API 本地写回
```

## 生成任务包

```bash
reviewflow-step06 make-promptpack \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --outdir runs/section_classification \
  --batch-size 50
```

优先上传：

```text
runs/section_classification/upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md
```

备用上传：

```text
runs/section_classification/upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.zip
```

## GUI 中复制的 GPT Pro 操作说明

GUI 的“复制 GPT Pro 操作说明”已经改成单次上传模式。核心要求是：

```text
请读取我刚上传的 STEP06_FULL_UPLOAD_TO_GPT_PRO.md，完成全部论文分类。
请生成一个可下载 CSV 文件，文件名必须为 STEP06_FULL_RESULT.csv。
不要联网补充事实。
不要要求读取本地路径。
不要漏行、不要改动 ZoteroKey、不要使用大纲之外的章节号。
```

## 下载结果

GPT Pro 生成后，把文件保存到：

```text
runs/section_classification/outputs/STEP06_FULL_RESULT.csv
```

## 合并与校验

```bash
reviewflow-step06 merge-ai \
  --inputs runs/section_classification/outputs/STEP06_FULL_RESULT.csv \
  --out runs/section_classification/step06_ai_classification_merged.csv

reviewflow-step06 validate-ai \
  --ai-table runs/section_classification/step06_ai_classification_merged.csv \
  --outline inputs/outline.txt \
  --manifest runs/section_classification/step06_manifest.json
```

`step06_manifest.json` 会检查：

- 预期行数是否一致；
- RE 编号是否缺失或多出；
- ZoteroKey 是否被 GPT Pro 改坏；
- 任务ID 是否一致；
- 章节号是否来自大纲。

## 生成 Zotero 写回计划

```bash
reviewflow-step06 sync-zotero \
  --mode local-api \
  --ai-table runs/section_classification/step06_ai_classification_merged.csv \
  --out runs/section_classification/zotero_plan/zotero_update_plan.json
```

然后在 Zotero 7 中：

```text
Tools / 工具 → Developer → Run JavaScript
```

运行生成的本地 apply 脚本：

```text
runs/section_classification/zotero_plan/zotero_update_plan_local_apply.js
```

ReviewFlow Zotero Connector 插件仍可作为备用入口导入 `zotero_update_plan.json`。

## 失败兜底

如果 GPT Pro 无法一次处理完整上传文件，仍可使用自动生成的备用分批文件：

```text
batches/batch_001_prompt.md
batches/batch_002_prompt.md
...
```

这时结果保存为：

```text
outputs/batch_001_result.csv
outputs/batch_002_result.csv
...
```
