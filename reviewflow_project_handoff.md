# ReviewFlow 项目交接文档

> 版本：handoff v0.1  
> 生成时间：2026-04-24  
> 当前最新项目包：`reviewflow_ai_review_project_bugfixes_autosync.zip`  
> 项目定位：面向 AI 辅助综述写作的本地优先、Zotero 中心、MCP 增强型全流程系统。

---

## 0. 一句话概览

ReviewFlow 是一个把“AI 辅助综述写作课程流程”工程化的项目。它把原流程拆成三类任务：

```text
AI：负责学术判断、分类、分析、写作指导、事实核查
本地代码：负责文件交接、批处理、校验、同步计划、MCP 编排、确定性执行
人工：负责学术把关、最终结构调整、事实确认、版权/访问授权判断
```

当前系统已经实现：

```text
06 文献章节分类 / section_classification
07 章节材料包生成 / section_material_pack
Zotero 本地库读取与本地写回包
Scopus / ScienceDirect / Elsevier API 连接
Unpaywall / Crossref DOI 解析
DOI 全文解析器与 library ops queue
本地 / 远程 Research MCP
Python 浅色 GUI
macOS SwiftUI 原生 GUI 骨架
Zotero 插件备用写回
VPS + WireGuard + Caddy 远程 MCP 网络方案
```

当前仍需继续验证和完善：

```text
Zotero 自动回写在用户真实中文界面下的稳定性
ChatGPT Connector 远程 MCP 工具发现与调用
publisher-specific adapters：Springer / Wiley / ACS / RSC / AAAS
institutional login / CARSI 浏览器回退
远程 MCP 认证与权限控制
完整 01-16 全流程 GUI 化
```

---

## 1. 项目设计边界

### 1.1 不能改变的原则

1. **AI 步骤仍由 AI 完成**  
   例如文献分类、核心贡献提炼、章节材料分析、段落大纲聚类、事实核查，不应改成本地规则算法。

2. **本地程序只做确定性工作**  
   例如生成上传包、合并 AI 输出、校验行数/编号/ZoteroKey、下载文件、生成写回计划、调起 Zotero 本地执行器。

3. **Zotero 本地库优先**  
   用户主要使用 Zotero 7 本地软件，项目应围绕本地 Zotero 工作，而不是强迫用户走 Zotero Web API。

4. **公网 MCP 默认只读或 proposal-only**  
   远程 AI 可以检索、分析、提出补文献/打标签/下载全文建议；真正写 Zotero 应通过本地受控执行器完成。

5. **全文数据库访问必须合法且受控**  
   DOI 解析器只应通过 OA、官方 API、机构授权访问、用户本地浏览器登录等方式获取全文。不要尝试绕过访问控制。

---

## 2. 原课程流程与 ReviewFlow 工程模块映射

| 课程流程 | 课程目标 | ReviewFlow 模块 | 当前状态 |
|---|---|---|---|
| 01 初步检索策略 | AI 生成 Scopus/WoS 检索式 | `search_strategy` 规划中 | 未实现 GUI/CLI |
| 02 文献获取 | Scopus 导出 RIS，导入 Zotero | `elsevier.client` / Zotero 导入 | Scopus API 已接入，Zotero 导入仍以用户操作为主 |
| 03 领域分析 | AI 分析综述趋势和选题 | 待开发 | 未实现 |
| 04 精准重检索 | 矩阵式检索，优化文献库 | `elsevier.client` + 未来检索任务包 | Scopus/ScienceDirect API 已接入 |
| 05 大纲生成 | AI 生成可执行大纲 | 待开发 | 当前使用用户上传 outline |
| 06 文献章节分类 | AI 将文献匹配到 x.x 子章节 | `reviewflow.step10` | 已实现 |
| 07 章节材料包 | 按章节筛选文献并让 AI 深度分析 | `reviewflow.step07` | 已实现 |
| 08 段落大纲 | AI 聚类论点，生成段落级大纲 | 待开发 | 未实现 |
| 09 段落写作与事实核查 | AI 写作指导 + 事实核查 | 待开发 | 未实现 |
| 10 引言/结论/摘要 | 特化 AI 工作流 | 待开发 | 未实现 |
| 11 配图 | AI 策略 + 人工/绘图 | 待开发 | 未实现 |
| 12 引用和 Word | RE 占位符、Zotero/CSL/Word | 待开发 | 未实现 |

