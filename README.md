# ReviewFlow AI Review Project

这是一个用于复刻“AI 辅助综述写作全流程”的工程项目骨架。

项目原则：**AI 步骤仍由 AI 完成，机械自动化步骤用本地代码替代，人工判断仍保留。**

项目初衷与长期边界见：`docs/project_vision.md`。后续开发以 `AI_review_workflow_guidance.md` 作为流程源文档；每实现一个新步骤，先回到该文件对应章节确认输入、输出、AI 职责、本地代码职责和人工复核点。

阶段四 UI 结构说明见：`docs/section_drafting_ui_optimization.md`。

当前已实现重点：

```text
Step 06 / section_classification
AI：GPT Pro / Deep Research 完成文献章节分类
Python：生成单次上传任务包、导入/合并/校验 AI 表格、同步 Zotero
Zotero Web API：默认写回 tags + notes；本地 JS / 插件保留为备用

Stage 4 / 章节初稿写作工作台
Python：按 section 生成本地 workspace、AI 总控/分步提示词、outputs/audit/Zotero 写回模板
AI：通过 MCP + Zotero 读取本节已有文献、补全文、必要时 Scopus 补文献，在当前 section 内完成 A 文献分析、B 段落大纲、C 逐段初稿
旧 Step 07 / section_material_pack 仍保留为无 MCP 场景兼容模式

Research Connectors / MCP
Zotero 7 Local API：查本地文献、笔记、PDF 文本片段
Scopus API：检索、补充候选文献、摘要元数据
ScienceDirect API：检索与有权限全文获取
MCP：让线上 GPT / 本地 Agent 查询 Zotero + Elsevier 数据源
```

## 1. 安装 Python 后端

```bash
cd reviewflow_ai_review_project
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

macOS 原生 GUI：

```bash
./scripts/run_macos_gui.sh
```

Python 浅色 GUI：

```bash
reviewflow-gui
```

## 2. Step 06：章节文献分类

生成 GPT Pro 单次上传任务包：

```bash
reviewflow-step06 make-promptpack \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --outdir runs/section_classification \
  --batch-size 50
```

GPT Pro 应输出 `STEP06_FULL_RESULT.csv`，放到：

```text
runs/section_classification/outputs/STEP06_FULL_RESULT.csv
```

合并与校验：

```bash
reviewflow-step06 merge-ai \
  --inputs runs/section_classification/outputs/STEP06_FULL_RESULT.csv \
  --out runs/section_classification/step06_ai_classification_merged.csv

reviewflow-step06 validate-ai \
  --ai-table runs/section_classification/step06_ai_classification_merged.csv \
  --outline inputs/outline.txt \
  --manifest runs/section_classification/step06_manifest.json
```

通过 Zotero Web API 写回标签和子笔记（默认推荐）：

```bash
cp configs/config.example.yaml config.yaml
export ZOTERO_LIBRARY_ID="YOUR_ZOTERO_USER_ID"
export ZOTERO_API_KEY="YOUR_ZOTERO_API_KEY"

reviewflow-step06 sync-zotero \
  --mode web-api \
  --config config.yaml \
  --ai-table runs/section_classification/step06_ai_classification_merged.csv \
  --out runs/section_classification/zotero_plan/zotero_web_api_sync_report.csv
```

若需要纯本地备用包，仍可生成 JSON + preview + report + JS apply script：

```bash
reviewflow-step06 sync-zotero \
  --mode local-api \
  --config config.yaml \
  --ai-table runs/section_classification/step06_ai_classification_merged.csv \
  --out runs/section_classification/zotero_plan/zotero_update_plan.json
