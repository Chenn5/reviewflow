# Codex Skill 草案：Stage4 章节协作写作

来源参考 `src/reviewflow/step07/stage4_workspace.py` 生成的 Stage4 section workspace。适用于不同章节的 A/B → Step 8 证据闭环 → Step 9 C 初稿协作。

## 目标

把线上 AI、本地 AI、远程 MCP、本地 MCP、本地目录执行、Zotero、PDF/全文、watcher 和人工补充动作收敛到同一个 section workspace。

## Skill 输入

- section workspace：`runs/stage4_sections/<section>/`
- 当前章节号与章节标题
- `stage4_manifest.json`
- `stage4_progress.json`
- `01_inputs/*_mcp_seed_context.md`
- 已有 `03_outputs/07_section_literature_analysis.md` 和 `03_outputs/08_paragraph_outline.md`
- `05_audit/evidence_closure_todo_register.csv`

## 执行路线

先选择一条路线，同一轮不要混写：

- `remote_mcp`：项目 root/Zotero/PDF 队列在远端 Mac，AI 只能通过远端 `stage4_*` MCP 工具写回。
- `local_mcp`：AI、MCP、项目 root/Zotero 在同一台 Mac 或可信本地环境，仍通过 `stage4_*` 白名单工具写回。
- `local_directory`：AI 直接读写真实 section workspace，只能改白名单文件，写完运行 `reviewflow-step07 stage4-progress --workspace <workspace>`。
- `online_roundtrip`：没有 MCP/目录写权限时，只生成 output package，下载合并后交给本地 Step 8。

## 固定顺序

1. 核对 workspace 与 section。
2. 读取 A/B、seed context、progress、证据闭环总待办。
3. 若 A/B 缺失，先补 A/B。
4. Step 8 只做证据闭环。
5. 刷新 → 写 `STEP8_EVIDENCE_RESOLUTION_REPORT.md` → 再刷新。
6. Step 9 只写已闭环或明确 `write_with_caveat` 的段落。
7. 写 `Pxx.md` → `09_section_draft.md` → `09_section_completion_report.md` → 刷新。

## Step 8 边界

Step 8 不写 C 正式段落，只处理：

- `[ONLINE_SUPP:*]` 检索、去重、采用/拒绝/延期、Zotero 同步或人工同步验证。
- required/core/direct 全文下载、读取和 `used_in_current_draft` 标记。
- evidence gap resolved/deferred/rejected/write_with_caveat。
- `LOCAL_AI_TODO.md`、source registers、`STEP8_EVIDENCE_RESOLUTION_REPORT.md`。

`evidence_closure_todo_register.csv` 是自动合成总待办视图，不是 source of truth。不要直接改它来伪造 resolved。

## Step 9 边界

Step 9 才写：

- `03_outputs/09_paragraphs/Pxx.md`
- `03_outputs/09_section_draft.md`
- `03_outputs/09_section_completion_report.md`

不得把未闭环内容当作证据：

- 不引用未归一化的 `[ONLINE_SUPP:*]`。
- 不引用 `queued_for_watcher`、`pending`、`failed_needs_manual_supply`、`browser_login_needed` 的全文。
- 不写摘要或全文中没有的信息。
- 每段先做 Evidence check；不满足则 `pause_for_local_evidence`。

## local_directory 白名单

允许写：

- `03_outputs/07_section_literature_analysis.md`
- `03_outputs/08_paragraph_outline.md`
- `03_outputs/09_paragraphs/Pxx.md`
- `03_outputs/09_section_draft.md`
- `03_outputs/09_section_completion_report.md`
- `05_audit/evidence_gap_register.csv`
- `05_audit/supplement_candidate_register.csv`
- `05_audit/fulltext_request_register.csv`
- `05_audit/online_todo_register.csv`
- `05_audit/LOCAL_AI_TODO.md`
- `05_audit/STEP8_EVIDENCE_RESOLUTION_REPORT.md`
- `06_zotero_writeback/zotero_stage4_writeback_plan.jsonl`

禁止写：

- `zotero.sqlite`
- `.env.local`、API keys、tokens、cookies
- 下载的商业全文 PDF
- workspace 外路径
- `evidence_closure_todo_register.csv` 的伪状态

## 常用章节内提示词

- `02_ai_prompts/*_AI_MASTER_PROMPT.md`
- `02_ai_prompts/*_LOCAL_EVIDENCE_RESOLVER_PROMPT.md`
- `02_ai_prompts/*_09_PARAGRAPH_WRITING_PROMPT_TEMPLATE.md`
- `02_ai_prompts/*_LOCAL_MCP_EXECUTION_PROMPT.md`
- `02_ai_prompts/*_LOCAL_DIRECTORY_EXECUTION_PROMPT.md`
- `02_ai_prompts/*_STAGE4_COLLABORATION_SKILL.md`

## 强制边界

- 不直接写 `zotero.sqlite`。
- 不提交 `.env.local`、API key、cookie、token、商业全文 PDF。
- 不让本地目录执行写 workspace 外路径。
- 不用 local rule-based classifier 替代 AI 的分类/分析/写作判断。
- 不把未读取全文的细节写成确定事实。
