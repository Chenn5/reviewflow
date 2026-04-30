# ReviewFlow Research MCP：Zotero 7 + Scopus + ScienceDirect

本模块把 ReviewFlow 的“文献来源层”和 Stage4 受限工作区写回做成 Research MCP。它一方面为章节写作提供可查询的 Zotero/Scopus/ScienceDirect 文献上下文，另一方面通过 `stage4_*` 白名单工具让本地/远程 AI 把 A/B/C 输出写回当前 section workspace。

## 1. 推荐架构

```text
线上 GPT Pro / Deep Research / Claude / Cursor
        ↓ HTTPS MCP，可选公网隧道
ReviewFlow Research MCP，本机运行，Zotero/Elsevier 查询 + Stage4 受限写回
        ├── Zotero metadata index：精确统计 tags / collections / itemType / DOI / metadata
        ├── Zotero 7 Local API：关键词检索、单篇读取、本地 PDF 文本片段
        ├── Zotero Web API：可选用于重建 metadata index
        ├── Scopus API：检索候选文献、补充元数据、摘要/引用信息
        ├── ScienceDirect API：检索 ScienceDirect 内容；按 DOI/PII 获取有权限全文 XML
        └── Stage4 文件工具：只写 runs/stage4_sections/<section>/ 白名单文件
        ↓
ReviewFlow 本地流程
        ├── 06 分类结果
        ├── 07 章节材料包
        ├── 08 段落大纲
        └── 后续事实核查 / 引言 / 配图 / 补充检索
```

## 2. 安装

```bash
cd reviewflow_ai_review_project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pip install -r requirements-mcp.txt
```

## 3. 配置密钥

复制示例：

```bash
mkdir -p "$HOME/.reviewflow"
cp configs/elsevier/elsevier.env.example "$HOME/.reviewflow/.env.local"
```

编辑 `~/.reviewflow/.env.local`，填入你自己的信息：

```bash
export ELSEVIER_API_KEY="你的 Elsevier Developer Portal API Key"
export ELSEVIER_INSTTOKEN="你的 Institutional Token，可选但推荐"
export ZOTERO_LOCAL_API="http://localhost:23119/api"
export ZOTERO_DATA_DIR="$HOME/Zotero"
export REVIEWFLOW_ZOTERO_INDEX_PATH="runs/zotero_index.sqlite"

# 可选：用于 zotero_rebuild_index(source="web_api")
export ZOTERO_LIBRARY_ID="你的 Zotero user/group library id"
export ZOTERO_LIBRARY_TYPE="user"   # 或 group
export ZOTERO_API_KEY="你的 Zotero Web API key"
```

加载：

```bash
source "$HOME/.reviewflow/.env.local"
```

不要把真实 key 提交到 Git 或发给 GPT。

## 4. 测试 Elsevier API

```bash
reviewflow-elsevier check-config
```

运行一个小的 Scopus 测试：

```bash
reviewflow-elsevier scopus-search \
  --query 'TITLE-ABS-KEY("all-solid-state battery" AND interface AND machine learning)' \
  --count 5 \
  --out runs/connectors/scopus_test.csv \
  --raw-json runs/connectors/scopus_test_raw.json
```

ScienceDirect 检索：

```bash
reviewflow-elsevier sciencedirect-search \
  --query '"all-solid-state battery" AND interface AND "machine learning"' \
  --count 5 \
  --out runs/connectors/sciencedirect_test.csv \
  --raw-json runs/connectors/sciencedirect_test_raw.json
```

按 DOI 获取 ScienceDirect 全文，是否返回全文取决于机构权限和该文献是否在 ScienceDirect/Elsevier 范围内：

```bash
reviewflow-elsevier sciencedirect-fulltext \
  --doi '10.xxxx/xxxxx' \
  --out runs/connectors/sd_fulltext_test.json
```

## 5. 启动本地 Research MCP

本地测试：

```bash
source "$HOME/.reviewflow/.env.local"
./scripts/run_reviewflow_research_mcp.sh
```

默认地址：

```text
http://127.0.0.1:8020/sse/
```

如果要给线上 GPT 临时使用，需要公网 HTTPS 隧道：

```bash
source "$HOME/.reviewflow/.env.local"
./scripts/run_reviewflow_research_public_sse.sh
```

另开一个终端：

```bash
./scripts/open_ngrok_tunnel.sh 8021
```

或：

```bash
./scripts/open_cloudflare_tunnel.sh 8021
```

ChatGPT Connector URL 填：

```text
https://YOUR-TUNNEL-HOST/sse/
```

## 6. MCP 工具能力

### 通用工具

```text
status
search
fetch
```

`search` 支持：

```text
sources="zotero"
sources="scopus"
sources="sciencedirect"
sources="all"
```

### Zotero 工具

关键词/单篇旧工具仍保留：

```text
zotero_search(query, limit)
zotero_fetch(key, include_pdf_text, max_chars)
```