```

## 3. Stage 4：章节初稿写作工作台

第四阶段已经从“上传一个章节材料包、下载一个 CSV”重构为 **section workspace + AI 指挥提示词 + MCP/Zotero 闭环 + 本地审计留痕**。

核心流程：

```text
Step 06 分类表 + 文献库 + outline
  → 生成 stage4_sections/x.x 工作区
  → 复制 02_ai_prompts/SECTION_x.x_AI_MASTER_PROMPT.md 给线上/线下 AI
  → 按远程 MCP / 本地 MCP / 本地目录 / 线上包路线之一执行
  → AI 在当前 section 内完成 A 文献分析、B 段落大纲、Step 8 证据闭环、Step 9 C 逐段初稿
  → AI 在工作过程中直接决定补文献 adopt/reject/defer
  → 被 AI 采用的补充文献通过 stage4_accept_supplement_for_draft 自动进入 Zotero 同步 queue
  → 如果 MCP 暴露了 stage4_* 文件工具，AI 可通过白名单工具写回 03_outputs/ 和 05_audit/
  → 如果选择本地目录执行，AI 只改真实 section workspace 的白名单文件并刷新进度
  → 如果没有 MCP/目录写权限，线上 AI 输出 package，由用户合并回 workspace
  → MCP 调用、证据缺口、补文献采用记录、全文请求、Zotero 同步账本保存到 05_audit/ 与 06_zotero_writeback/
  → 本地 watcher 自动同步 Zotero；刷新进度，继续下一个 section
```

为单个 section 生成章节初稿工作区：

```bash
reviewflow-step07 make-stage4-workspace \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --classification runs/section_classification/step06_ai_classification_merged.csv \
  --section 2.1 \
  --outdir runs/stage4_sections \
  --max-papers 120 \
  --writing-language English \
  --min-paragraph-refs 4 \
  --target-collection APRreview
```

为大纲中的所有 x.x section 生成工作区并刷新全文章节 index：

```bash
reviewflow-step07 make-stage4-workspace \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --classification runs/section_classification/step06_ai_classification_merged.csv \
  --section all \
  --outdir runs/stage4_sections
```

引言也作为 Stage4 的特殊 section 处理，不再另放到单独 Step 11。生成引言工作区后，线上打包前会准备 Scopus 顶刊综述、合并后的全量文献库、两篇范文引言和正文合并稿：

```bash
reviewflow-step07 make-stage4-introduction-workspace \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --section 1 \
  --outdir runs/stage4_sections \
  --target-collection APRreview

# 可选但推荐：复制 02_ai_prompts/SECTION_1_INTRO_REVIEW_QUEUE_MCP_PROMPT.md 给本地 AI，
# 让 AI 根据大纲/正文/MCP 试搜结果生成 Scopus query，并只写入文献同步队列/生成 plan。
reviewflow-step07 stage4-queue-introduction-reviews \
  --workspace runs/stage4_sections/1 \
  --query 'DOCTYPE(re) AND (...)' \
  --max-reviews 80

# watcher 自动同步队列后，再由按钮/CLI 完成引言材料文件准备。
reviewflow-step07 stage4-prepare-introduction \
  --workspace runs/stage4_sections/1 \
  --max-reviews 80

reviewflow-step07 stage4-make-online-pack \
  --workspace runs/stage4_sections/1 \
  --phase AB
```

引言线上输入包的主文献上下文是 `01_inputs/INTRO_combined_library_part_*.md`，每 100 篇左右一份，格式接近正文 `SECTION_*_mcp_seed_context.md`，包含正式 `RE***`、ZoteroKey、DOI、章节标签、摘要和 Step06/采用理由；`INTRO_combined_library.csv/jsonl` 只作为机器可读索引。旧项目文献只保留带 `#x.x` / `##x.x` 章节标签的相关条目，未打章节标签的 Zotero 条目不会进入引言线上材料。新综述会分配正式 `RE***`，生成 library-ops Zotero 同步计划，并写入 `06_zotero_writeback/`。若 app 中点击 `复制引言综述入队提示词`，本地 AI 会先生成/验证 Scopus 检索式，再调用 ReviewFlow MCP 执行 `stage4_queue_introduction_reviews`，只负责写入文献同步队列/生成 plan；Zotero 实际同步由 watcher 完成，`INTRO_combined_library*`、范文目录和正文合并稿仍由 app 的 `准备引言材料` 按钮完成。

