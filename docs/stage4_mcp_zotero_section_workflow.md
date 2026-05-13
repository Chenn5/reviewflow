# Stage 4：MCP + Zotero section 初稿工作台

本文件对应 `AI_review_workflow_guidance.md` 中第四阶段的“正文分章节写作”。UI 上不再把 07/08/09 拆成左侧三个步骤，而是在一个“章节初稿写作”工作台里，先选择具体 section，再完成三个本节内部子阶段：

- A 文献分析（兼容输出文件名 07）。
- B 段落大纲与论点聚类（兼容输出文件名 08）。
- C 逐段写作并合并 section 初稿（兼容输出文件名 09）。

本次重构后的核心目标不是让用户反复上传/下载材料，而是把 AI 指挥、MCP/Zotero 调用和本地审计文件放进同一个 section workspace。

## 0. 远程 MCP / 本地 MCP / 本地目录 / 线上包四轨补充

Stage4 现在支持四条可互换路线，最终都落到同一个 section workspace：

```text
remote_mcp：AI 通过远端 ReviewFlow MCP 的 stage4_* 工具写回远端项目 root。
local_mcp：AI 与 MCP/项目 root/Zotero 在同一台 Mac，仍通过 stage4_* 白名单工具写回。
local_directory：AI 直接读写真实 section workspace，只能改白名单文件，写完用 reviewflow-step07 stage4-progress 刷新。
online_roundtrip：线上 AI 无 MCP/目录写权限，只生成 output package，下载后由本地 UI 合并。
```

若线上 AI 不能可靠调用 MCP，则使用 section 级线上输入包/输出包往返：UI 生成 `07_online_roundtrip/*.zip`，线上 AI 主要完成 A/B 和 C0 待办，下载后合并回同一个 section workspace；本地 AI/MCP 或本地目录执行再完成全文、补文献入 Zotero、`[ONLINE_SUPP]` 归一化和 C 最终逐段初稿。详见 `docs/stage4_online_offline_roundtrip.md`。

引言写作也属于 Stage4，只是一个特殊 section。它在生成线上输入包前多一个准备动作：通过 Scopus/Elsevier 检索指定顶刊综述（默认上限 80，硬上限 100），为新增或复用综述分配全局 `RE***`，生成 library-ops Zotero 同步计划，然后把**带 `#x.x` / `##x.x` 章节标签的项目文献 + 顶刊综述条目**去重合并为 `01_inputs/INTRO_combined_library.csv/jsonl/md`，并额外生成 `INTRO_combined_library_part_*.md` 分批上下文文件（约 100 篇/文件，包含摘要和章节标签）。线上 AI 的引言文献匹配必须以这些分批上下文为主清单；`INTRO_review_library.*` 只是新增综述审计视图。准备动作还会抽取两篇最相关综述的引言范文（抽取失败则登记本地 TODO）并把所有已完成正文 section 合并为 `INTRO_merged_body_sections.md`。

推荐让本地 AI 介入检索和入队决策：引言工作区会生成 `02_ai_prompts/SECTION_1_INTRO_REVIEW_QUEUE_MCP_PROMPT.md`，app 中对应按钮是 `复制引言综述入队提示词`。AI 读取大纲、已有文献和正文合并稿后，生成 `FINAL_SCOPUS_QUERY`，然后调用 `stage4_queue_introduction_reviews` 执行 Scopus 检索、RE 分配和 library-ops plan 生成。AI 不执行 Zotero apply，不直接同步 Zotero；watcher 负责自动同步队列。后续 `INTRO_combined_library.*`、范文引言和正文合并稿仍由 app 的 `准备引言材料` 按钮完成。若 MCP 不可用，AI 只输出 query；用户再把 query 填入 app 的 `引言 Scopus 检索式，可留空` 并点击 `准备引言材料`。

```bash
reviewflow-step07 make-stage4-introduction-workspace \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --section 1 \
  --outdir runs/stage4_sections

reviewflow-step07 stage4-prepare-introduction \
  --workspace runs/stage4_sections/1 \
  --max-reviews 80
```


