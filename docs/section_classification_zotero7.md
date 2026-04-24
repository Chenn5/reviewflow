# section_classification：Zotero 7 本地用户操作手册

本步骤分工：GPT Pro / Deep Research 完成章节分类判断；本地 Python 生成任务包、合并、校验、生成 Zotero 写回计划；Zotero 插件在本地 Zotero 7 中写回标签和笔记；人工复核低置信度、D 级和争议文献。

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
ai_classification_output_template.csv
step10_ai_classification_merged.csv
zotero_update_plan.json
zotero_update_plan_preview.html
zotero_update_plan_report.csv
```

## 命令

```bash
reviewflow-step10 make-promptpack --outline outline.txt --library library_tagged.xlsx --outdir runs/step10_gpt_pro --batch-size 50
reviewflow-step10 merge-ai --inputs runs/step10_gpt_pro/outputs/batch_*_result.csv --out runs/step10_gpt_pro/step10_ai_classification_merged.csv
reviewflow-step10 validate-ai --ai-table runs/step10_gpt_pro/step10_ai_classification_merged.csv --outline outline.txt
reviewflow-step10 test-local-zotero --out runs/step10_gpt_pro/zotero_local_api_status.json
reviewflow-step10 sync-zotero --mode local-plan --config config.yaml --ai-table runs/step10_gpt_pro/step10_ai_classification_merged.csv --out runs/step10_gpt_pro/zotero_update_plan.json
```

然后在 Zotero 7 插件中导入 `zotero_update_plan.json`。
