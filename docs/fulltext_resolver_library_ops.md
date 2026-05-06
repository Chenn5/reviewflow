# DOI 全文解析器 + 本地 library ops queue

这版项目把下面这条链路真正接起来了：

```text
远程 AI / 本地 AI
    ↓ 通过 Research MCP 生成 proposal plan
runs/library_ops_queue/plans/*.json
    ↓
本地执行器 reviewflow-library-ops execute
    ↓
DOI 全文解析器
    ├── 先查本地 Zotero 是否已有 PDF
    ├── 再查 Unpaywall OA 位置
    ├── 再查 Crossref full-text links / TDM links
    ├── Elsevier / ScienceDirect 优先走官方 API
    └── 其他出版社可回退到本地浏览器 + institutional login
    ↓
下载到本地 execution_dir/downloads/
    ↓
生成 local_apply_bundle.json + local_apply_bundle.js
    ↓
Zotero 7 本地 JavaScript API 执行写入
    ├── 已有条目：加 tag / note / 挂 PDF
    └── 无条目：先创建父条目，再挂 PDF
    ↓
Zotero 本地文献库
    ↓
后续 Research MCP 继续通过 zotero_fetch(include_pdf_text=true) 读取全文片段
```

## 核心原则

- 远程 / 公网 MCP 只负责：**提议**补文献、提议打标签、提议下载全文。
- 本地执行器负责：真正下载、真正写入 Zotero、真正挂附件。
- 默认本地写入路径是：**Zotero 7 Local JavaScript API**。
- ReviewFlow Connector 插件仍保留，但只是备用入口。

## 新增命令

```bash
reviewflow-library-ops resolve-doi
reviewflow-library-ops browser-login
reviewflow-library-ops browser-download
reviewflow-library-ops propose-ingest
reviewflow-library-ops propose-fulltext
reviewflow-library-ops propose-tag
reviewflow-library-ops list
reviewflow-library-ops show
reviewflow-library-ops execute
reviewflow-library-ops execute-pending
```

## 远程 AI / MCP 端可用的新工具

```text
resolve_fulltext_path
propose_ingest_candidate
propose_tag_update
propose_fulltext_fetch
list_library_ops_queue
fetch_library_ops_plan
```

## 一、手动测试 DOI 解析器

```bash
source "$HOME/.reviewflow/.env.local"
reviewflow-library-ops resolve-doi \
  --doi "10.1016/j.ensm.2024.103842" \
  --title "Probing degradation at solid-state battery interfaces using machine-learning interatomic potential" \
  --out runs/library_ops_queue/test_resolve_ensm.json
```

输出会包含：

- `landing_url`
- `publisher`
- `recommended_route`
- `chosen_candidate`
- `local_match`
- `crossref` / `unpaywall` / `elsevier` 相关线索

## 二、远程 AI 提议“补文献入库”

MCP 工具：

```text
propose_ingest_candidate(title, doi, metadata_json, target_collection, target_tags_csv)
```

目标 collection 是文献所属综述的 Zotero collection 名称或 key；ReviewFlow 按“一篇综述一个 collection”处理，不把补充文献只留在总库视图里。

本地 CLI 等价写法：

```bash
reviewflow-library-ops propose-ingest \
  --title "Machine-learning interatomic potentials for interfaces in all-solid-state batteries" \
  --doi "10.1557/s43579-026-00928-9" \
  --target-collection "APRreview" \
  --target-tags "候选补充,#3.2" \
  --queue-root runs/library_ops_queue
```

生成：

```text
runs/library_ops_queue/plans/ingest_candidate_*.json
```

## 三、远程 AI 提议“下载全文并挂到 Zotero”

MCP 工具：

```text
propose_fulltext_fetch(item_key, doi, title, publisher_hint, target_tags_csv, target_collection)
```

本地 CLI 等价写法：

```bash
reviewflow-library-ops propose-fulltext \
  --item-key ABCD1234 \
  --doi "10.1016/j.ensm.2024.103842" \
  --title "Probing degradation at solid-state battery interfaces using machine-learning interatomic potential" \
  --publisher-hint elsevier \
  --target-collection "APRreview" \
  --target-tags "#3.2,全文已补" \
  --queue-root runs/library_ops_queue
```

## 四、本地执行器消费 queue

执行单个 plan：

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/fulltext_fetch_20260423T000000Z.json \
  --queue-root runs/library_ops_queue
```

批量执行 pending：

```bash
reviewflow-library-ops execute-pending \
  --queue-root runs/library_ops_queue \
  --limit 5