## 本次优化后的强制边界

### 1. 执行路线写入边界

默认仍可使用远端 MCP 主线，但提示词必须先判断执行路线：

```text
remote_mcp：只能通过远端 MCP 的 stage4_* 工具写入 REVIEWFLOW_STAGE4_ROOT/<section>/。
local_mcp：仍通过本地 MCP 的 stage4_* 工具写入 REVIEWFLOW_STAGE4_ROOT/<section>/。
local_directory：只能直接写真实 section workspace 的白名单文件，并运行 stage4-progress 刷新。
online_roundtrip：只能生成可下载 output package，不能声称已写入项目 root。
```

这样可以避免“AI 在自己机器上写了一份看似正确但 UI 无法读取的副本”。

### 2. Step 8 / Step 9 边界

```text
Step 8 = 本地证据闭环，不写正式 C 正文。
Step 9 = 正式 C 逐段初稿写作。
```

Step 8 只做这些事：

```text
处理 [ONLINE_SUPP]
补文献入 Zotero / 查重 / rejected / deferred
下载或读取需要的 PDF/全文
按既有文献库规则补 `#{section}`（直接相关 / core）或 `##{section}`（间接相关 / context），并可补 `stage4:{section}`、`AI补充`、`AI章节分类记录` 等流程标签和 note。不得写入字面量 `#section`、`##section`、`stage4:section` 或裸章节号。
把线上引用候选归一化为可写作状态
更新 evidence_gap / supplement / fulltext / online_todo registers
写 STEP8_EVIDENCE_RESOLUTION_REPORT.md
刷新本节进度
```

Step 8 不应写 `09_paragraphs/Pxx.md`、`09_section_draft.md` 或正式 C 段落。只有 Step 8 报告显示关键全文、补文献和引用状态已经处理，Step 9 才开始写逐段初稿。

### 3. ScienceDirect / Elsevier 全文路由

对 ScienceDirect / Elsevier 文献，全文获取顺序固定为：

```text
Zotero 已有附件
→ MCP/API：sciencedirect_fulltext_by_doi 或 fulltext queue / resolver direct candidate
→ browser / institutional login fallback
→ failed_needs_manual_supply
```

不允许把浏览器作为 ScienceDirect 默认首选路径。若 MCP/API 失败，必须在 `fulltext_request_register.csv` 写清：

```text
route_policy
failure_reason
manual_supply_instruction
```

### 4. 人工补全文显示

Step 8 应尽量把 Step 9 所需全文都下载或读完。拿不到的全文必须登记为：

```text
status=failed_needs_manual_supply
```

并写明人工补充方法。刷新本节进度后，UI / `STAGE4_PROGRESS.md` / `STAGE4_DASHBOARD.md` 会显示全文阻塞项。人工补充时，应把 PDF 加入当前项目 Zotero 条目，或放入当前 MCP/本地目录可读的附件/全文位置；然后让本地 AI 重新读 PDF text，调用 `stage4_mark_fulltext_used` 或写入等价已读状态，再刷新进度。


## 1. 工作区结构

生成命令：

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

生成目录示例：

```text
runs/stage4_sections/2.1/
  00_overview/STAGE4_DASHBOARD.md
  00_overview/STAGE4_PROGRESS.md
  01_inputs/SECTION_2.1_selection.csv
  01_inputs/SECTION_2.1_papers.jsonl
  01_inputs/SECTION_2.1_existing_dois.txt
  01_inputs/SECTION_2.1_outline_context.md
  01_inputs/SECTION_2.1_mcp_seed_context.md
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
  05_audit/AI_ACTION_LOG.md
  05_audit/mcp_call_log.csv
  05_audit/evidence_gap_register.csv
  05_audit/supplement_candidate_register.csv
  05_audit/fulltext_request_register.csv
  05_audit/human_review_checklist.md
  06_zotero_writeback/zotero_stage4_writeback_plan_template.jsonl
  06_zotero_writeback/zotero_stage4_writeback_plan.jsonl
  04_versions/
  stage4_manifest.json
  stage4_progress.json
