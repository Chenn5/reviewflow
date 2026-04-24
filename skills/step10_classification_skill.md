# Codex Skill 草案：Step 10 文献智能分类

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
