# ReviewFlowMac — macOS 原生 SwiftUI 前端

这个目录提供一个 **macOS 原生 SwiftUI GUI**，用于驱动 ReviewFlow 的本地 Python 后端。它不替代 GPT Pro / Deep Research 的判断能力，只把文件选择、任务包生成、AI 输出合并、校验和 Zotero 同步做成 Mac App 式操作。

## 运行方式

在项目根目录先安装 Python 后端：

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

然后启动 SwiftUI GUI：

```bash
cd macos/ReviewFlowMac
swift run ReviewFlowMac
```

也可以构建可双击的 `.app`：

```bash
scripts/build_macos_app.sh
open macos/ReviewFlowMac/.build/ReviewFlowMac.app
```

也可以直接用 Xcode 打开：

```bash
open Package.swift
```

在 Xcode 中选择 `ReviewFlowMac` scheme，点击 Run 即可。首次启动后，应用会自动向上查找包含 `pyproject.toml` 和 `src/reviewflow` 的项目根目录；如果没有识别成功，可在菜单 `ReviewFlow > 打开项目目录…` 手动选择项目根目录。

## 环境变量与项目目录

macOS App 和 helper scripts 统一读取机器级环境文件：

```text
~/.reviewflow/.env.local
```

Playwright 持久浏览器 profile 默认放在：

```text
~/.reviewflow/.reviewflow-playwright
```

推荐把所有机器本地密钥和本地 session 默认值都放到 `~/.reviewflow/.env.local`，例如 `ELSEVIER_API_KEY`、`ELSEVIER_INSTTOKEN`、`ZOTERO_API_KEY`、`REVIEWFLOW_STAGE4_WRITE_TOKEN`、`REVIEWFLOW_BROWSER_PROFILE_DIR`。每个项目自己的运行文件、`runs/` 和 Stage4 工作区仍放在所选项目根目录下。

## 部署到其他 Mac

开发版 `.app` 只包含 SwiftUI 前台，仍依赖当前项目目录里的 Python 后端。要给其他 Mac 使用，推荐生成 portable app：

```bash
scripts/build_macos_app.sh --portable --configuration release
```

输出：

```text
/Applications/ReviewFlow.app
```

从现在起 portable 发布默认只维护 `/Applications/ReviewFlow.app`，`dist/ReviewFlow.app` 不再作为更新目标；如果临时需要输出到 `dist` 或其他目录，用 `--output` 显式指定。

portable app 会把这些内容打进 bundle：

```text
Contents/MacOS/ReviewFlowMac
Contents/Resources/reviewflow-backend/
Contents/Resources/reviewflow-backend/reviewflow-python/
```

默认的 portable build 会使用 `uv` 在 app 内安装一份独立 Python runtime，并把 ReviewFlow 后端依赖装入 bundle；本机 `/Applications/ReviewFlow.app` 更新默认不再下载/内置 Playwright Chromium，浏览器 fallback 会优先使用本机 Chrome 或已有 Playwright 浏览器缓存。若只是本机开发调试，可显式使用普通 venv：

```bash
scripts/build_macos_app.sh --portable --python-runtime venv --configuration release
```

敏感与本地内容不会被打包：`~/.reviewflow/.env.local`、`~/.reviewflow/.reviewflow-playwright`、`config.yaml`、`runs/`、Zotero 数据库、cookies、下载 PDF。首次在新机器上运行时，用户仍需要配置自己的工作目录、`~/.reviewflow/.env.local`、Zotero 7 和机构访问环境。

如果临时需要做一个完全自带浏览器的可搬运包，可用：

```bash
scripts/build_macos_app.sh --portable --with-playwright-browsers --configuration release
```

推荐的本机发布打包命令仍是 `scripts/build_macos_app.sh --portable --configuration release`。脚本会把当前 `src/reviewflow` 后端打进 bundle，因此 Stage4 的 `stage4_*` MCP 文件写回工具也会随 app 一起打包；portable build 结束前会 smoke test `reviewflow.step07.cli`、`reviewflow.mcp.research_gateway` 和 `reviewflow.library_ops.cli`。只有显式使用 `--with-playwright-browsers` 时才会额外校验 bundled Chromium 路径。