```

本地自动消费 queue：

```bash
export REVIEWFLOW_TARGET_COLLECTION="APRreview"

reviewflow-library-ops watch \
  --queue-root runs/library_ops_queue \
  --auto-apply-zotero \
  --require-target-collection "APRreview"
```

`watch` 会持续扫描 `plans/*.json`，把新计划原子移动到 `in_progress/` 后执行。成功后计划会归档到 `processed/`，失败或不符合策略的计划会归档到 `failed/`，并在对应目录写入 `*.status.json`。这让远程 AI 只需要通过 MCP 生成 proposal plan，本机就能自动完成 Zotero 写回，同时避免同一个 plan 被重复执行。

默认安全策略：

- 自动消费要求 plan 具有有效 `target_collection`；建议固定为当前综述 collection，例如 `APRreview`
- 无人值守模式默认不走浏览器 / institutional login fallback，只自动处理已有可下载 PDF 路线（OA / Crossref PDF / ScienceDirect API 等）
- 默认会处理 queue 里已有和新产生的 plan；如果 queue 里已有历史测试 plan，才建议加 `--ignore-existing`，只处理启动之后远程 AI 新提议的计划
- 如需手工受信队列，可显式加 `--allow-missing-target-collection`
- 如需允许本地浏览器回退，可显式加 `--allow-browser-fallback`

默认执行结果会生成到：

```text
runs/library_ops_queue/executions/<plan_id>/
├── execution_report.json
├── resolved.json
├── downloads/
├── local_apply_bundle.json
├── local_apply_bundle.js
└── RUN_IN_ZOTERO.md
```

如果执行时只完成下载、没有挂回 Zotero，可用已有 execution 重放写回，不需要重新下载：

```bash
reviewflow-library-ops apply-execution \
  --queue-root runs/library_ops_queue \
  --plan-id <plan_id>
```

## 五、institutional login / CARSI 的本地浏览器回退

当 DOI 不走 OA，也没有你现成可用的 publisher API 时，本地执行器可以回退到浏览器路线。

先准备一个持久化浏览器 profile：

```bash
export REVIEWFLOW_BROWSER_PROFILE_DIR="$HOME/.reviewflow/.reviewflow-playwright"
```

第一次执行时，本地浏览器会打开 publisher 页面。你可以在这个浏览器窗口里完成：

- Institutional Login
- CARSI
- Shibboleth / OpenAthens
- 学校统一身份认证

之后 cookies 会保存在这个 profile 里，后续同一出版社通常就不需要重新登录。

如果你明确知道这篇论文必须走浏览器，执行时可加：

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/fulltext_fetch_*.json \
  --queue-root runs/library_ops_queue \
  --browser-profile-dir "$HOME/.reviewflow/.reviewflow-playwright" \
  --prefer-browser
```

## 六、写入 Zotero 的实际动作

本地执行器不会直接改 sqlite，也不会默认走 zotero.org。

它会生成：

- `local_apply_bundle.json`
- `local_apply_bundle.js`

然后在 Zotero 7 中执行：

```text
Tools → Developer → Run JavaScript
```

运行 `local_apply_bundle.js` 后，将自动完成：

- 如果不存在父条目：创建 journalArticle 父条目
- 如果 DOI 已存在：复用已有条目
- 加入目标 collection（每篇文献只对应当前综述的一个 collection，例如 `APRreview`）
- 添加 target tags
- 写入 provenance note
- 挂载下载好的 PDF 到对应父条目

## 七、挂载成功后的全文读取

挂到 Zotero 后，后续本地 MCP / 远程 MCP 都可以继续用：

```text
zotero_fetch(key, include_pdf_text=true)
```

来读取：

- 标题 / 作者 / 期刊 / DOI
- 笔记
- PDF 文本片段

## 环境变量建议

```bash
# Zotero local
export ZOTERO_LOCAL_API="http://localhost:23119/api"
export ZOTERO_DATA_DIR="$HOME/Zotero"

# Elsevier
export ELSEVIER_API_KEY="..."
export ELSEVIER_INSTTOKEN="..."

# OA / DOI resolver
export UNPAYWALL_EMAIL="your_email@example.com"
export CROSSREF_MAILTO="your_email@example.com"

# Browser fallback
export REVIEWFLOW_BROWSER_PROFILE_DIR="$HOME/.reviewflow/.reviewflow-playwright"
export REVIEWFLOW_BROWSER_CHANNEL="chrome"
export REVIEWFLOW_BROWSER_DOWNLOAD_TIMEOUT_MS="120000"
export REVIEWFLOW_BROWSER_SESSION_ENABLED="1"
export REVIEWFLOW_BROWSER_CDP_PORT="9224"
export REVIEWFLOW_BROWSER_CDP_URL="http://127.0.0.1:9224"
```

更完整的本地浏览器登录、PDF 校验和失败排查说明见：

```text
docs/fulltext_browser_login_download.md
```

## 八、常用浏览器全文命令

解析 Wiley DOI：

```bash
reviewflow-library-ops resolve-doi \
  --doi "10.1002/anie.202520479" \
  --publisher-hint wiley \
  --out runs/library_ops_queue/test_wiley_resolve.json
```

启动 ReviewFlow 浏览器会话，并打开常用 publisher 登录页组：

```bash
reviewflow-library-ops browser-session start \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR" \
  --browser-channel chrome \
  --open-logins
```

直接通过本地浏览器下载：

```bash
reviewflow-library-ops browser-download \
  --doi "10.1002/anie.202520479" \
  --publisher-hint wiley \
  --out-dir runs/library_ops_queue/browser_download_tests \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"
```

ACS 等需要 Cloudflare 人机验证时，在 ReviewFlow 浏览器会话中打开 DOI，登录后再连接当前窗口下载：

```bash
reviewflow-library-ops browser-session open-doi \
  --doi "10.1021/jacs.6c00787" \
  --publisher acs

reviewflow-library-ops browser-attach-download \
  --doi "10.1021/jacs.6c00787" \
  --publisher-hint acs \
  --out-dir runs/library_ops_queue/browser_download_tests/acs_jacs_6c00787 \
  --cdp-url "$REVIEWFLOW_BROWSER_CDP_URL"
```

生成补全文 plan 并优先浏览器执行：

```bash
reviewflow-library-ops propose-fulltext \
  --doi "10.1002/anie.202520479" \
  --title "Molding of Li5.5PS4.5Cl1.5 Particles Based on Regulating Li+ Transport for All-Solid-State Li Metal Battery" \
  --publisher-hint wiley \
  --target-tags "全文待补,Wiley测试" \
  --queue-root runs/library_ops_queue

reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/<plan>.json \
  --queue-root runs/library_ops_queue \
  --prefer-browser \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR" \
  --use-browser-session \
  --auto-apply-zotero
```

如果 `~/.reviewflow/.env.local` 中设置了 `REVIEWFLOW_BROWSER_SESSION_ENABLED=1`，`execute --prefer-browser` 会自动使用 `REVIEWFLOW_BROWSER_CDP_URL`。也可以显式指定：

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/<plan>.json \
  --queue-root runs/library_ops_queue \
  --prefer-browser \
  --browser-cdp-url "$REVIEWFLOW_BROWSER_CDP_URL" \
  --auto-apply-zotero
```

`execution_report.json` 会记录 `browser_used`、`attempted_candidates`、`needs_login`、`download_ok`、`pdf_valid`、`supplementary_pdf_rejected`、`file_header`、`sha256`、`content_type` 和 `failure_reason`。如果候选或已下载 PDF 被识别为 Supporting Information / Supplementary Material / ESI / MMC，执行器会跳过或拒绝该文件，不会生成 `attach_pdf` 写回操作。

人工已有正文 PDF 时，可直接挂回 Zotero：

```bash
reviewflow-library-ops attach-pdf \
  --pdf /path/to/article.pdf \
  --doi 10.xxxx/example \
  --queue-root runs/library_ops_queue \
  --target-collection APRreview \
  --target-tags "#2.1,全文已补" \
  --auto-apply-zotero
```

macOS app 的“证据闭环待办”里点“补PDF”会调用同一路径，并在 Stage4 audit 中登记 `manual_pdf_attached_needs_ai_read`，等待 AI 读取 PDF text 后再标记 used。

## 现在的边界

### 已实现

- DOI -> OA / Crossref / Elsevier / browser route 的优先级解析
- 远程 AI / 本地 AI 生成 proposal plan
- 本地执行器下载全文并生成 Zotero 本地写入 bundle
- Zotero 7 本地 JavaScript API 负责真正加 tag / note / attachment

### 仍然是 best-effort

- 非 Elsevier publisher 的“官方 API”目前没有全部逐家接通；
  现阶段主要依赖：OA / Crossref link / 本地浏览器 institutional login。
- institutional login 自动化依赖本机浏览器 profile 和实际站点页面结构；
  某些 publisher 页面需要人工完成首次登录。
- 纯 HTTP Local API 仍然不作为默认写入通道；
  默认本地写入仍是 Local JavaScript API，插件是备用。