`zotero_search` 是关键词/全文式检索，可能混入标题、摘要、标签、note、attachment 命中，不适合精确统计。精确统计、分页列表和批量详情请使用 metadata index 工具：

```text
zotero_rebuild_index(source="auto")
zotero_index_status()
zotero_count_by_tag(tag="#2.1", also_tags=["##2.1"], collection="APRreview")
zotero_items_by_tag(tag="#2.1", also_tags=["##2.1"], collection="APRreview", limit=50, offset=0)
zotero_tag_summary(collection="APRreview", tag_prefixes=["#", "##", "RE"])
zotero_batch_fetch(keys=["2655GVC6", "EHCJQGK4"], include_notes=true, include_attachments=true)
```

metadata/index 工具使用 `runs/zotero_index.sqlite`，只读取元数据、tags、collections、itemType、DOI、notes metadata/text 和 attachments metadata，不读取 PDF 正文。

只有显式设置 `include_pdf_text=true` 的工具才会尝试从 Zotero 本地附件中抽取 PDF 文本片段。需要：

```text
Zotero 7 正在运行
Zotero Local API 可用
ZOTERO_DATA_DIR 指向 Zotero 数据目录
本地 PDF 是可抽取文本的 PDF
```

如果 PDF 是扫描件，本模块不会 OCR。

更多说明见 `docs/zotero_mcp_index_tools.md`。

### Elsevier / Scopus / ScienceDirect 工具

```text
scopus_search(query, limit, start)
sciencedirect_search(query, limit, start)
sciencedirect_fulltext_by_doi(doi, max_chars)
find_supplemental_papers(query, existing_dois_csv, max_results)
```

`find_supplemental_papers` 用于 07 或后续步骤：当某个章节支撑文献不足时，给它一个检索式和已有 DOI 列表，它会从 Scopus / ScienceDirect 返回补充候选。

### Stage4 文件写回工具

```text
stage4_list_sections
stage4_get_workspace
stage4_read_context
stage4_read_file
stage4_read_paragraph
stage4_write_output
stage4_write_paragraph
stage4_append_audit_row
stage4_append_action_log
stage4_append_zotero_writeback_plan
stage4_refresh_progress
```

这些工具只允许读写 `REVIEWFLOW_STAGE4_ROOT/<section>/` 下的白名单文件。默认：

```bash
export REVIEWFLOW_STAGE4_ROOT=runs/stage4_sections
```

公网/远程 MCP 建议设置：

```bash
export REVIEWFLOW_STAGE4_WRITE_TOKEN="your-random-token"
```

设置后，所有 `stage4_write_*` 和 `stage4_append_*` 工具都要求传入 `auth_token`。更多说明见 `docs/stage4_mcp_file_write_tools.md`。

## 7. 与 07 的衔接

07 仍然以本地文件为主流程：

```text
06 分类表 + 原始文献库 + 大纲
        ↓
生成 SECTION_x.x_UPLOAD_TO_GPT_PRO.md
```

Research MCP 是增强层：

```text
1. GPT Pro 先读 07 上传包。
2. 如果某篇本地文献摘要不足，可通过 zotero_fetch 读取 Zotero 笔记或 PDF 文本片段。
3. 如果某章节文献数量不足，可通过 scopus_search / sciencedirect_search 找补充候选。
4. 补充候选必须返回 DOI/EID/PII、标题、年份、来源和推荐理由。
5. 用户确认后，再把候选文献加入 Zotero 和本地文献库，不能由 MCP 自动写入 Zotero。
```

## 8. 安全边界

Research MCP 的 Zotero/Elsevier 查询工具是只读/提案式设计；Stage4 文件工具是受限写回设计：

```text
不会写 Zotero
不会删除文献
不会移动 collection
不会批量下载无关全文
不会把 API key 返回给模型
```

公网暴露 MCP 时，不要长期裸奔。推荐：

```text
短时间 ngrok / Cloudflare Tunnel 测试
或放在 VPN / OAuth / 反向代理鉴权之后
```

批量写回 Zotero 仍然走：

```text
zotero_update_plan.json + ReviewFlow Zotero Connector.xpi
```

## 9. Library Ops 与浏览器全文权限边界

Research MCP 支持 `local` / `public` profile 分层：

```text
public profile:
  resolve_fulltext_path
  propose_fulltext_fetch
  propose_ingest_candidate
  propose_tag_update
  list_library_ops_queue
  get_library_ops_plan
  不执行下载，不打开浏览器，不写 Zotero

local profile:
  以上工具
  execute_library_ops_plan
  browser_login_status
  browser_open_login
  browser_download_fulltext_for_plan
```

公网 profile 只能把计划写入本机 queue；真正下载 PDF、使用浏览器登录、生成 Zotero apply bundle 和自动写回都必须在本机 local profile 或 CLI 执行。
