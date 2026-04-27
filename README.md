# ReviewFlow AI Review Project

这是一个用于复刻“AI 辅助综述写作全流程”的工程项目骨架。

项目原则：**AI 步骤仍由 AI 完成，机械自动化步骤用本地代码替代，人工判断仍保留。**

项目初衷与长期边界见：`docs/project_vision.md`。后续开发以 `AI_review_workflow_guidance.md` 作为流程源文档；每实现一个新步骤，先回到该文件对应章节确认输入、输出、AI 职责、本地代码职责和人工复核点。

当前已实现重点：

```text
Step 06 / section_classification
AI：GPT Pro / Deep Research 完成文献章节分类
Python：生成单次上传任务包、导入/合并/校验 AI 表格、同步 Zotero
Zotero Web API：默认写回 tags + notes；本地 JS / 插件保留为备用

Step 07 / section_material_pack
Python：按章节筛选直接/间接文献并生成单章节 GPT Pro 素材分析包
AI：GPT Pro 分析每篇文献如何支撑目标章节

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

上传给 GPT Pro：

```text
runs/section_classification/upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md
```

GPT Pro 应输出：

```text
STEP06_FULL_RESULT.csv
```

放到：

```text
runs/section_classification/outputs/STEP06_FULL_RESULT.csv
```

合并：

```bash
reviewflow-step06 merge-ai \
  --inputs runs/section_classification/outputs/STEP06_FULL_RESULT.csv \
  --out runs/section_classification/step06_ai_classification_merged.csv
```

校验：

```bash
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

本地备用包可在 Zotero 7 中通过 `Tools / 工具 → Developer → Run JavaScript` 执行同目录的 `zotero_update_plan_local_apply.js`。

ReviewFlow Connector 插件仍保留为备用入口。

## 3. Step 07：章节材料包生成

为 2.1 生成材料包：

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

上传给 GPT Pro：

```text
runs/section_materials/2.1/SECTION_2.1_UPLOAD_TO_GPT_PRO.md
```

GPT Pro 应输出：

```text
SECTION_2.1_ANALYSIS_RESULT.csv
```

放入：

```text
runs/section_materials/2.1/outputs/
```

合并与校验：

```bash
reviewflow-step07 merge-section-ai \
  --inputs runs/section_materials/2.1/outputs/SECTION_2.1_ANALYSIS_RESULT.csv \
  --out runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv

reviewflow-step07 validate-section-ai \
  --analysis-table runs/section_materials/2.1/SECTION_2.1_analysis_merged.csv \
  --manifest runs/section_materials/2.1/SECTION_2.1_manifest.json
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
cp configs/elsevier/elsevier.env.example .env.local
# 编辑 .env.local，填入 API key、insttoken、Zotero data dir
source .env.local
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
./scripts/open_ngrok_tunnel.sh 8020
```

ChatGPT Connector 模板：

```text
configs/mcp/chatgpt_reviewflow_research_public_connector_template.md
```

详细文档：

```text
docs/research_mcp_zotero_elsevier.md
docs/step07_with_research_mcp.md
docs/elsevier_connector_notes.md
```

## 6. Research MCP 的使用边界

```text
适合：
- GPT Pro 查询本地 Zotero 文献、摘要、标签、笔记
- 摘要不足时读取本地 Zotero PDF 文本片段
- 章节支撑文献不足时检索 Scopus / ScienceDirect
- 获取 ScienceDirect 有权限全文片段用于事实核查

不适合：
- 直接写回 Zotero
- 删除 / 移动 / 合并文献
- 绕过机构权限下载全文
- 长期裸露公网无鉴权 MCP
```

批量写回 Zotero 继续使用：

```text
zotero_update_plan.json + ReviewFlow Zotero Connector.xpi
```

## 7. 参考资料文件流