结论与展望也作为 Stage4 的特殊 section 处理，推荐在正文 section 初稿和证据闭环基本完成后执行，这样后续全文级语言与逻辑精修可以一次性合并标题、引言、正文和结论。它不重新按章节筛核心证据文献，也不为了范文新增文献；默认从**现有 Zotero 文献库中的综述文献**收集候选，由 AI/MCP 选择两篇结论/展望范文综述，准备范文结尾结构，并在 Step 8 做“正文溯源闭环”：

```bash
reviewflow-step07 make-stage4-conclusion-workspace \
  --outline inputs/outline.txt \
  --section conclusion \
  --outdir runs/stage4_sections

reviewflow-step07 stage4-collect-conclusion-reviews \
  --workspace runs/stage4_sections/conclusion \
  --query 'your topic keywords'

reviewflow-step07 stage4-select-conclusion-exemplars \
  --workspace runs/stage4_sections/conclusion \
  --selections-json '[{"doi":"10.xxxx/example-a","reason":"summary-to-outlook structure","narrative_function":"closing synthesis"},{"doi":"10.xxxx/example-b","reason":"future perspectives section","narrative_function":"challenge-to-outlook transition"}]'

reviewflow-step07 stage4-prepare-conclusion \
  --workspace runs/stage4_sections/conclusion \
  --exemplar-dir inputs/conclusion_exemplars

reviewflow-step07 stage4-make-online-pack \
  --workspace runs/stage4_sections/conclusion \
  --phase AB
```

也可以在 app 中先点 `复制结论范文选择提示词`，让本地 AI 只从现有 Zotero review 候选中收集并筛选，调用 `stage4_collect_conclusion_reviews`，再调用 `stage4_select_conclusion_exemplars` 选择正好两篇范文来源。这个流程不会新建 Zotero ingest plan；选好后再点 `准备结论材料`，app 会尝试从现有 Zotero 全文/PDF 中抽取 `Conclusion`、`Conclusions and outlook`、`Summary and perspectives`、`Future perspectives` 等结尾章节。

结论线上输入包核心文件是 `01_inputs/CONCLUSION_merged_body_sections.md`、`01_inputs/CONCLUSION_body_source_index.csv/jsonl`、`01_inputs/CONCLUSION_review_library.csv/jsonl/md`、`01_inputs/CONCLUSION_EXEMPLAR_SELECTION.json` 和 `01_inputs/CONCLUSION_exemplar_conclusions/`。合并正文时优先使用每个 section 的 `10_factcheck_polish/03_outputs/revised_sections/section_polished.md`，其次使用事实核查稿，再退回 Stage4 初稿。结论 Step 8 不默认补文献；它要求每个总结句能回到正文，每个展望句能回到正文中的挑战、局限或未解问题。

全文级语言与逻辑精修建议在标题、引言、正文、结论都已有初稿后执行，并放在正式事实核查之前。该步骤会先合并完整英文 manuscript，再让线上 AI 只做行文与逻辑精修：段落是否顺、论证链是否断裂、前后是否重复或矛盾、句子是否通顺、术语是否一致、学术表达是否自然。它不做正式事实核查，不新增事实；任何可能改变科学含义或需要溯源确认的句子会进入 `meaning_change_risk_register.csv`，作为后续逐句 fact-check 的优先输入。

```bash
reviewflow-step10 make-language-logic-workspace \
  --stage4-root runs/stage4_sections \
  --title "Your manuscript title" \
  --target-journal "Energy Storage Materials"

reviewflow-step10 language-logic-make-online-pack \
  --stage4-root runs/stage4_sections \
  --title "Your manuscript title"

reviewflow-step10 language-logic-merge-online-output \
  --workspace runs/stage5_manuscript_language_logic \
  --input <online-returned.zip>

reviewflow-step10 language-logic-progress \
  --workspace runs/stage5_manuscript_language_logic

reviewflow-step10 make-factcheck-workspace \
  --language-workspace runs/stage5_manuscript_language_logic

reviewflow-step10 factcheck-merge-output \
  --workspace runs/stage5_manuscript_factcheck \
  --input <local-ai-returned.zip-or-folder>

reviewflow-step10 factcheck-progress \
  --workspace runs/stage5_manuscript_factcheck
```

