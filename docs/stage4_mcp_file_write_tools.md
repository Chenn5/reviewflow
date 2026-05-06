# Stage4 MCP 文件写入工具

本文件说明 ReviewFlow Research MCP 新增的 `stage4_*` 工具。它们用于让本地 AI agent 和远程 AI 把章节初稿写回 MCP 所绑定的 Stage4 section workspace，减少手动复制、下载和放文件。remote_mcp 模式下，项目 root 以远端 MCP 所在 Mac 的 `REVIEWFLOW_STAGE4_ROOT` 为准，AI 不允许在客户端另写项目副本；local_mcp 模式下，仍通过同一套白名单工具写入本地项目 root。若明确选择 local_directory 路线，则不用 `stage4_*` 文件工具，改为直接编辑真实 workspace 白名单文件并刷新进度。

## 1. 设计原则

`stage4_*` 不是任意文件系统工具。它只能访问 MCP 所在机器上的：

```text
REVIEWFLOW_STAGE4_ROOT/<section>/
```

默认：

```bash
export REVIEWFLOW_STAGE4_ROOT=runs/stage4_sections
```

并且只能读写预定义白名单文件，例如：

```text
03_outputs/07_section_literature_analysis.md
03_outputs/08_paragraph_outline.md
03_outputs/09_paragraphs/P01.md
03_outputs/09_section_draft.md
03_outputs/09_section_completion_report.md
05_audit/*.csv
05_audit/AI_ACTION_LOG.md
06_zotero_writeback/zotero_stage4_writeback_plan.jsonl
```

工具不会执行 shell 命令，不允许 AI 指定任意本地路径，也不会直接改 Zotero。Zotero 相关操作仍然通过 queue plan 或 writeback plan 留痕。

强制规则：

```text
remote_mcp/local_mcp 路线只能通过 MCP 工具写 REVIEWFLOW_STAGE4_ROOT。
remote_mcp 不得在 AI 客户端另建 section workspace、outputs、audit 或 Zotero 写回文件。
local_directory 路线只能写真实 section workspace 白名单文件，并运行 reviewflow-step07 stage4-progress。
MCP 暂不可用且没有真实目录权限时，AI 只能报告待写入内容，不能绕过路线写影子副本。
```

## 2. 启动 MCP

本地 AI / 本地 agent：

```bash
source .venv/bin/activate
source "$HOME/.reviewflow/.env.local"
export REVIEWFLOW_STAGE4_ROOT=runs/stage4_sections
./scripts/run_reviewflow_research_mcp.sh
```

远程 AI / 线上 GPT：

```bash
source .venv/bin/activate
source "$HOME/.reviewflow/.env.local"
export REVIEWFLOW_STAGE4_ROOT=runs/stage4_sections
export REVIEWFLOW_STAGE4_WRITE_TOKEN="建议生成一串随机 token"
./scripts/run_reviewflow_research_public_sse.sh
```

另开终端：

```bash
./scripts/open_ngrok_tunnel.sh 8021
```

如果设置了 `REVIEWFLOW_STAGE4_WRITE_TOKEN`，远程 AI 调用写工具时需要传：

```text
auth_token=<你的 token>
```

如果没有设置 token，写工具仍可用，但公网 MCP 端点必须通过隧道、连接器权限或其他方式保护。

## 3. 工具列表

### 3.1 读取与定位

```text
stage4_list_sections()
stage4_get_workspace(section)
stage4_get_queue_summary(section)
stage4_read_context(section, max_chars=80000)
stage4_read_file(section, file_key, max_chars=80000)
stage4_read_paragraph(section, paragraph_id, max_chars=80000)
```

推荐 AI 开始写某个 section 时先调用：

```text
stage4_read_context(section="2.1")
```

它会返回：

```text
stage4_manifest.json
stage4_progress.json
01_inputs/SECTION_2.1_mcp_seed_context.md
01_inputs/SECTION_2.1_outline_context.md
01_inputs/SECTION_2.1_existing_dois.txt
当前已完成的 A/B 输出，如果存在
```

### 3.2 写 A/B/C 输出

```text
stage4_write_output(section, output_key, content, append=false, author="AI", auth_token="")
```

支持的 `output_key`：

```text
A_literature_analysis
B_paragraph_outline
C_section_draft
C_completion_report
```

兼容别名：

```text
07_section_literature_analysis
08_paragraph_outline
09_section_draft
09_completion_report
```

对应文件：

