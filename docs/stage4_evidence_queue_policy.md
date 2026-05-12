# Stage4 证据、全文、补文献与 Zotero 自动同步规则

阶段四的核心原则已经改为：**AI 在 A/B/C 工作过程中决定是否采用补充文献或全文证据**。用户不需要把每个补文献候选都手动确认一遍；只有 AI 标记为失败、重复、低置信度或 `human_review=required` 的条目才需要人工介入。

## 1. 谁决定是否采用

由正在写当前 section 的 AI 决定。

AI 的责任是：

```text
发现证据缺口
  → 检索候选
  → 读取摘要 / Zotero notes / PDF text / fulltext
  → 判断是否能支撑当前 paragraph 的 core_claim
  → 立即给出 adopted / rejected / deferred 结论
```

不能把“是否采用”作为常规任务丢给用户。用户后期只做抽查和审稿式复核。

## 2. 状态含义

| 状态 | 含义 | 当前初稿能否引用 |
|---|---|---|
| `proposed` / `pending` | 刚发现的候选或待办，还没有被 AI 判定采用 | 不能作为正文证据 |
| `queued_for_watcher` | 已创建 library-ops queue，等待本地 watcher 下载/入库/同步 | 不能因此自动引用全文信息；补充文献只有同时 `used_in_current_draft=yes` 才能作为本轮证据 |
| `fetched` / `available` | 已拿到摘要、PDF text、全文或可靠 metadata | 可以分析，但 AI 还要明确是否用于本轮 |
| `adopted_by_ai` / `accepted_for_draft` / `used_in_current_draft` | AI 已读取足够内容，并决定本轮采用 | 可以引用；若是补充文献，会自动进入 Zotero 同步队列 |
| `synced` / `applied` | Zotero 入库、标签、`AI章节分类记录` 已由 watcher/本地工具写回 | 完成闭环 |
| `rejected` / `duplicate` / `deferred` | AI 不采用、重复，或留到以后 | 不能作为本轮证据 |

核心规则：**proposed/pending 不是证据；AI 采用后才是本轮证据；采用的补充文献会自动排队同步回 Zotero。**

## 3. AI 采用补充文献时会发生什么

AI 应优先调用：

```text
stage4_accept_supplement_for_draft(...)
```

这个工具会一次性完成：

```text
1. 在 supplement_candidate_register.csv 中登记 adopted_by_ai / used_in_current_draft
2. 创建 runs/library_ops_queue/plans/ingest_candidate_*.json
3. 在 zotero_stage4_writeback_plan.jsonl 写入本 section 的同步账本
4. 自动附加标签：直接相关 / core 文献用 `#{section}`，间接相关 / context 文献用 `##{section}`；并可附加 `stage4:{section}`、`AI补充`、`AI章节分类记录`。不得写入字面量 `#section`、`##section`、`stage4:section` 或裸章节号。
5. 自动生成 AI章节分类记录 note
6. 刷新本节进度
```

如果本地 watcher 已经启动：

```bash
reviewflow-library-ops watch \
  --queue-root runs/library_ops_queue \
  --auto-apply-zotero \
  --require-target-collection "APRreview"