主要输出：

```text
runs/stage5_manuscript_language_logic/
  01_inputs/merged_manuscript_raw.md
  01_inputs/manuscript_source_index.csv
  02_ai_prompts/MANUSCRIPT_LANGUAGE_LOGIC_POLISH_PROMPT.md
  03_outputs/manuscript_language_polished.md
  03_outputs/language_logic_revision_report.md
  05_audit/language_logic_issue_register.csv
  05_audit/meaning_change_risk_register.csv

runs/stage5_manuscript_factcheck/
  01_inputs/manuscript_language_polished.md
  01_inputs/sentence_inventory.csv
  02_ai_prompts/MANUSCRIPT_FACTCHECK_PROMPT.md
  03_outputs/factcheck_plan.csv
  03_outputs/sentence_evidence_audit.csv
  03_outputs/manuscript_factchecked.md
  03_outputs/FACTCHECK_SUMMARY.md
  05_audit/claim_issue_register.csv
  05_audit/fulltext_followup_register.csv
```

典型目录：

```text
runs/stage4_sections/2.1/
  00_overview/STAGE4_DASHBOARD.md
  01_inputs/SECTION_2.1_selection.csv
  01_inputs/SECTION_2.1_papers.jsonl
  01_inputs/SECTION_2.1_existing_dois.txt
  02_ai_prompts/SECTION_2.1_AI_MASTER_PROMPT.md
  02_ai_prompts/SECTION_2.1_07_SECTION_ANALYSIS_PROMPT.md
  02_ai_prompts/SECTION_2.1_08_PARAGRAPH_OUTLINE_PROMPT.md
  02_ai_prompts/SECTION_2.1_09_PARAGRAPH_WRITING_PROMPT_TEMPLATE.md
  02_ai_prompts/SECTION_2.1_MCP_ZOTERO_PROTOCOL.md
  02_ai_prompts/SECTION_2.1_LOCAL_MCP_EXECUTION_PROMPT.md
  02_ai_prompts/SECTION_2.1_LOCAL_DIRECTORY_EXECUTION_PROMPT.md
  02_ai_prompts/SECTION_2.1_STAGE4_COLLABORATION_SKILL.md
  03_outputs/07_section_literature_analysis.md
  03_outputs/08_paragraph_outline.md
  03_outputs/09_paragraphs/Pxx_TEMPLATE.md
  03_outputs/09_section_draft.md
  03_outputs/09_section_completion_report.md
  05_audit/evidence_gap_register.csv
  05_audit/supplement_candidate_register.csv
  05_audit/fulltext_request_register.csv
  06_zotero_writeback/zotero_stage4_writeback_plan_template.jsonl
  06_zotero_writeback/zotero_stage4_writeback_plan.jsonl
  04_versions/  # stage4_* 工具覆盖写入前的自动备份
  stage4_manifest.json
  stage4_progress.json
```

刷新单个 section 进度：

```bash
reviewflow-step07 stage4-progress --workspace runs/stage4_sections/2.1
```

刷新整篇文章进度 index：

```bash
reviewflow-step07 stage4-index \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --classification runs/section_classification/step06_ai_classification_merged.csv \
  --outdir runs/stage4_sections
```

输出：

```text
runs/stage4_sections/stage4_sections_index.csv
```

### 章节初稿写作中 AI 的行为边界

