# macOS 原生应用 UI 设计说明

## 目标

ReviewFlow 的 GUI 不只是“给脚本加按钮”，而是要让用户清楚看到每一步的文件流：本步要准备哪些输入文件，本步会生成哪些输出文件，以及这些输出如何成为下一步输入。

## 信息架构

```text
Window
├── Sidebar：12 个综述流程步骤
├── Detail：当前步骤主操作区
│   ├── Step Header：步骤名、目的、状态
│   ├── Flow Strip：输入 → GPT Pro → 本地 → Zotero
│   ├── Segmented Control：任务包 / AI 输出 / Zotero / 日志
│   └── Form：文件路径、参数、操作按钮
└── Inspector：输入文件、输出文件、AI/本地/人工分工
```

## macOS 原生组件映射

| 设计目标 | SwiftUI / AppKit 组件 |
|---|---|
| 流程导航 | `NavigationSplitView` + `List(.sidebar)` |
| 当前步骤操作 | `Form(.grouped)` + `Section` |
| 文件路径 | `TextField` + `NSOpenPanel` / `NSSavePanel` |
| 常用操作 | Window `ToolbarItemGroup` |
| 右侧说明面板 | Inspector-style trailing panel |
| 状态提示 | `ProgressView`、状态胶囊、运行日志 |
| macOS 浅色观感 | `windowBackgroundColor`、`.bar`、系统字体、系统图标 |

## Step 06 交互流程

### 1. 任务包

用户选择：

```text
outline.txt / outline.md
library_tagged.xlsx / csv
batch size
任务包输出目录
```

点击“生成 GPT Pro 单次上传包”后，本地调用：

```bash
reviewflow-step06 make-promptpack ...
```

优先上传：

```text
upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md
```

### 2. AI 输出

用户把 GPT Pro 单次下载结果保存为：

```text
outputs/STEP06_FULL_RESULT.csv
```

GUI 调用：

```bash
reviewflow-step06 merge-ai ...
reviewflow-step06 validate-ai ...
```

### 3. Zotero 写回

当前 06 的轻量写回默认使用 Zotero Web API。GUI 的项目设置中填写 User ID / Group ID 和 API Key 后，`一键同步回 Zotero` 会直接写入标签和子笔记，并生成：

```text
zotero_plan/zotero_web_api_sync_report.csv
```

API Key 不写入 `config.yaml`；GUI 只通过当前进程环境变量传给写回命令。

若需要纯本地备用包，GUI 仍可生成：

```text
zotero_plan/zotero_update_plan.json
zotero_plan/zotero_update_plan_preview.html
zotero_plan/zotero_update_plan_report.csv
```

然后用户可在 Zotero 7 中用 ReviewFlow Zotero Connector 插件导入 JSON，或运行同目录的 `*_local_apply.js`。

## 章节初稿写作 UI

06 之前属于整体文献库准备；06 同步完成后，左侧工作流进入 `07-09 章节初稿写作 section_drafting`。macOS GUI 不再把 07/08/09 拆成三个侧边栏步骤，而是在一个 section 工作区内显示：

```text
选择章节/生成工作区 → 本节写作流程 → 本节进度/审查 → 日志
```

补文献/全文执行器和兼容材料包不再作为普通章节写作页签显示；需要时通过 CLI / 高级工具处理。

用户先选择具体章节号，例如 `2.1`，生成 `runs/stage4_sections/2.1/`，然后复制提示词给 AI。AI 执行时先选择 remote_mcp、local_mcp 或 local_directory：MCP 路线通过 `stage4_*` 白名单工具写入 `REVIEWFLOW_STAGE4_ROOT`；本地目录路线只能编辑真实 workspace 白名单文件并刷新进度。推荐主线是线上 AI 产出 A/B/C0，合并后本地 AI 在 Step 8 只做证据闭环（[ONLINE_SUPP]、Zotero、全文、标签、引用归一化），Step 9 才写 C 逐段初稿。ScienceDirect/Elsevier 全文优先 MCP/API，浏览器只作为失败后的 fallback。所有文件供人工审查，并由“本节进度/审查”页签集中打开。
