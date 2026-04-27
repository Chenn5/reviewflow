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

## 后续扩展

下一步应接入 Step 07 `section_material_builder`。它会读取 `step06_ai_classification_merged.csv` 或 Zotero 标签，为每个章节导出写作材料包。GUI 层面只需增加一个新步骤页签，不需要改变整体信息架构。
