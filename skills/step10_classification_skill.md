# Codex Skill 草案：Step 06 文献智能分类

来源参考 `AI_review_workflow_guidance.md` 中的文献智能分类流程。项目实现目录为 `src/reviewflow/step10`，该目录名保留历史兼容；用户可见流程统一称 Step 06 / section_classification。

## 目标

把上一步输出的 `outline.md/txt` 和 `library.xlsx/csv` 转化为 GPT Pro 可执行的分类任务包，并在 GPT Pro 返回分类表后同步回 Zotero。

## Skill 输入

- outline file：综述大纲
- library file：Zotero导出的文献库，包含 `相关性等级`, `number`, `Key`, `Title`, `Author`, `Publication Year`, `Abstract Note`
- batch_size：默认50

## Skill 输出

- GPT Pro promptpack
- AI output template CSV
- merged classification CSV
- Zotero sync report

## 强制边界

- 不允许本地代码替代 GPT Pro 做章节分类。
- 不允许程序生成“核心贡献与应用点”。
- 本地代码只能做格式转换、校验、合并、Zotero同步。

## GPT Pro 输出列

编号,ZoteroKey,Zotero快速定位标识,最直接相关章节,间接相关章节,核心贡献与应用点,置信度,分类理由
