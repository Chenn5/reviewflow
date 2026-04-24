# Step 06 / section_classification：Zotero 7 本地用户操作手册

本步骤参考 `AI_review_workflow_guidance.md` 中的文献智能分类流程，并在 ReviewFlow 项目中整合为 Step 06 / section_classification。

本步骤分工：GPT Pro / Deep Research 完成章节分类判断；本地 Python 生成任务包、合并、校验、生成 Zotero 写回计划和本地 apply 脚本；Zotero 7 在本机写回标签和笔记；人工复核低置信度、D 级和争议文献。

## 输入文件

```text
outline.txt 或 outline.md
library_tagged.xlsx 或 library_tagged.csv
```

Excel / CSV 至少应包含：相关性等级、编号/number、Key/ZoteroKey、Title、Abstract Note。推荐包含 DOI、Publication Year、Author。

## 输出文件

```text
batches/batch_001_prompt.md
batches/batch_001_papers.jsonl
upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md
ai_classification_output_template.csv
step06_ai_classification_merged.csv
zotero_update_plan.json
zotero_update_plan_preview.html
zotero_update_plan_report.csv
zotero_update_plan_local_apply.js
```

## 命令

```bash
reviewflow-step06 make-promptpack --outline outline.txt --library library_tagged.xlsx --outdir runs/section_classification --batch-size 50
reviewflow-step06 merge-ai --inputs runs/section_classification/outputs/STEP06_FULL_RESULT.csv --out runs/section_classification/step06_ai_classification_merged.csv
reviewflow-step06 validate-ai --ai-table runs/section_classification/step06_ai_classification_merged.csv --outline outline.txt --manifest runs/section_classification/step06_manifest.json
reviewflow-step06 test-local-zotero --out runs/section_classification/zotero_local_api_status.json
reviewflow-step06 sync-zotero --mode local-api --config config.yaml --ai-table runs/section_classification/step06_ai_classification_merged.csv --out runs/section_classification/zotero_update_plan.json
```

然后打开预览 HTML 检查写回内容。在 Zotero 7 中进入 `Tools / 工具 → Developer → Run JavaScript`，运行生成的 `zotero_update_plan_local_apply.js`。ReviewFlow Zotero Connector 插件仍可作为备用入口导入 `zotero_update_plan.json`。