- 已有文献先通过 ZoteroKey 调用 `zotero_fetch`。
- 摘要/notes 不足时再调用 `zotero_fetch(include_pdf_text=true)` 或同等全文片段工具。
- 仍不足时调用 `propose_fulltext_fetch` 生成本地 queue plan，不能硬写具体事实。
- 某段文献不足时，先登记 evidence gap，再用 `scopus_search` / `find_supplemental_papers` 补候选。
- 接受补充文献时必须调用 `propose_ingest_candidate`，并沿用既有文献库标签规则：直接相关 / core 文献用 `#{section}`，间接相关 / context 文献用 `##{section}`；可额外准备 `AI补充`、`stage4:{section}` 标签和 `AI章节分类记录` note。不得把字面量 `#section`、`##section`、`stage4:section` 或裸章节号写入 Zotero。
- 如果 Research MCP 中有 Stage4 文件工具，AI 应使用 `stage4_read_context` 读取当前 section，再用 `stage4_write_output`、`stage4_write_paragraph`、`stage4_upsert_audit_row` / `stage4_append_audit_row`、`stage4_write_audit_markdown`、`stage4_append_zotero_writeback_plan` 写回 MCP 所绑定的 section 工作区。remote_mcp 不得在 AI 客户端写项目副本；local_mcp 仍走白名单工具；local_directory 只能改真实 workspace 白名单文件并刷新进度。
- Stage4 文件工具不允许任意路径读写，只能读写 `REVIEWFLOW_STAGE4_ROOT/<section>/` 里的白名单文件；覆盖写入前会自动备份到 `04_versions/`。
- 如果设置了 `REVIEWFLOW_STAGE4_WRITE_TOKEN`，远程 AI 调用写工具时必须传入 `auth_token`。
- 线上/本地协作时，Step 8 只做证据闭环（`[ONLINE_SUPP]`、Zotero、全文、标签和引用归一化），Step 9 才写 C 逐段初稿。
- ScienceDirect / Elsevier 全文必须优先走 MCP/API 或 fulltext queue；浏览器只作为明确失败后的 fallback。拿不到的全文要在 `fulltext_request_register.csv` 标为 `failed_needs_manual_supply` 并写人工补充方法。

### Stage4 MCP 文件写入工具

Research MCP 现在同时提供本地/远程 AI 可用的受限写入工具：

```text
stage4_list_sections
stage4_get_workspace
stage4_read_context
stage4_read_file
stage4_read_paragraph
stage4_write_output
stage4_write_paragraph
stage4_append_audit_row
stage4_upsert_audit_row
stage4_write_audit_markdown
stage4_append_action_log
stage4_append_zotero_writeback_plan
stage4_refresh_progress
```

默认根目录是：

```bash
export REVIEWFLOW_STAGE4_ROOT=runs/stage4_sections
```

公网 MCP 推荐设置一个写入 token：

```bash
export REVIEWFLOW_STAGE4_WRITE_TOKEN="自己生成的一串随机字符"
./scripts/run_reviewflow_research_public_sse.sh
```

如果设置了 token，把它告诉可信的远程 AI，让它在 `stage4_write_*` / `stage4_append_*` 调用里传 `auth_token`。

### 旧 Step 07 兼容模式

无 MCP 场景仍可生成旧材料包：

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

## 4. Zotero 同步架构

```text
Zotero 7 Local API      → 读取 / 测试 / 导出 / MCP 查询
Zotero Web API          → 默认轻量写回 tags + notes
ReviewFlow Zotero 插件  → 本地备用写回 tags + notes
54yyyu/zotero-mcp       → 可复用的 Zotero MCP 查询层
ReviewFlow Research MCP → Zotero + Scopus + ScienceDirect 统一只读研究网关
```

安装 Zotero 7 写回插件：

```bash
./scripts/build_reviewflow_zotero_connector.sh
```

然后在 Zotero 7 中安装：

```text
dist/reviewflow-zotero-connector.xpi
```

## 5. Research MCP：Zotero + Scopus + ScienceDirect

安装 MCP 依赖：

```bash
pip install -r requirements-mcp.txt
```

配置 Elsevier / Zotero：

```bash
mkdir -p "$HOME/.reviewflow"
cp configs/elsevier/elsevier.env.example "$HOME/.reviewflow/.env.local"
# 编辑 ~/.reviewflow/.env.local，填入 API key、insttoken、Zotero data dir
source "$HOME/.reviewflow/.env.local"
```

测试 Elsevier：

```bash
reviewflow-elsevier check-config
./scripts/test_elsevier_connectors.sh
```

启动 Research MCP：