```

## 2. 给 AI 的执行协议

实际运行时优先复制 `02_ai_prompts/SECTION_x.x_AI_MASTER_PROMPT.md`。这个总控提示词已经包含完整大纲、当前 section、Step 06 seed 文献、MCP/Zotero 工具协议和输出格式。

AI 的行为边界：

1. 先调用 `status`，再调用 `stage4_read_context(section="x.x")` 读取本节 workspace、seed context、已有输出和进度。
2. 已有文献先通过 ZoteroKey 调用 `zotero_fetch`。
3. 摘要/notes 不足时再调用 `zotero_fetch(include_pdf_text=true)`。
4. 仍不足时调用 `propose_fulltext_fetch` 生成本地 queue plan，不能硬写具体事实。
5. 某段文献不足时，先登记 evidence gap，再用 `scopus_search` / `find_supplemental_papers` 补候选。
6. 接受补充文献时必须调用 `propose_ingest_candidate`，并沿用既有文献库标签规则：直接相关 / core 文献用 `#{section}`，间接相关 / context 文献用 `##{section}`；可额外准备 `AI补充`、`stage4:{section}` 标签和 `AI章节分类记录` note。不得把字面量 `#section`、`##section`、`stage4:section` 或裸章节号写入 Zotero。
7. 如果 MCP 提供 `stage4_*` 文件工具，必须用 `stage4_write_output`、`stage4_write_paragraph`、`stage4_upsert_audit_row` / `stage4_append_audit_row`、`stage4_write_audit_markdown`、`stage4_append_zotero_writeback_plan` 写回 MCP 所绑定的 section 工作区；remote_mcp 不得在 AI 客户端写项目副本，local_mcp 仍走白名单工具。
8. 如果明确选择 local_directory 路线，才直接写真实 section workspace 的白名单文件，并用 `reviewflow-step07 stage4-progress --workspace <workspace>` 刷新。
9. 如果没有 `stage4_*` 文件工具，也不能访问真实 workspace，才把完整 Markdown 输出给用户手动保存或走线上往返包。

详见：`docs/stage4_mcp_file_write_tools.md`。

## 3. 当前 section 内部 A/B/C 子阶段的本地留痕

### A 文献分析（兼容文件名 07）

保存到：

```text
03_outputs/07_section_literature_analysis.md
```

有 Stage4 MCP 文件工具时，AI 应调用：

```text
stage4_write_output(section="2.1", output_key="A_literature_analysis", content=...)
stage4_refresh_progress(section="2.1")
```

必须包含：

- 当前 section 的核心论点理解。
- seed 文献逐篇判断。
- 可用证据、机制、数据、限制。
- 摘要足够 / 需 PDF 片段 / 需全文补充 / 不适合本节。
- 初始证据簇。

### B 段落大纲（兼容文件名 08）

保存到：

```text
03_outputs/08_paragraph_outline.md
05_audit/evidence_gap_register.csv
```

有 Stage4 MCP 文件工具时，AI 应调用：

```text
stage4_write_output(section="2.1", output_key="B_paragraph_outline", content=...)
stage4_append_audit_row(section="2.1", audit_key="evidence_gap_register", row_json=...)
```

每段至少记录：

- paragraph_id。
- 段落标题。
- 核心主张。
- 支撑 RE 编号 / ZoteroKey / SUPP DOI。
- 证据充分性判断。
- 需要补文献或补全文的 plan_id。

### C 逐段写作与 section 初稿（兼容文件名 09）

保存到：

```text
03_outputs/09_paragraphs/Pxx.md
03_outputs/09_section_draft.md
03_outputs/09_section_completion_report.md
```

有 Stage4 MCP 文件工具时，AI 应调用：