---

## 3. 当前论文主题与测试材料

当前 demo 综述主题：

```text
Rationalizing and Designing Interfaces in All-Solid-State Batteries via a Data-Driven Multiscale Framework
```

当前大纲包含 7 个可分类子章节：

```text
2.1 固态电解质的高通量筛选
2.2 界面保护层与复合材料的智能设计
3.1 离子传输动力学与空间电荷效应
3.2 界面反应演化与化学稳定性
3.3 机械失效机制与枝晶生长调控
4.1 先进界面表征与结构分析
4.2 性能预测与制造工艺优化
```

当前文献库：

```text
274文献ku1_打标签.xlsx
```

关键列：

```text
相关性等级
number / 编号
Key / ZoteroKey
Title
Publication Year
Author
Publication Title
DOI
Abstract Note
```

其中 `Key` 是后续 Zotero 写回的核心定位字段。

---

## 4. 当前最新项目包

当前推荐继续开发的包：

```text
reviewflow_ai_review_project_bugfixes_autosync.zip
```

这个包是在以下能力上迭代而来：

```text
reviewflow_ai_review_project_fulltext_queue_localapi.zip
reviewflow_ai_review_project_ui_autosync.zip
```

当前最新修复点：

```text
1. Elsevier PDF 候选排序修复：优先 main.pdf，降低 am.pdf / mmc / object wrapper 优先级。
2. PDF 下载后增加 %PDF- 签名校验，无效则尝试下一个候选。
3. Zotero 自动同步 AppleScript 增加中英文菜单兼容。
4. MCP GUI 开关 public URL 与 transport 联动修复：streamable-http -> /mcp，sse -> /sse/。
5. library_ops resolve-doi --out 自动创建父目录。
```

---

## 5. 目录结构速览

```text
reviewflow_ai_review_project/
├── README.md
├── requirements.txt
├── requirements-mcp.txt
├── pyproject.toml
├── configs/
│   ├── config.example.yaml
│   ├── elsevier/elsevier.env.example
│   └── mcp/*.json / *.md
├── docs/
│   ├── architecture.md
│   ├── step06_single_upload_gpt_pro.md
│   ├── step07_section_material_pack.md
│   ├── research_mcp_zotero_elsevier.md
│   ├── fulltext_resolver_library_ops.md
│   └── bugfixes_2026-04-23.md
├── scripts/
│   ├── run_macos_gui.sh
│   ├── run_reviewflow_research_mcp.sh
│   ├── run_reviewflow_research_public_sse.sh
│   ├── run_reviewflow_research_local_http.sh
│   ├── run_reviewflow_research_public_http.sh
│   ├── run_reviewflow_library_ops_worker.sh
│   └── test_doi_resolver.sh
├── src/reviewflow/
│   ├── step10/              # 06 文献章节分类
│   ├── step07/              # 07 章节材料包
│   ├── gui/                 # Python 浅色 GUI
│   ├── zotero/              # Zotero local API / JS 写回 / auto apply
│   ├── mcp/                 # Zotero / Research MCP gateway
│   ├── elsevier/            # Scopus / ScienceDirect connector
│   ├── connectors/          # Zotero fulltext connector
│   ├── fulltext/            # DOI fulltext resolver / browser adapter
│   └── library_ops/         # proposal queue / execute / Zotero bundle
├── macos/ReviewFlowMac/     # SwiftUI 原生 GUI
├── zotero_plugin/           # Zotero 插件备用
├── dist/reviewflow-zotero-connector.xpi
└── runs/                    # demo 与运行产物
```

---

## 6. 安装与基础环境

### 6.1 Python 环境

```bash
cd reviewflow_ai_review_project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-mcp.txt
pip install -e .
```

验证 CLI：

```bash
reviewflow-step10 --help
reviewflow-step07 --help
reviewflow-elsevier --help
reviewflow-library-ops --help
```

