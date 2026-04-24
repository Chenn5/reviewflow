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

也可以直接双击 / 用 Xcode 打开：

```bash
open Package.swift
```

在 Xcode 中选择 `ReviewFlowMac` scheme，点击 Run 即可。首次启动后，应用会自动向上查找包含 `pyproject.toml` 和 `src/reviewflow` 的项目根目录；如果没有识别成功，可在菜单 `ReviewFlow > 打开项目目录…` 手动选择项目根目录。

## 当前接入的功能

已接入 Step 06 `section_classification`：

1. 选择 `outline.txt / outline.md` 和 `library_tagged.xlsx / csv`
2. 生成 GPT Pro 单次上传任务包 `STEP06_FULL_UPLOAD_TO_GPT_PRO.md`
3. 把该文件上传给 GPT Pro / Deep Research 分类
4. 下载并保存 AI 输出到 `outputs/STEP06_FULL_RESULT.csv`
5. 合并与校验 AI 输出
6. 生成 Zotero 本地插件写回计划 `zotero_update_plan.json`
7. 在 Zotero 7 插件中预览并写入标签和笔记

当前 06 不需要 Zotero API Key、library_id 或 Web API。`config.yaml` 仅用于控制标签前缀、低置信度阈值、笔记标题和列名映射。

## GUI 设计原则

- 左侧使用 macOS 常见 Sidebar，用于完整流程导航。
- 右侧主工作区使用 `Form`、`GroupBox`、`Picker(.segmented)` 来组织当前步骤操作。
- 顶部 Toolbar 放置当前步骤最常用动作。
- 右侧 Inspector 显示当前步骤的输入文件、输出文件和 AI / 本地 / 人工分工。
- 文件选择使用 macOS 原生 `NSOpenPanel` / `NSSavePanel`。
- 命令执行通过 `Process` 调用本地 Python CLI，不在 SwiftUI 中重写业务逻辑。

## Step 07 support

The native macOS UI now includes Step 07 `section_material_pack`.

Use it after Step 06 has produced `step06_ai_classification_merged.csv`:

1. Select Step 07 in the sidebar.
2. Choose `outline`, `library_tagged.xlsx/csv`, and the Step 06 merged classification table.
3. Enter a target section such as `2.1`.
4. Generate the section material pack.
5. Upload `SECTION_2.1_UPLOAD_TO_GPT_PRO.md` to GPT Pro and paste the copied instruction.
6. Put `SECTION_2.1_ANALYSIS_RESULT.csv` into the `outputs` folder.
7. Merge and validate the result. The merged table becomes Step 08 input.

## Library ops watcher

The top MCP panel also includes an **自动同步 Watcher** row. This starts and stops the local `reviewflow-library-ops watch` process from the GUI.

- MCP remains the read/propose channel for online AI.
- The watcher is the local write executor that consumes `runs/library_ops_queue/plans/*.json`.
- By default it requires the target Zotero collection, e.g. `APRreview`, ignores plans that existed before startup, and auto-applies generated Zotero JS locally.
- Use the settings button to change queue root, target collection, polling interval, browser fallback, and auto-apply behavior.