```text
stage4_write_paragraph(section="2.1", paragraph_id="P01", content=...)
stage4_write_output(section="2.1", output_key="C_section_draft", content=...)
stage4_write_output(section="2.1", output_key="C_completion_report", content=...)
stage4_refresh_progress(section="2.1")
```

每段写作前先检查支撑文献是否足够。若不足，AI 应先补检索或补全文，不应直接写作。

## 4. 整篇文章进度

工作区根目录会生成：

```text
runs/stage4_sections/stage4_sections_index.csv
```

也可以手动刷新：

```bash
reviewflow-step07 stage4-index \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --classification runs/section_classification/step06_ai_classification_merged.csv \
  --outdir runs/stage4_sections
```

这个 CSV 能在 UI 或 Excel 中看到每个 section 的候选文献数、工作区位置、A/B/C 当前状态。

## 5. GUI 使用方式

### Python Tk GUI

打开 `07-09 章节初稿写作 section_drafting`：

1. `1 选择章节/生成工作区`：选择 outline、文献库、06 分类表和目标 section；生成当前或全部 section 工作区。
2. `2 本节写作流程`：复制总控/分步提示词，打开 prompts、outputs、audit、Zotero 写回目录。
3. `3 本节进度/审查`：集中查看 Dashboard、Progress、A/B/C 输出、audit 记录和 Zotero 写回计划。

补文献、补全文执行器和旧材料包流程不再作为普通写作 UI 页签显示；它们保留在 CLI / 高级工具中，只有调试或无 MCP 备用场景才需要使用。

### macOS 原生 GUI

`07-09 章节初稿写作 section_drafting` 页现在默认打开当前 section 工作区：

- `选择章节/生成工作区`：生成当前 section 或全部 section。
- `本节写作流程`：复制 AI master prompt，打开 outputs/audit。
- `本节进度/审查`：集中查看本节输出、审计文件和整篇进度表。
- `日志`：查看命令执行日志。

macOS 主 UI 同样隐藏兼容材料包和全文工具入口，避免普通用户误以为它们是写作必经步骤。

## 6. 人工审查重点

每个 section 完成初稿后，至少检查：

- `09_section_draft.md` 中每个具体事实是否只使用正式 `[REXXX]`，且没有遗留 `[SUPP:DOI]`、`[ONLINE_SUPP:*]`、raw DOI 或未归一化 citation key。
- `09_section_completion_report.md` 是否列出所有补文献、补全文和 Zotero 写回计划。
- `supplement_candidate_register.csv` 中的候选是否真的应该入库。
- `fulltext_request_register.csv` 中仍未获取全文的文献是否会影响段落可信度。
- 段落是不是围绕论点整合证据，而不是简单逐篇罗列。

## 证据队列状态与 UI 提示

A/B/C 过程中，AI 发现的全文请求和补文献候选不会默认等同于“已经被本轮正文引用”。但“是否采用”应由 AI 在工作过程中继续判断，而不是作为常规确认任务留给用户。刷新本节进度后，`00_overview/STAGE4_PROGRESS.md`、`stage4_progress.json` 和 GUI 的“本节进度/审查”会显示待办摘要。

状态规则：

- `proposed` / `pending` / `plan_created`：只是候选、请求或计划，不能作为正文证据。
- `queued_for_watcher`：已经进入本地 queue，等待 watcher 下载/入库/同步；不代表全文细节已被读取。
- `adopted_by_ai` / `accepted_for_draft` / `used_in_current_draft`：AI 已读取足够证据并决定本轮使用；补充文献会通过 `stage4_accept_supplement_for_draft` 自动进入 Zotero 同步 queue。
- `synced` / `applied`：watcher 或本地工具已经同步回 Zotero。

因此，A 文献分析结束后，如果 UI 显示“补文献AI未决/待查”，通常应让 AI 继续判定 adopt/reject/defer；如果显示“补文献已采用同步中”，表示 AI 已采用并已创建 Zotero 同步 queue，watcher 打开后会自动处理。全文请求只有在 AI 实际读取并标记 `used_in_current_draft` 后，才能支撑正文中的全文细节。