```bash
./scripts/run_reviewflow_research_mcp.sh
```

公网临时暴露给线上 GPT：

```bash
./scripts/run_reviewflow_research_public_sse.sh
# 另开终端
./scripts/open_ngrok_tunnel.sh 8021
```

详细文档：

```text
docs/research_mcp_zotero_elsevier.md
docs/zotero_mcp_index_tools.md
docs/stage4_mcp_zotero_section_workflow.md
docs/stage4_mcp_file_write_tools.md
docs/fulltext_resolver_library_ops.md
docs/fulltext_browser_login_download.md
```

Zotero 精确标签/collection 统计现在不再使用 `zotero_search` 推断，而是使用本地 SQLite metadata index：

```text
zotero_rebuild_index      # 从 Zotero Web API 或 Local API 重建 runs/zotero_index.sqlite
zotero_index_status       # 查看索引状态
zotero_count_by_tag       # 精确统计 #2.1 / ##2.1 等标签文献数量
zotero_items_by_tag       # 按标签分页列出文献，返回 total / offset / has_more
zotero_tag_summary        # 标签统计总览
zotero_batch_fetch        # 多 Zotero key 批量获取详情，默认不读 PDF 正文
```

`zotero_search` 仍保留为关键词/全文式检索，但它可能混入 note、attachment、摘要和标签命中，不适合精确计数。

## 6. DOI 全文解析器 + 本地 library ops queue

```text
远程 AI / 本地 AI
  ↓ 通过 MCP 生成 proposal plan
runs/library_ops_queue/plans/*.json
  ↓
本地执行器 reviewflow-library-ops execute
  ↓
DOI resolver / browser session / Zotero local apply
```

创建 proposal plan：

```bash
reviewflow-library-ops propose-fulltext \
  --item-key ABCD1234 \
  --doi "10.1016/j.ensm.2024.103842" \
  --title "Probing degradation at solid-state battery interfaces using machine-learning interatomic potential" \
  --publisher-hint elsevier \
  --target-tags "#3.2,全文已补"
```

执行 queue：

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/fulltext_fetch_*.json \
  --auto-apply-zotero
```

批量执行 pending：

```bash
./scripts/run_reviewflow_library_ops_worker.sh
```

该脚本默认带 `--auto-apply-zotero`；如只想下载/生成 bundle 而不挂回 Zotero，可设置 `REVIEWFLOW_LIBRARY_OPS_AUTO_APPLY=0`。

如果已经下载出 `executions/<plan_id>/downloads/*.pdf`，但当时没有挂回 Zotero，可不重新下载，直接重放本地 apply bundle：

```bash
reviewflow-library-ops apply-execution --plan-id <plan_id>
```

常驻 watcher，供 Stage4 AI 采用补文献后自动同步 Zotero：

```bash
export REVIEWFLOW_TARGET_COLLECTION="APRreview"
./scripts/run_reviewflow_library_ops_watcher.sh
```

该脚本默认运行 `watch --auto-apply-zotero`，会处理当前 queue 中已有和新产生的 plan；AI 采用的补充文献会进入 `runs/library_ops_queue/plans/` 并由 watcher 自动入库、打标签、写 `AI章节分类记录`。如果只是想忽略历史测试 plan，可在启动前设置 `REVIEWFLOW_LIBRARY_OPS_IGNORE_EXISTING=1`。

### Stage4 证据队列状态

阶段四中，AI 负责在 A/B/C 工作过程中决定补文献是否采用。`proposed/pending` 只是候选或请求，不能作为正文证据；`adopted_by_ai/used_in_current_draft` 才表示本轮初稿已经采用。被 AI 采用的补充文献会通过 `stage4_accept_supplement_for_draft` 自动创建 library-ops queue，watcher 开启后会同步回 Zotero。刷新本节进度后，GUI 和 `00_overview/STAGE4_PROGRESS.md` 会显示证据缺口、补文献采用/同步、全文请求和 Zotero 同步队列摘要。详细规则见 `docs/stage4_evidence_queue_policy.md`。
