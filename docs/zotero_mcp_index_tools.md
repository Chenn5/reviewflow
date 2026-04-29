# Zotero MCP metadata index tools

本项目的 Research MCP 现在将 Zotero 查询分成四层：

```text
metadata/index 层：标题、作者、年份、DOI、摘要、tags、collections、itemType、notes/attachments metadata
statistics 层：count、tag summary、collection/tag/itemType 统计
 detail 层：按 Zotero key 批量读取详情
fulltext 层：只有明确请求 PDF 全文时才读取本地 PDF
```

普通关键词检索仍保留 `zotero_search`，但它会混合标题、摘要、note、attachment、标签命中，不适合精确统计。精确计数和分页列表请使用下面的新工具。

## 1. 建立或刷新本地索引

默认索引路径：

```text
runs/zotero_index.sqlite
```

也可以用环境变量覆盖：

```bash
export REVIEWFLOW_ZOTERO_INDEX_PATH="runs/zotero_index.sqlite"
```

通过 MCP 调用：

```json
zotero_rebuild_index({
  "source": "auto",
  "include_notes": true,
  "include_attachments": true,
  "include_pdf_text": false,
  "force": true
})
```

`source=auto` 会优先尝试 Zotero Web API，再 fallback 到 Zotero Local API。Web API 需要：

```bash
export ZOTERO_LIBRARY_ID="..."
export ZOTERO_LIBRARY_TYPE="user"   # 或 group
export ZOTERO_API_KEY="..."
```

Local API 需要 Zotero 7 正在运行，默认地址：

```text
http://localhost:23119/api
```

索引不读取也不保存 PDF 正文；`include_pdf_text` 参数只为兼容 schema 保留，metadata index 会忽略它。

## 2. 查看索引状态

```json
zotero_index_status({})
```

返回：

```json
{
  "exists": true,
  "index_path": "runs/zotero_index.sqlite",
  "updated_at": "2026-04-29T12:00:00Z",
  "items": 270,
  "notes": 270,
  "attachments": 180,
  "tags": 35,
  "collections": 3,
  "source": "web_api"
}
```

## 3. 精确统计标签文献数量

```json
zotero_count_by_tag({
  "tag": "#2.1",
  "also_tags": ["##2.1"],
  "collection": "APRreview",
  "exclude_item_types": ["note", "attachment"],
  "dedupe_by": "zotero_key"
})
```

返回一定包含 `total`：

```json
{
  "query": {
    "tags": ["#2.1", "##2.1"],
    "collection": "APRreview",
    "exclude_item_types": ["note", "attachment"],
    "dedupe_by": "zotero_key"
  },
  "total": 63,
  "by_tag": {
    "#2.1": 41,
    "##2.1": 22
  },
  "by_item_type": {
    "journalArticle": 58,
    "conferencePaper": 5
  },
  "excluded": {
    "note": 50,
    "attachment": 18
  },
  "source": "local_index",
  "index_updated_at": "2026-04-29T12:00:00Z"
}
```

标签匹配是精确的：`#2.1` 只匹配 `item_tags.tag == "#2.1"`，不会把标题、摘要、note 中出现的 `2.1` 算进去。

## 4. 按标签分页列出文献

```json
zotero_items_by_tag({
  "tag": "#2.1",
  "also_tags": ["##2.1"],
  "collection": "APRreview",
  "limit": 20,
  "offset": 0,
  "fields": ["key", "title", "authors", "year", "publication", "doi", "tags", "collections", "item_type", "url"]
})
```

所有列表工具都返回：

```text
total, returned, limit, offset, has_more, next_offset, items
```

下一页：

```json
zotero_items_by_tag({
  "tag": "#2.1",
  "also_tags": ["##2.1"],
  "collection": "APRreview",
  "limit": 20,
  "offset": 20
})
```

默认排除 `note` 和 `attachment`。

## 5. 标签统计总览

```json
zotero_tag_summary({
  "collection": "APRreview",
  "tag_prefixes": ["#", "##", "RE"],
  "exclude_item_types": ["note", "attachment"],
  "min_count": 1,
  "sort": "count_desc"
})
```

用于一次性查看 `#2.1`、`##2.1`、`#2.2` 等标签各有多少文献。

## 6. 批量获取文献详情

```json
zotero_batch_fetch({
  "keys": ["2655GVC6", "EHCJQGK4"],
  "include_notes": true,
  "include_attachments": true,
  "include_pdf_text": false
})
```

默认不读取 PDF 正文。只有显式设置：

```json
{
  "include_pdf_text": true,
  "max_pdf_chars_per_item": 8000
}
```

才会访问本地 PDF 文件。PDF 读取失败时只写入 `error_per_item`，不会导致整个批量工具失败。

## 7. 旧工具保留但用途不同

```text
zotero_search：关键词/全文式检索，可能混入摘要、note、attachment、标签命中，不适合统计。
zotero_fetch：单篇详情读取；include_pdf_text=true 时才读取本地 PDF。
search/fetch：跨 Zotero + Elsevier 的通用工具。
```

精确统计请优先使用：

```text
zotero_count_by_tag
zotero_items_by_tag
zotero_tag_summary
zotero_batch_fetch
```