## 当前接入的功能

Stage4 的“人工审查”页会在合并线上 AI 输出并刷新进度后，直接显示 `05_audit/evidence_closure_todo_register.csv`。全文待办可以直接点“补PDF”，app 会校验该文件不是 Supporting Information / Supplementary Material / ESI / MMC，再通过 Zotero 本地 JS 挂回对应条目，并把 `fulltext_request_register.csv` 更新为 `manual_pdf_attached_needs_ai_read`。补文献/Zotero 同步待办可以点“同步文献”，用于登记用户已经在远端 Zotero 去重、入库、打章节标签并写入 `AI章节分类记录`。这些入口最终都刷新并核销同一张证据闭环待办表；PDF 到位只表示等待本地 AI 读取 Zotero PDF text，仍需调用 `stage4_mark_fulltext_used` 后才真正闭环。

已接入 Step 06 `section_classification`：

1. 选择 `outline.txt / outline.md` 和 `library_tagged.xlsx / csv`
2. 生成 GPT Pro 单次上传任务包 `STEP06_FULL_UPLOAD_TO_GPT_PRO.md`
3. 把该文件上传给 GPT Pro / Deep Research 分类
4. 下载并保存 AI 输出到 `outputs/STEP06_FULL_RESULT.csv`
5. 合并与校验 AI 输出
6. 在项目设置中填写 Zotero Web API User ID / API Key
7. 通过 Web API 写入标签和笔记，并生成同步报告

当前 06 的默认轻量写回使用 Zotero Web API。API Key 不写入 `config.yaml`；本地 JS / 插件写回包仍保留为备用。

## GUI 设计原则

- 左侧使用 macOS 常见 Sidebar，用于完整流程导航。
- 右侧主工作区使用 `Form`、`GroupBox`、`Picker(.segmented)` 来组织当前步骤操作。
- 顶部 Toolbar 放置当前步骤最常用动作。
- 右侧 Inspector 显示当前步骤的输入文件、输出文件和 AI / 本地 / 人工分工。
- 文件选择使用 macOS 原生 `NSOpenPanel` / `NSSavePanel`。
- 命令执行通过 `Process` 调用本地 Python CLI，不在 SwiftUI 中重写业务逻辑。

## 07-09 章节初稿写作 support

The native macOS UI now groups Stage4 writing as `07-09 章节初稿写作 section_drafting` instead of exposing old 07/08/09 sidebar steps.

Use it after Step 06 has produced `step06_ai_classification_merged.csv`:

1. Select `07-09 章节初稿写作 section_drafting` in the sidebar.
2. Choose `outline`, `library_tagged.xlsx/csv`, and the Step 06 merged classification table.
3. Enter a target section such as `2.1`.
4. Generate the section workspace under `runs/stage4_sections/2.1/`.
5. Copy the AI master prompt to a local or remote AI that can access ReviewFlow Research MCP.
6. If MCP exposes `stage4_*` tools, AI can directly write A/B/C outputs to `03_outputs/`, paragraph drafts to `03_outputs/09_paragraphs/`, audit records to `05_audit/`, and Zotero writeback plans to `06_zotero_writeback/`.
7. Refresh this section's progress, review local audit files, then continue to the next section.

Old `section_material_pack` remains available from CLI as a compatibility fallback for no-MCP scenarios.

## Library ops watcher

The top MCP panel also includes an **自动同步 Watcher** row. This starts and stops the local `reviewflow-library-ops watch` process from the GUI.

- The **本地 MCP** and **远程 MCP** toolbar icons start/stop `reviewflow.mcp.research_gateway` using the current MCP settings.
- MCP output is written to the app run log, and the app stops MCP child processes when it quits.
- MCP remains the read/propose channel for online AI, and Stage4 `stage4_*` tools can safely write back only to the current section workspace.
- The watcher is the local write executor that consumes `runs/library_ops_queue/plans/*.json`.
- By default it requires the target Zotero collection, e.g. `APRreview`, ignores plans that existed before startup, and auto-applies generated Zotero JS locally.
- Use the settings button to change queue root, target collection, polling interval, browser fallback, and auto-apply behavior.