| output_key | 文件 |
|---|---|
| `A_literature_analysis` | `03_outputs/07_section_literature_analysis.md` |
| `B_paragraph_outline` | `03_outputs/08_paragraph_outline.md` |
| `C_section_draft` | `03_outputs/09_section_draft.md` |
| `C_completion_report` | `03_outputs/09_section_completion_report.md` |

### 3.3 写单段落

```text
stage4_write_paragraph(section, paragraph_id, content, append=false, author="AI", auth_token="")
```

示例：

```text
stage4_write_paragraph(section="2.1", paragraph_id="P01", content="...")
```

写入：

```text
runs/stage4_sections/2.1/03_outputs/09_paragraphs/P01.md
```

`paragraph_id` 可以传 `1`，工具会自动规范为 `P01`。

### 3.4 写审计 CSV / Markdown

追加新审计行：

```text
stage4_append_audit_row(section, audit_key, row_json, auth_token="")
```

更新或插入审计行，推荐 Step 8 使用：

```text
stage4_upsert_audit_row(section, audit_key, row_json, key_fields_csv="", auth_token="")
```

支持的 CSV `audit_key`：

```text
mcp_call_log
evidence_gap_register
supplement_candidate_register
fulltext_request_register
online_todo_register
```

写白名单审计 Markdown：

```text
stage4_write_audit_markdown(section, audit_key, content, append=false, author="AI", auth_token="")
```

支持的 Markdown `audit_key`：

```text
local_ai_todo
step8_evidence_resolution_report
human_review_checklist
```

`row_json` 必须是 JSON object 字符串。工具会自动保留已有列；如果新 row 有额外列，会扩展 CSV 表头。Step 8 处理 `[ONLINE_SUPP]`、全文、证据缺口和线上待办时，应优先用 `stage4_upsert_audit_row`，避免重复追加导致 UI 同时显示 open 与 resolved。

### 3.5 追加行动日志

```text
stage4_append_action_log(section, phase, action, target="", reason="", output_file_or_plan_id="", human_review="pending", auth_token="")
```

写入：

```text
05_audit/AI_ACTION_LOG.md
```

### 3.6 AI 采用补文献并自动排队同步 Zotero

```text
stage4_accept_supplement_for_draft(section, paragraph_id, title, doi="", metadata_json="{}", why_needed="", support_claim="", evidence_access="abstract", ...)
```

这是阶段四补文献的首选工具。AI 判断某篇 Scopus/Zotero 候选确实支撑当前段落后调用它。工具会自动：