如果出现 `command not found`：

```bash
source .venv/bin/activate
pip install -e .
command -v reviewflow-library-ops
```

### 6.2 `.env.local` 推荐配置

```bash
# ===== Zotero local =====
export ZOTERO_LOCAL_API="http://localhost:23119/api"
export ZOTERO_DATA_DIR="$HOME/Zotero"

# ===== Elsevier / Scopus / ScienceDirect =====
export ELSEVIER_API_KEY="你的 Elsevier Developer Portal API Key"
export ELSEVIER_INSTTOKEN="你的 Institutional Token"
export ELSEVIER_API_BASE="https://api.elsevier.com"

# ===== OA / DOI resolver =====
export UNPAYWALL_EMAIL="你的邮箱@example.com"
export CROSSREF_MAILTO="你的邮箱@example.com"

# ===== Browser fallback for CARSI / Institutional Login =====
export REVIEWFLOW_BROWSER_PROFILE_DIR="$HOME/.reviewflow/.reviewflow-playwright"
export REVIEWFLOW_BROWSER_CHANNEL="chrome"
```

加载：

```bash
source "$HOME/.reviewflow/.env.local"
```

浏览器回退如需 Playwright：

```bash
playwright install chromium
```

---

## 7. 06 / step10_section_classification

### 7.1 目标

将全库文献按大纲匹配到具体 x.x 子章节，并将 AI 分类结果写回 Zotero 标签体系。

### 7.2 输入文件

```text
inputs/outline.txt
inputs/library_tagged.xlsx
```

### 7.3 输出文件

```text
runs/step10_gpt_pro/upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md
runs/step10_gpt_pro/outputs/STEP06_FULL_RESULT.csv
runs/step10_gpt_pro/step10_ai_classification_merged.csv
runs/step10_gpt_pro/zotero_update_plan.json
runs/step10_gpt_pro/zotero_update_plan_local_apply.js
```

### 7.4 标准流程

```bash
reviewflow-step10 make-promptpack \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --outdir runs/step10_gpt_pro \
  --batch-size 50
```

上传给 GPT Pro：

```text
runs/step10_gpt_pro/upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md
```

GPT Pro 应输出：

```text
STEP06_FULL_RESULT.csv
```

合并：

```bash
reviewflow-step10 merge-ai \
  --inputs runs/step10_gpt_pro/outputs/STEP06_FULL_RESULT.csv \
  --out runs/step10_gpt_pro/step10_ai_classification_merged.csv
```

校验：

```bash
reviewflow-step10 validate-ai \
  --ai-table runs/step10_gpt_pro/step10_ai_classification_merged.csv \
  --outline inputs/outline.txt \
  --manifest runs/step10_gpt_pro/step06_manifest.json
```

生成 Zotero 本地写回包：

```bash
reviewflow-step10 sync-zotero \
  --mode local-api \
  --config config.yaml \
  --ai-table runs/step10_gpt_pro/step10_ai_classification_merged.csv \
  --out runs/step10_gpt_pro/zotero_update_plan.json
```

### 7.5 Zotero 同步模式

当前推荐：

```text
UI 一键同步 -> 自动生成 JS bundle -> macOS 自动注入 Zotero 执行
```

备用：

```text
Zotero 7 -> Tools / 工具 -> Developer / 开发者 -> Run JavaScript / 运行 JavaScript
手动执行 *_local_apply.js
```

插件备用：

```text
dist/reviewflow-zotero-connector.xpi
```

---

## 8. 07 / section_material_pack

### 8.1 目标

根据 06 分类表，为某个章节筛选直接/间接相关文献，生成 GPT Pro 章节材料分析包。

### 8.2 输入

```text
outline.txt
library_tagged.xlsx
step10_ai_classification_merged.csv
```

### 8.3 输出

以 `2.1` 为例：

```text
runs/section_materials/2.1/
├── SECTION_2.1_UPLOAD_TO_GPT_PRO.md
├── SECTION_2.1_UPLOAD_TO_GPT_PRO.zip
├── SECTION_2.1_manifest.json
├── SECTION_2.1_selection.csv
├── SECTION_2.1_papers.jsonl
├── SECTION_2.1_analysis_template.csv
└── outputs/SECTION_2.1_ANALYSIS_RESULT.csv
```

