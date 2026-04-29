# 06 之后的 UI 结构：章节初稿写作

本次 UI 优化的原则是：

```text
01–06 = 整体文献库准备
07-09 = 具体 section 初稿写作
10 以后 = 事实核查、精修、投稿准备
```

因此左侧工作流不再把 07、08、09 拆成三个主步骤，而是归并为：

```text
07-09. 章节初稿写作 section_drafting
```

用户进入该页面后，先选择一个具体 section，例如 `2.1`，再在这个 section 内部完成三个子阶段：

| UI 子阶段 | guidance 对应目的 | 本地输出 |
|---|---|---|
| A 文献分析 | 逐篇分析本节 seed 文献，判断可支撑论点、证据类型、摘要/全文是否足够 | `03_outputs/07_section_literature_analysis.md` |
| B 段落大纲 | 按论点聚类，形成段落级大纲，登记证据缺口 | `03_outputs/08_paragraph_outline.md`, `05_audit/evidence_gap_register.csv` |
| C 逐段初稿 | 每段先查证据，再写作，最后合并 section 初稿 | `03_outputs/09_paragraphs/Pxx.md`, `03_outputs/09_section_draft.md` |

文件名保留 07/08/09，是为了兼容原 guidance、旧测试和已有用户习惯；UI 和文档则把它们展示为当前 section 内部的 A/B/C 子阶段。

Research MCP 暴露 `stage4_*` 文件工具后，本地 AI 和远程 AI 都可以在白名单范围内直接写回这些 A/B/C 输出、单段落草稿和审计记录，不再必须让用户下载或复制 Markdown 文件。没有这些工具时，仍可退回手动保存输出的流程。

## Python Tk GUI

左侧只显示一个主入口：

```text
07-09. 章节初稿写作 section_drafting
```

内部页签调整为：

```text
1 选择章节/生成工作区
2 本节写作流程
3 本节进度/审查
```

这三个页签覆盖普通用户从生成工作区到复制提示词、保存输出、查看审计留痕的完整写作过程。

## macOS 原生 GUI

macOS 侧边栏同样只保留 `07-09 章节初稿写作 section_drafting`。内部分段选择为：

```text
选择章节/生成工作区
本节写作流程
本节进度/审查
日志
```

## 为什么隐藏兼容工具

无 MCP 或线上 AI 无法访问 Zotero 时，仍可以退回旧的 section_material_pack 上传包流程；需要机构登录下载全文时，也仍可通过 library_ops CLI 执行 queue plan。它们不再出现在普通写作 UI 中，避免用户误把“旧材料包 / 全文执行器”当成章节初稿写作的必经步骤。