```text
1. 把候选登记为 adopted_by_ai / used_in_current_draft
2. 创建 runs/library_ops_queue/plans/ingest_candidate_*.json
3. 写入 06_zotero_writeback/zotero_stage4_writeback_plan.jsonl
4. 准备标签：直接相关 / core 文献用 `#{section}`，间接相关 / context 文献用 `##{section}`；并可补 `stage4:{section}`、`AI补充`、`AI章节分类记录`。不得写入字面量 `#section`、`##section`、`stage4:section` 或裸章节号。
5. 准备 AI章节分类记录 note
```

如果本地 watcher 正在运行，Zotero 会自动同步，不需要用户逐条确认。

### 3.7 AI 请求全文 / 标记全文已使用

```text
stage4_request_fulltext_for_draft(section, ref_or_doi=<DOI>, zotero_key="", title="", paragraph_id="", reason="")
stage4_mark_fulltext_used(section, request_id="", ref_or_doi="", zotero_key="", paragraph_id="", evidence_access="pdf_text", resolved_file_or_note="")
```

`stage4_request_fulltext_for_draft` 需要传 DOI；如果只有 RE 编号或 ZoteroKey，AI 应先读取 Zotero metadata 获得 DOI。它只表示 AI 判断需要全文并创建下载 queue，不等于已经读取全文。AI 实际读到 PDF text / fulltext 并用于当前段落后，才调用 `stage4_mark_fulltext_used`。

ScienceDirect / Elsevier DOI 的路由固定为：Zotero 已有附件 → `sciencedirect_fulltext_by_doi` / resolver direct candidate / fulltext queue → browser fallback → `failed_needs_manual_supply`。浏览器不能作为 ScienceDirect 默认首选路径。失败时必须在 `fulltext_request_register.csv` 写入 `route_policy`、`failure_reason` 和 `manual_supply_instruction`，并刷新进度让 UI 显示人工补全文事项。

### 3.8 低级 Zotero 写回账本工具

```text
stage4_append_zotero_writeback_plan(section, payload_json, auth_token="")
```

写入：

```text
06_zotero_writeback/zotero_stage4_writeback_plan.jsonl
```

通常由 `stage4_accept_supplement_for_draft` 自动调用。只有兼容旧流程或特殊调试时才需要 AI 直接调用。

### 3.9 刷新进度

```text
stage4_refresh_progress(section)
```

刷新：

```text
stage4_progress.json
00_overview/STAGE4_PROGRESS.md
```

## 4. 推荐 AI 调用顺序

以 `2.1` 为例：

```text
1. status()
2. stage4_read_context(section="2.1")
3. zotero_fetch / scopus_search / find_supplemental_papers / propose_fulltext_fetch
4. 对补文献：AI 采用时调用 stage4_accept_supplement_for_draft(...)，不要让用户常规手动确认
5. 对全文：需要时调用 stage4_request_fulltext_for_draft(...)；实际读取后调用 stage4_mark_fulltext_used(...)
6. stage4_write_output(section="2.1", output_key="A_literature_analysis", content=...)
7. stage4_refresh_progress(section="2.1")
8. stage4_write_output(section="2.1", output_key="B_paragraph_outline", content=...)
9. stage4_append_audit_row(... evidence_gap_register ...)
10. stage4_write_paragraph(section="2.1", paragraph_id="P01", content=...)
11. stage4_write_output(section="2.1", output_key="C_section_draft", content=...)
12. stage4_write_output(section="2.1", output_key="C_completion_report", content=...)
13. stage4_refresh_progress(section="2.1")
```

## 5. 覆盖备份

所有覆盖型写入都会先把旧文件备份到：

```text
04_versions/<原相对路径>/<文件名>.<timestamp>.md
```

例如：

```text
04_versions/03_outputs/07_section_literature_analysis.20260428_050227_416992.md
```

这样远程 AI 即使覆盖了旧输出，也可以人工回退。

## 6. 本地 AI 与远程 AI 的区别

| 能力 | 本地 AI agent | 远程 AI + public MCP |
|---|---:|---:|
| 读 Zotero / Scopus | 可以 | 可以 |
| 写 `03_outputs/` | remote/local MCP 路线通过 `stage4_*`；local_directory 可写真实 workspace 白名单 | 可以，通过远端 `stage4_*` |
| 写 `05_audit/` | remote/local MCP 路线通过 `stage4_*`；local_directory 可写真实 workspace source registers | 可以，通过远端 `stage4_*` |
| 执行全文下载 | local profile 可执行 | public profile 建议只生成 plan |
| 直接改 Zotero | local profile 可执行受限计划 | public profile 建议只生成 writeback plan |

关键差异是：MCP 路线的项目文件以 MCP 所在环境的 `REVIEWFLOW_STAGE4_ROOT` 为准；remote_mcp 不能在 AI 客户端创建项目副本。local_directory 是单独路线，只能在真实 section workspace 中改白名单文件，并刷新进度。


## Stage4 queue summary

`stage4_get_queue_summary(section)` 会返回当前 section 的证据缺口、补文献采用/同步、全文请求和 Zotero 同步队列计数。它与 GUI 的“待办摘要”和 `00_overview/STAGE4_PROGRESS.md` 使用同一套规则：AI 在 A/B/C 中决定 adopt/reject/defer；`proposed/pending/queued_for_watcher` 不是已读取证据；只有 `accepted_for_draft`、`used_in_current_draft` 或 `synced/applied` 的资料才能作为本轮 A/B/C 写作依据。Supporting Information / Supplementary Material / ESI / MMC 不能替代正文全文；如果 library-ops 报告 `supplementary_pdf_rejected=true`，该全文请求仍应视为未闭环。


## 4. Step 8 / Step 9 边界

`stage4_*` 工具现在按两个阶段使用：

```text
Step 8：本地证据闭环。处理 [ONLINE_SUPP]、补文献入 Zotero、下载/读取全文、补标签和 AI章节分类记录、归一化引用准备、更新 registers、写 STEP8_EVIDENCE_RESOLUTION_REPORT.md。不得写正式 C 段落。
Step 9：C 逐段初稿写作。只有 Step 8 报告和 fulltext register 显示关键证据已处理后，才写 Pxx.md / 09_section_draft.md / completion report。
```

拿不到的全文必须在 Step 8 标为 `failed_needs_manual_supply` 或 `queued_for_watcher`，写清人工补充方法。人工补充应发生在当前项目 Zotero 或当前 MCP/本地目录可读附件位置，然后重新读取并 `stage4_mark_fulltext_used` 或写入等价 source register 状态。