### 8.4 命令

```bash
reviewflow-step07 make-section-pack \
  --outline inputs/outline.txt \
  --library inputs/library_tagged.xlsx \
  --classification runs/step10_gpt_pro/step10_ai_classification_merged.csv \
  --section 2.1 \
  --outdir runs/section_materials \
  --max-papers 80 \
  --batch-size 50
```

合并 AI 输出：

```bash
reviewflow-step07 merge-section-ai \
  --inputs runs/section_materials/2.1/outputs/SECTION_2.1_ANALYSIS_RESULT.csv \
  --out runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv
```

校验：

```bash
reviewflow-step07 validate-section-ai \
  --analysis-table runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv \
  --manifest runs/section_materials/2.1/SECTION_2.1_manifest.json
```

---

## 9. Research MCP

### 9.1 MCP 设计

分两种场景：

```text
本地 MCP：给本机 GUI / Cursor / Claude Desktop / Codex 使用
远程 MCP：给 ChatGPT / GPT Pro / Deep Research 通过 HTTPS 使用
```

本地：

```bash
reviewflow-research-mcp --profile local --transport sse --host 127.0.0.1 --port 8020
```

远程 public profile：

```bash
reviewflow-research-mcp --profile public --transport sse --host 10.77.0.2 --port 8021
```

HTTP 模式：

```bash
reviewflow-research-mcp --profile public --transport streamable-http --host 10.77.0.2 --port 8021
```

对应 URL：

```text
sse             -> https://mcp.cayflower.top/sse/
streamable-http -> https://mcp.cayflower.top/mcp
```

### 9.2 当前 GUI 开关设计

当前最新版已经将 MCP 设置改成紧凑开关：

```text
本地 MCP [开关] [设置] [复制命令]
远程 MCP [开关] [设置] [复制命令/复制 Connector URL]
```

设置弹窗中配置：

```text
transport: sse / streamable-http
host
port
public URL
```

已修复：选择 HTTP 时 public URL 仍显示 `/sse/` 的问题。

### 9.3 远程网络架构

当前推荐网络架构：

```text
ChatGPT / GPT Pro
  ↓ HTTPS
VPS：Caddy / 443
  ↓ WireGuard 私网
Mac：10.77.0.2:8021 ReviewFlow Research MCP
  ↓
Zotero / Scopus / ScienceDirect / DOI resolver
```

Caddy health endpoint 已通过：

```text
https://mcp.cayflower.top/health
-> ReviewFlow MCP gateway is running.
```

Caddy 早期日志权限问题已定位为：

```text
/var/log/caddy/reviewflow-mcp.log permission denied
```

修复方式：

```bash
mkdir -p /var/log/caddy
touch /var/log/caddy/reviewflow-mcp.log
chown -R caddy:caddy /var/log/caddy
chmod 755 /var/log/caddy
chmod 644 /var/log/caddy/reviewflow-mcp.log
systemctl restart caddy
```

---

## 10. Elsevier / Scopus / ScienceDirect

### 10.1 当前已接入能力

```text
reviewflow-elsevier check-config
reviewflow-elsevier scopus-search
reviewflow-elsevier sciencedirect-search
reviewflow-elsevier sciencedirect-fulltext
```

### 10.2 测试命令

Scopus：

```bash
reviewflow-elsevier scopus-search \
  --query 'TITLE-ABS-KEY("all-solid-state battery" AND interface AND "machine learning")' \
  --count 5 \
  --out runs/connectors/scopus_test.csv \
  --raw-json runs/connectors/scopus_test_raw.json
```

ScienceDirect Search：

```bash
reviewflow-elsevier sciencedirect-search \
  --query '"all-solid-state battery" AND interface AND "machine learning"' \
  --count 5 \
  --out runs/connectors/sciencedirect_test.csv \
  --raw-json runs/connectors/sciencedirect_test_raw.json
```

