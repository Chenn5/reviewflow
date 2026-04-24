# ChatGPT 远程 Zotero MCP 连接器填写模板

在运行：

```bash
./scripts/start_zotero_mcp_ngrok_for_chatgpt.sh
```

后，将脚本输出的 URL 填入 ChatGPT Developer Mode / Connectors。

## 推荐填写

```text
Name:
Zotero MCP

Description:
Search and retrieve documents from my Zotero 7 local library for literature review writing.

MCP Server URL:
https://<your-ngrok-or-cloudflare-url>/sse/?session_id=<uuid-v4>

Authentication:
No authentication
```

## 工具权限建议

只保留：

```text
zotero_search_items
zotero_advanced_search
zotero_get_item_metadata
zotero_get_item_fulltext
zotero_get_item_children
zotero_get_tags
zotero_get_collections
zotero_get_collection_items
zotero_search_by_tag
zotero_get_annotations
zotero_get_notes
zotero_search_notes
zotero_semantic_search
```

关闭或谨慎启用：

```text
zotero_create_note
zotero_update_item
zotero_batch_update_tags
zotero_manage_collections
zotero_add_by_doi
zotero_add_by_url
zotero_find_merge_duplicates
```

ReviewFlow Step 10 的批量写回请继续使用：

```text
zotero_update_plan.json + ReviewFlow Zotero Connector.xpi
```