```text
06：全库文献 → 章节分类 → Zotero 标签
07：某章节文献 → 逐篇素材分析
08：章节素材 → 段落大纲和论点聚类
MCP：为 07 以后提供 Zotero/PDF/Scopus/ScienceDirect 查询增强
```


## Zotero 同步

默认同步模式已改为 **Web API 优先**：

- 读取与状态检查：Zotero 7 Local HTTP API
- 默认轻量写回：Zotero Web API（标签、子笔记）
- 本地 JS / 插件：保留为备用入口

Step 06 运行后，会生成：

- `zotero_web_api_sync_report.csv`

本地备用模式还会生成：

- `zotero_update_plan.json`
- `zotero_update_plan_preview.html`
- `zotero_update_plan_report.csv`
- `zotero_update_plan_local_apply.js`
- `zotero_update_plan_run_in_zotero.md`

## Research MCP

已支持 **local / public** 两种 profile：

- `local`：本机使用，默认 `127.0.0.1:8020`
- `public`：远程使用，建议经 VPS + WireGuard + HTTPS 入口暴露

两种 profile 都保留只读检索能力；当前写库相关能力默认以 **proposal plan** 形式落盘到 `runs/library_ops_queue/`。


## 6. DOI 全文解析器 + 本地 library ops queue

这版新增了：

```text
远程 AI / 本地 AI
  ↓ 通过 MCP 生成 proposal plan
runs/library_ops_queue/plans/*.json
  ↓
本地执行器 reviewflow-library-ops execute
  ↓
DOI resolver
  ├── 先查本地 Zotero 是否已有 PDF
  ├── 再查 Unpaywall OA 位置
  ├── 再查 Crossref full-text links / TDM links
  ├── Elsevier / ScienceDirect 优先走官方 API
  └── 其他出版社回退到本地浏览器 + institutional login
  ↓
下载全文并生成 local_apply_bundle.js
  ↓
Zotero 7 Local JavaScript API
  ├── 复用已有条目，或新建父条目
  ├── 加 tag / note
  └── 把 PDF 挂到对应 Zotero 条目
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
  --plan runs/library_ops_queue/plans/fulltext_fetch_*.json
```

批量执行 pending：

```bash
./scripts/run_reviewflow_library_ops_worker.sh
```

详细说明见：

```text
docs/fulltext_resolver_library_ops.md
docs/fulltext_browser_login_download.md
```

本地浏览器全文测试示例：

```bash
reviewflow-library-ops browser-login \
  --publisher wiley \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"

reviewflow-library-ops browser-download \
  --doi "10.1002/anie.202520479" \
  --publisher-hint wiley \
  --out-dir runs/library_ops_queue/browser_download_tests \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR"
```

ACS/Wiley 等需要人机验证或机构登录时，推荐启动约定好的 ReviewFlow 浏览器会话。用户本人在这个窗口里登录各出版社/机构账号，后续下载和执行 plan 都复用它：

```bash
reviewflow-library-ops browser-session start \
  --browser-profile-dir "$REVIEWFLOW_BROWSER_PROFILE_DIR" \
  --browser-channel chrome \
  --cdp-port 9224 \
  --open-logins

reviewflow-library-ops browser-session open-doi \
  --doi "10.1021/jacs.6c00787" \
  --publisher acs

reviewflow-library-ops browser-attach-download \
  --doi "10.1021/jacs.6c00787" \
  --publisher-hint acs \
  --out-dir runs/library_ops_queue/browser_download_tests/acs_jacs_6c00787 \
  --cdp-url "${REVIEWFLOW_BROWSER_CDP_URL:-http://127.0.0.1:9224}"
```

已有 plan 时可用同一个窗口执行并挂回 Zotero：

```bash
reviewflow-library-ops execute \
  --plan runs/library_ops_queue/plans/<plan>.json \
  --queue-root runs/library_ops_queue \
  --prefer-browser \
  --use-browser-session \
  --auto-apply-zotero
```