ScienceDirect Fulltext：

```bash
reviewflow-elsevier sciencedirect-fulltext \
  --doi "10.1016/j.ensm.2024.103842" \
  --out runs/connectors/sd_fulltext_test.json
```

### 10.3 当前测试状态

```text
Scopus Search：已通过，样例返回 25 条。
ScienceDirect Search：已通过，样例返回 1253 条。
ScienceDirect Fulltext by DOI：已通过，10.1016/j.ensm.2024.103842 返回 XML 全文。
```

注意：Scopus 是跨出版社索引，命中 DOI 可能来自 Springer / Wiley / ACS / Elsevier 等；ScienceDirect 只覆盖 Elsevier 全文。

---

## 11. DOI 全文解析器与 library ops queue

### 11.1 设计目标

```text
DOI -> 自动判断最优获取路径
     -> OA 直接拿
     -> 有官方 TDM/API 就走官方接口
     -> 无官方接口但有机构登录，就调起本地浏览器 + CARSI/Institutional Login
     -> 成功后落地到 Zotero / 本地 PDF 库
     -> MCP 后续读取 Zotero 附件文本
```

### 11.2 当前支持路径

已接：

```text
Zotero local match
Unpaywall OA
Crossref fulltext / TDM links
Elsevier / ScienceDirect XML 与 PDF 候选
本地浏览器 fallback
```

尚未单独接 publisher adapter：

```text
Springer Nature 官方 API
Wiley TDM API
ACS TDM
RSC TDM
AAAS / Science publisher-specific API
```

当前这些非 Elsevier 出版社主要走：

```text
Unpaywall / Crossref / browser institutional login fallback
```

### 11.3 解析 DOI

```bash
reviewflow-library-ops resolve-doi \
  --doi "10.1007/s41918-026-00279-y" \
  --title "Inorganic Sodium Solid-State Electrolytes: Progress, Existing Issues, and Solutions Towards High-Performance all Solid-State Batteries" \
  --out runs/library_ops_queue/test_unpaywall_resolve.json
```

### 11.4 提议下载全文并挂 Zotero

```bash
reviewflow-library-ops propose-fulltext \
  --item-key C5RKRJZR \
  --doi "10.1016/j.ensm.2024.103842" \
  --title "Probing degradation at solid-state battery interfaces using machine-learning interatomic potential" \
  --publisher-hint elsevier \
  --target-tags "全文已补,候选补文献" \
  --queue-root runs/library_ops_queue
```

### 11.5 执行 queue plan

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/fulltext_fetch_*.json \
  --queue-root runs/library_ops_queue \
  --auto-apply-zotero