```

那么这些被 AI 采用的补充文献会自动入库、打标签、写 note。用户不需要再手动确认。

## 4. AI 请求全文时会发生什么

AI 需要全文但还没读到时，应调用：

```text
stage4_request_fulltext_for_draft(ref_or_doi=<DOI>, ...)
```

如果 AI 只有 RE 编号或 ZoteroKey，应先读取 Zotero metadata 获得 DOI。该工具会创建：

```text
runs/library_ops_queue/plans/fulltext_fetch_*.json
```

并在：

```text
05_audit/fulltext_request_register.csv
```

中记录：

```text
status=queued_for_watcher
used_in_current_draft=no
```

注意：**全文排队下载不等于 AI 已经读取全文。**

注意：Supporting Information / Supplementary Material / ESI / MMC 只能作为补充材料，不能顶替正文全文。library-ops 会跳过明显的补充材料候选；如果下载后的 PDF 首页语义显示为补充材料，会标记 `supplementary_pdf_rejected=true`，不挂回 Zotero，也不能调用 `stage4_mark_fulltext_used` 作为正文全文证据。

只有当 AI 实际通过 Zotero PDF text、ScienceDirect fulltext 或其他 MCP 工具读到了足够内容，并调用：

```text
stage4_mark_fulltext_used(...)
```

该全文内容才可以支撑本轮 A/B/C。

## 5. UI 如何提示

点击“刷新本节进度”后，UI 会读取：

```text
stage4_progress.json
00_overview/STAGE4_PROGRESS.md
```



Step 8 复制给本地 AI 的闭环提示词现在按 `task_type` 明确分流，不再只给原则性要求。本地 AI 应把 `evidence_closure_todo_register.csv` 作为只读总视图，按 `blocking_level` 优先级逐项处理：`supplement_zotero_sync_or_decision` 走补文献检索/去重/同步，`research_article_type_validation` 走研究型论文核验，`fulltext_fetch_or_read` 走 Zotero → DOI resolver/Unpaywall/Crossref/direct candidates → publisher/API/queue → browser fallback → 读取/mark used，`evidence_gap_resolution` 走段落证据缺口判断，`online_todo_*` 先完成它指向的真实补文献或全文动作，`zotero_writeback_plan` 优先 watcher/`execute_library_ops_plan` 或人工登记。完成状态只能通过 source register 或专用 MCP 工具写回，再刷新进度自动核销，不能直接编辑总待办表。



全文任务的具体路由必须在 Step 8 提示词中交代清楚：先 `zotero_fetch(include_pdf_text=true)`；没有可读正文时调用 `resolve_fulltext_path(create_fetch_plan=true)`，读取 `recommended_route`、`unpaywall`、`crossref.links`、`candidates`、`browser_landing_url` 和 `plan_id`；ScienceDirect/Elsevier/`10.1016/*` 必须先 `sciencedirect_fulltext_by_doi` 或 direct/API/queue，不能 browser 优先；非 Elsevier 先 direct/OA/Crossref/queue，失败后才使用 `browser_session_start`、`browser_session_open_doi` 或 `browser_download_fulltext_for_plan`。浏览器或 watcher 下载到 PDF 后仍需本地 AI 实际读取正文并 `stage4_mark_fulltext_used`，否则不能核销全文待办。

Stage4 人工审查页现在直接读取 `05_audit/evidence_closure_todo_register.csv`。该表由刷新进度自动汇总，不再要求用户分别理解 `fulltext_request_register.csv`、`online_todo_register.csv`、`evidence_gap_register.csv`、`supplement_candidate_register.csv` 和 Zotero 写回计划。全文待办提供“补PDF”入口：用户可选择正文 PDF，app 校验非 SI/ESI/MMC 后自动挂回 Zotero，并把该请求更新为 `manual_pdf_attached_needs_ai_read`。补文献/Zotero 写回待办提供“同步文献”入口：用户确认已在远端 Zotero 去重、入库、打章节标签、写入 `AI章节分类记录` 后，app 会登记 `manual_zotero_synced`。这些人工登记会刷新并核销同一张证据闭环待办表；PDF 到位仍只是 `needs_ai_read`，下一步必须由本地 AI 读取 PDF text 并调用 `stage4_mark_fulltext_used`。

并显示类似：

```text
待处理：证据缺口 1；补文献AI未决/待查 0；补文献已采用同步中 2；全文请求/获取中 1；Zotero同步队列中 2。
```

含义：

- `补文献AI未决/待查`：AI 还没有最终 adopt/reject/defer，通常应让 AI 继续判断。
- `补文献已采用同步中`：AI 已经把这些文献用于本轮初稿，并创建了 Zotero 同步 queue。
- `全文请求/获取中`：AI 认为需要全文，但不代表全文细节已经可引用。
- `Zotero同步队列中`：library-ops watcher 会处理；失败时才需要人工看错误报告。

## 6. 本地 AI 与远程 AI

本地 AI 和远程 AI 的规则一样：都应该通过 MCP 工具做 adoption decision。

区别只在于：

```text
本地 AI + local MCP：可能直接读取 Zotero PDF、执行更多本地操作。
远程 AI + public MCP：也可以调用 stage4_accept_supplement_for_draft 创建本地 queue，但下载/写 Zotero 由本地 watcher 执行。
```

只要 watcher 打开，远程 AI 也可以做到：

```text
发现缺口 → 检索 → AI采用 → 创建 queue → watcher 自动同步 Zotero
```

## 7. 人工审查重点

人工审查不再逐条批准补文献，而是检查：

```text
1. AI 是否把 proposed 候选最终判定为 adopted/rejected/deferred。
2. 正文引用的补充文献是否都有 used_in_current_draft=yes。
3. 被采用的补充文献是否生成了 library_ops_plan_id。
4. watcher 是否处理成功；失败项再人工干预。
5. 全文请求是否真的被读取后才用于正文。
```

## Step 8 prompt simplification policy — 2026-05-05

Step 8 复制给本地 AI 的闭环提示词已改成执行型 runbook：先选择 remote_mcp、local_mcp 或 local_directory，并确认真实 workspace，再读取 `evidence_closure_todo_register.csv`，按 `blocking_level` 排序处理 open/pending/queued/manual/browser 任务，逐条映射到 `task_type` 子流程，最后刷新进度自动核销。全文路线不再散落在多处说明中，而集中为一个 Fulltext subroutine：Zotero first → DOI resolver / direct / OA / Crossref candidates → Elsevier/ScienceDirect API/direct/queue 特殊优先 → plan 执行 → browser fallback → manual supply。提示词强调：总待办表只读，不直接编辑；source register、专用 MCP 工具或 local_directory 等价 source register 更新才是写回入口；只下载或只挂 PDF 不算全文闭环，必须读到正文并 `stage4_mark_fulltext_used` 或写入等价已读状态。

### Step 8 prompt final hardening — 2026-05-05

Step 8 闭环提示词进一步补齐了容易误核销的边界：本地 AI 现在明确只处理 `open/pending/queued/queued_for_watcher/waiting_for_watcher/manual_pdf_attached_needs_ai_read/local_ai_read_required/browser_login_needed/waiting_for_human_browser_login/failed_needs_manual_supply/manual_zotero_sync_needed/manual_zotero_synced_needs_verification` 等未闭环状态；`resolved/rejected/deferred` 只记录。`failed_needs_manual_supply` 不再被要求每次从头自动重试，只有用户已经人工补 PDF、登记 Zotero 同步，或出现新的当前 MCP/本地目录可读路径 / Zotero key 时才继续核销。人工同步文献也区分“已登记”和“已验证”：本地 AI 应用 Zotero metadata、标签和 `AI章节分类记录` 验证后才关闭，否则保留 `manual_zotero_synced_needs_verification`。

报告流程也调整为“先刷新、再写报告、再刷新”：本地 AI 完成一轮处理后先 `stage4_refresh_progress`，读取最新 `evidence_closure_todo_register.csv` 和 `evidence_closure`，再写 `STEP8_EVIDENCE_RESOLUTION_REPORT.md`，最后再次刷新并按最后一次返回值汇报。这样报告里的 TODO snapshot 不会停留在处理前的旧状态。`zotero_writeback_plan` 任务要求先查询 plan 状态，已 applied/synced 则只刷新核销，pending 才执行，failed 则写清人工同步说明，避免重复执行或直接改 JSONL 冒充 watcher 完成。

### Step 8 Zotero reference-tag gate — 2026-05-12

Step 8 闭环提示词新增硬门槛：凡是 adopted / normalized / superseded / assigned 的正式 `[REXXX]`，不能只写入 Stage4 CSV/register 或 Step 8 report。对应 Zotero item 必须通过 ReviewFlow MCP / library-ops / Zotero Local API 写回并重新 fetch 验证，确认 `tags` 字段含裸 `REXXX` tag，同时保留正确 evidence-role 章节标签（core/direct 用 `#{section}`，context/background 用 `##{section}`）、`stage4:{section}`、`AI章节分类记录`，补充文献还要有 `AI补充`。Step 8 审计表和报告需记录 `zotero_reference_tag=REXXX`、`zotero_reference_tag_applied`、`zotero_reference_tag_verified_at` 和 `citation_allowed_in_C`；若 Zotero 已同步但缺裸 `REXXX` tag，状态应保持 `zotero_reference_tag_pending`，不得报告 `evidence_closed`，Step 9 也不得引用该 `[REXXX]`。

### Global RE registry — 2026-05-12

补充文献正式编号改为 library-global 分配。`stage4_accept_supplement_for_draft` 在分配新 `REXXX` 前会扫描所有 Stage4 section 的 active 数据目录、`GLOBAL_RE_REGISTRY.csv` 和本地 Zotero metadata index 中已有的 RE 标签；若 DOI/title/Zotero key 已有映射则复用，若没有才从全局最大已用编号之后分配，并把映射写入 Stage4 root 下的 `GLOBAL_RE_REGISTRY.csv`。`[ONLINE_SUPP:*]` / `[SUPP:DOI]` 仍只是临时占位，不能绕过全局查重直接转成正式编号。
