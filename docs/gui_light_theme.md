# ReviewFlow 浅色主题 GUI 使用说明

## 定位

这个 GUI 是本地工作流管理器，不是“自动写论文”的程序。它的职责是：

1. 告诉用户每一步需要准备哪些输入文件；
2. 告诉用户本步会产出哪些文件，并会作为下一步输入；
3. 把原流程中机械性程序替换成本地 Python 代码；
4. 保留 AI 步骤由 GPT Pro / Deep Research 完成；
5. 保留人工学术判断和最终复核。

## 启动方式

在项目根目录运行：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
reviewflow-gui
```

Windows PowerShell：

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
reviewflow-gui
```

也可以不安装入口命令，直接运行：

```bash
PYTHONPATH=src python -m reviewflow.gui.app
```

Windows PowerShell：

```powershell
$env:PYTHONPATH="src"
python -m reviewflow.gui.app
```

## 当前可执行模块

当前 GUI 已完整接入 `section_classification`：

1. 生成 GPT Pro 单次上传任务包；
2. 接收 GPT Pro 输出的 `STEP06_FULL_RESULT.csv`；
3. 合并 AI 分类结果；
4. 校验章节号、编号、ZoteroKey 和任务完整性；
5. 生成 Zotero 本地插件写回计划；
6. 由 Zotero 7 插件预览并写入标签与子笔记。

## 文件流

输入：

- `outline.txt` / `outline.md`
- `library_tagged.xlsx` / `library_tagged.csv`
- GPT Pro 输出的 `STEP06_FULL_RESULT.csv`
- `config.yaml`，可选，只控制标签和笔记规则

输出：

- `upload_to_gpt/STEP06_FULL_UPLOAD_TO_GPT_PRO.md`
- `outputs/STEP06_FULL_RESULT.csv`
- `step06_ai_classification_merged.csv`
- `zotero_plan/zotero_update_plan.json`
- `zotero_plan/zotero_update_plan_preview.html`
- `zotero_plan/zotero_update_plan_report.csv`
- Zotero 中的 `#x.x` / `##x.x` 标签和 `AI章节分类记录` 子笔记

## 后续扩展建议

GUI 后续应继续按同一范式扩展：每个步骤都有固定的 `inputs -> AI task -> local processing -> outputs -> next inputs` 文件流。

推荐下一步实现：

- 章节材料包生成器：读取分类表或 Zotero 标签，按章节导出写作材料；
- 段落大纲任务包生成器：按章节材料生成 GPT Pro 论点聚类任务；
- 事实核查工作台：逐句核查表、修改状态、证据追踪；
- Scopus / WoS connector：检索式版本、导出文件导入、去重。