```

输出：

```text
runs/library_ops_queue/executions/<plan_id>/
├── execution_report.json
├── resolved.json
├── downloads/
├── local_apply_bundle.json
├── local_apply_bundle.js
└── RUN_IN_ZOTERO.md
```

### 11.6 当前已知 bug 与最新修复

已发现问题：

```text
invalid pdf header: b'<atta'
EOF marker not found
```

原因：旧版 resolver 错选 Elsevier `content/object/eid/...-am.pdf?httpAccept=*/*` 包装链接，保存成 `.pdf` 但内容不是 PDF。

最新修复：

```text
优先 main.pdf
下载后检查文件头必须为 %PDF-
无效则尝试下一个候选
降低 am.pdf / mmc / object wrapper 链接优先级
```

需要用户在最新版包中重新跑 `execute` 验证。

---

## 12. Zotero 写回与同步

### 12.1 当前策略

```text
Zotero Local HTTP API：读取、定位、检查
Zotero Local JavaScript API：真正写入标签、笔记、附件
Zotero 插件：备用入口
Zotero Web API：未来云端用户可选，不作为默认
```

### 12.2 自动同步

最新版 GUI 中：

```text
一键同步回 Zotero
执行并自动挂回 Zotero
```

实现思路：

```text
Python 生成 local_apply_bundle.js
macOS AppleScript 自动打开 Zotero Run JavaScript
粘贴脚本并执行
```

### 12.3 自动同步失败的历史问题

用户曾出现：

```text
System Events 遇到错误：不能获得 menu item "Developer" of menu "工具" ...
```

原因：AppleScript 没适配 Zotero 中文菜单路径。

最新修复：尝试多组菜单：

```text
Tools -> Developer -> Run JavaScript
工具 -> Developer -> Run JavaScript
工具 -> 开发者 -> 运行 JavaScript
Tools -> Run JavaScript
顶层 Developer -> Run JavaScript
```

仍需用户真实环境验证。

### 12.4 权限要求

macOS 自动注入需要：

```text
Zotero 7 正在运行
Terminal 或 ReviewFlow.app 有 Accessibility / 辅助功能 权限
```

失败时 fallback：

```text
手动打开 local_apply_bundle.js
Zotero -> Tools / 工具 -> Developer / 开发者 -> Run JavaScript
粘贴并执行
```

---

## 13. GUI 当前状态

### 13.1 Python 浅色 GUI

启动：

```bash
reviewflow-gui
```

### 13.2 macOS SwiftUI GUI

启动：

```bash
./scripts/run_macos_gui.sh
```

或：

```bash
open macos/ReviewFlowMac/Package.swift
```

### 13.3 当前已接入页面

```text
06 section_classification
07 section_material_pack
Research MCP 开关
Library ops / DOI 全文解析与补文献
```

### 13.4 已改 UI 点

```text
MCP 大块设置区 -> 紧凑滑动开关
设置 sse/http、端口、host、public URL 放到弹窗
06 Zotero API 框已移除
06 改为本地写回包 + 一键同步
```

---

## 14. 当前测试证据摘要

### 14.1 Scopus

测试查询：

```text
TITLE-ABS-KEY("all-solid-state battery" AND interface AND "machine learning")
```

结果：

```text
total_results = 25
```

结果中包含 Springer DOI `10.1007/s41918-026-00279-y`、Wiley DOI `10.1002/anie.202520479`、Elsevier DOI `10.1016/j.jechem.2025.08.058` 等，证明 Scopus 命中集为混合出版社。

### 14.2 ScienceDirect

测试查询：

```text
"all-solid-state battery" AND interface AND "machine learning"
```

结果：

```text
total_results = 1253
```

返回 Elsevier article API link、PII、DOI 等。

### 14.3 ScienceDirect Fulltext

DOI：

```text
10.1016/j.ensm.2024.103842
```

结果：

```text
content_type = text/xml;charset=UTF-8
```

返回题名、摘要、关键词、正文小节、图表说明、参考文献等 XML 全文。

### 14.4 Unpaywall / Crossref resolver

Springer DOI：

```text
10.1007/s41918-026-00279-y
```

结果：

```text
publisher = springer
recommended_route = crossref_fulltext_link
Unpaywall is_oa = true
Crossref 提供 application/pdf fulltext link
chosen_candidate = Springer PDF
```

### 14.5 Elsevier resolver

Elsevier DOI：

```text
10.1016/j.ensm.2024.103842
```

结果：

```text
publisher = elsevier
recommended_route = sciencedirect_api
local_match.zotero_key = C5RKRJZR
attachments = []
elsevier_payload_available = true
```

旧版错误：chosen_candidate 选中 `am.pdf?httpAccept=*/*`，导致非 PDF 内容被保存为 PDF。最新版已修复候选排序。

### 14.6 Library ops execute

旧版执行结果：

```text
execution bundle 已生成
下载文件路径已生成
local_apply_bundle.js 已生成
auto_apply_ok = false
```

失败原因：AppleScript 找不到中文 Zotero 菜单中的 Developer 项。最新版已针对中英文菜单修复，但用户仍需重新验证。

---

## 15. 远程 MCP 接 ChatGPT Connector

### 15.1 Authentication

当前个人测试阶段：

```text
No Authentication
```

前提：

```text
公网 MCP 只读或 proposal-only
不暴露真实写 Zotero 工具
不暴露 API key
不暴露任意文件读取
不 dump 全文全文
```

### 15.2 URL 对应关系

```text
transport = sse
Connector URL = https://mcp.cayflower.top/sse/

transport = streamable-http
Connector URL = https://mcp.cayflower.top/mcp
```

### 15.3 验证顺序

不要先直接问 GPT。应按顺序：

```text
1. Zotero Local API 测试
2. 本地 MCP Inspector 测试
3. VPS -> Mac 10.77.0.2:8021 测试
4. https://mcp.cayflower.top/health 测试
5. ChatGPT Draft Connector Refresh 工具列表
6. ChatGPT 会话中显式调用 status / zotero_search
```

### 15.4 常见错误

```text
POST /mcp 400 Invalid Content-Type: application/octet-stream
```

可能原因：

```text
transport 与 URL 不匹配
服务端只接受 application/json，未兼容 ChatGPT MCP 请求方式
```

`.well-known/oauth-* 404`：

```text
ChatGPT 尝试 OAuth discovery，但当前服务未实现 OAuth。个人测试应选 No Authentication。
```

---

## 16. 安全边界

### 16.1 严禁暴露

```text
Zotero Local API 23119
Mac 8021 原始端口
Elsevier API key
Institutional token
学校登录 cookies
任意本地文件读取工具
Zotero 删除/移动/批量修改工具
整篇商业全文 dump 工具
```

### 16.2 公网 MCP 建议工具

允许：

```text
status
zotero_search
zotero_fetch_summary
zotero_pdf_snippet
scopus_search
sciencedirect_search
resolve_fulltext
propose_fulltext_fetch
propose_tag_update
propose_ingest_candidate
```

不允许默认开放：

```text
commit_tag_update
commit_fulltext_fetch
attach_pdf_to_item
zotero_delete
shell_command
read_any_file
show_env
show_api_key
```

### 16.3 未来认证路线

短期：

```text
No Authentication + 只读/proposal-only + 私有域名 + 日志 + 用完关闭
```

中期：

```text
OAuth / mTLS / IP allowlist / approval queue
```

长期：

```text
public profile 与 local profile 完全隔离
远程只生成 proposal
本地 worker 负责 commit
```

---

## 17. 后续开发路线

### 17.1 立刻要做

1. 用最新 `reviewflow_ai_review_project_bugfixes_autosync.zip` 覆盖旧项目。
2. 重新执行 Elsevier plan，确认下载为有效 `main.pdf`。
3. 验证 `--auto-apply-zotero` 在 Zotero 中文界面下是否成功。
4. 若仍失败，改进 AppleScript 菜单发现逻辑，或改为更稳的插件/本地 socket 写入。
5. 测本地 MCP：`status`、`zotero_search`、`zotero_fetch`。
6. 测远程 MCP：ChatGPT Connector Refresh 工具列表。

### 17.2 下一阶段功能

```text
publisher adapters:
  springer_adapter
  wiley_adapter
  acs_adapter
  rsc_adapter
  aaas_adapter

browser institutional login:
  持久化 Playwright profile
  DOI landing page -> institution login -> PDF download
  下载确认 + 文件类型校验

library ops:
  queue dashboard
  proposal approval GUI
  rollback / undo report
  duplicate DOI 检查
  attachment version preference

MCP hardening:
  public profile 工具白名单
  max_chars / max_results / per-call timeout
  no fulltext dump
  audit log
  OAuth / mTLS

workflow expansion:
  01 search strategy
  02 Scopus/WoS query execution
  03 AI field analysis package
  04 outline generation
  08 paragraph outline
  09 fact checking
  10 intro/conclusion/abstract
  11 figures
  12 references / Word
```

---

## 18. 给后续智能体的交接提醒

### 18.1 先读这些文件

```text
README.md
docs/fulltext_resolver_library_ops.md
docs/research_mcp_zotero_elsevier.md
docs/step06_single_upload_gpt_pro.md
docs/step07_section_material_pack.md
docs/bugfixes_2026-04-23.md
src/reviewflow/fulltext/resolver.py
src/reviewflow/library_ops/executor.py
src/reviewflow/zotero/macos_auto_apply.py
src/reviewflow/mcp/research_gateway.py
```

### 18.2 不要做的事

```text
不要把 AI 分类改成本地算法分类
不要把公网 MCP 直接开放真实 Zotero 写权限
不要直接写 zotero.sqlite
不要把 .env.local 打包给别人
不要把 ScienceDirect 全文默认整篇发给远程模型
不要把 Zotero 23119 暴露到公网
不要把 Terminal 权限问题误判为 Zotero 数据问题
```

### 18.3 开发时优先验证

每次改完都跑：

```bash
python -m compileall src
reviewflow-step10 --help
reviewflow-step07 --help
reviewflow-library-ops --help
reviewflow-elsevier --help
```

关键 smoke tests：

```bash
reviewflow-library-ops resolve-doi \
  --doi "10.1007/s41918-026-00279-y" \
  --out runs/library_ops_queue/test_resolve_springer.json

reviewflow-library-ops resolve-doi \
  --doi "10.1016/j.ensm.2024.103842" \
  --out runs/library_ops_queue/test_resolve_elsevier.json
```

---

## 19. 当前已知风险

1. **Zotero 自动写回依赖 macOS GUI 自动化**  
   易受语言、菜单结构、系统权限影响。长期更稳方案可能是 Zotero 插件监听本地文件/端口，由 ReviewFlow GUI 调用插件执行。

2. **Elsevier PDF 候选需要持续测试**  
   不同文章的附件结构不同，需确保 `main.pdf` 优先与 `%PDF-` 校验持续有效。

3. **Institutional browser fallback 非确定性强**  
   不同出版社页面结构、学校登录流程、CARSI 页面都可能不同，需要 best-effort + 人工确认。

4. **远程 MCP 认证尚未生产化**  
   当前只适合个人测试，不适合长期开放写权限。

5. **SwiftUI GUI 未在真实 macOS 环境完整验收**  
   代码已打包，但需本地 Xcode/Swift 运行验证。

---

## 20. 推荐交接方式

给新智能体或线下开发者时，建议提供：

```text
1. 本文档
2. 最新项目包 reviewflow_ai_review_project_bugfixes_autosync.zip
3. 不含密钥的 .env.local.example
4. 当前测试 JSON：
   - scopus_test_raw.json
   - sciencedirect_test_raw.json
   - sd_fulltext_test.json
   - test_unpaywall_resolve.json
   - test_elsevier_resolve.json
   - execution_report.json
5. 当前 demo 输入：
   - outline(1).txt
   - 274文献ku1_打标签.xlsx
```

不要提供：

```text
.env.local
Elsevier API key
Institutional Token
学校账号/cookies
Zotero 私有数据库文件
```

---

## 21. 当前任务优先级建议

最高优先级：

```text
A. 验证最新版 bugfix 包能否正确下载 main.pdf。
B. 验证 GUI 一键同步能否真正把 PDF 附件挂到 C5RKRJZR。
C. 验证 Zotero MCP 能否读取该附件文本。
D. 验证远程 ChatGPT Connector 能否调用 zotero_search。
```

第二优先级：

```text
E. 完善 publisher adapters。
F. 完善 proposal queue GUI。
G. 加强 public MCP 权限与日志。
```

第三优先级：

```text
H. 继续实现 08 段落大纲。
I. 继续实现 09 事实核查。
J. 实现 01-05 前置流程。
```

---

## 22. 给后续智能体的最短启动提示词

```text
你正在接手 ReviewFlow 项目。请先阅读 reviewflow_project_handoff.md。
项目是一个 AI 辅助综述写作系统，核心边界是：AI 做分类/分析/写作判断，本地代码做文件交接/校验/同步/下载，人工做最终学术把关。
当前最新包是 reviewflow_ai_review_project_bugfixes_autosync.zip。
重点模块包括 step10、step07、research MCP、Elsevier connector、fulltext resolver、library ops queue、Zotero local JS writeback、GUI。
不要直接暴露 Zotero Local API 到公网，不要直接写 zotero.sqlite，不要把公网 MCP 默认赋予真实写权限。
当前最优先任务是验证 fulltext queue：正确下载 Elsevier main.pdf，自动挂回 Zotero 条目 C5RKRJZR，并通过 MCP 读取附件文本。
```
