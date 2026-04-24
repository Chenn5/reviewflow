from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from reviewflow.step10.common import clean_text, pick_col, read_config, read_table, split_sections
from reviewflow.step10.zotero_sync import ALIASES, build_note, build_tags


def make_update_plan(
    ai_table: str | Path,
    out_json: str | Path,
    *,
    config_path: str | Path | None = None,
    out_preview: str | Path | None = None,
    out_report: str | Path | None = None,
    source_label: str | None = None,
) -> Path:
    """Build a local-plugin write-back plan from GPT Pro classification output.

    This function does not write to Zotero. The JSON is consumed by the
    ReviewFlow Zotero Connector plugin running inside Zotero 7.
    """
    config = read_config(config_path) if config_path else {}
    sync_cfg = config.get("sync", {})
    df = read_table(ai_table)

    ref_col = pick_col(df, ALIASES["ref_id"], label="ref_id")
    key_col = pick_col(df, ALIASES["zotero_key"], required=False, label="ZoteroKey")
    doi_col = pick_col(df, ALIASES["doi"], required=False, label="DOI")
    title_col = pick_col(df, ALIASES["title"], required=False, label="Title")
    direct_col = pick_col(df, ALIASES["direct"], label="direct")
    indirect_col = pick_col(df, ALIASES["indirect"], required=False, label="indirect")
    contribution_col = pick_col(df, ALIASES["contribution"], required=False, label="contribution")
    confidence_col = pick_col(df, ALIASES["confidence"], required=False, label="confidence")
    reason_col = pick_col(df, ALIASES["reason"], required=False, label="reason")

    items: list[dict[str, Any]] = []
    report_rows: list[dict[str, Any]] = []
    for idx, row in df.iterrows():
        ref_id = clean_text(row.get(ref_col, ""))
        zotero_key = clean_text(row.get(key_col, "")) if key_col else ""
        direct_sections = split_sections(row.get(direct_col, ""))
        indirect_sections = split_sections(row.get(indirect_col, "") if indirect_col else "")
        tags = build_tags(row, ref_col, direct_col, indirect_col, confidence_col, sync_cfg)
        note_row = {
            "编号": ref_id,
            "最直接相关章节": clean_text(row.get(direct_col, "")),
            "间接相关章节": clean_text(row.get(indirect_col, "")) if indirect_col else "",
            "核心贡献与应用点": clean_text(row.get(contribution_col, "")) if contribution_col else "",
            "置信度": clean_text(row.get(confidence_col, "")) if confidence_col else "",
            "分类理由": clean_text(row.get(reason_col, "")) if reason_col else "",
        }
        marker = f"reviewflow:step10:{ref_id or idx + 1}"
        note_title = str(sync_cfg.get("note_title", "AI章节分类记录"))
        note_html = build_note(note_row, tags, marker, note_title)
        item_plan = {
            "row_index": int(idx) + 1,
            "ref_id": ref_id,
            "zotero_key": zotero_key,
            "doi": clean_text(row.get(doi_col, "")) if doi_col else "",
            "title": clean_text(row.get(title_col, "")) if title_col else "",
            "primary_sections": direct_sections,
            "secondary_sections": indirect_sections,
            "add_tags": tags,
            "note": {
                "enabled": bool(sync_cfg.get("write_note", True)),
                "marker": marker,
                "title": note_title,
                "html": note_html,
            },
            "ai": {
                "contribution": clean_text(row.get(contribution_col, "")) if contribution_col else "",
                "confidence": clean_text(row.get(confidence_col, "")) if confidence_col else "",
                "reason": clean_text(row.get(reason_col, "")) if reason_col else "",
            },
            "warnings": [],
        }
        if not zotero_key:
            item_plan["warnings"].append("missing_zotero_key")
        if not direct_sections and not indirect_sections:
            item_plan["warnings"].append("no_section")
        items.append(item_plan)
        report_rows.append(
            {
                "ref_id": ref_id,
                "zotero_key": zotero_key,
                "title": item_plan["title"],
                "primary_sections": ";".join(direct_sections),
                "secondary_sections": ";".join(indirect_sections),
                "add_tags": ";".join(tags),
                "warnings": ";".join(item_plan["warnings"]),
            }
        )

    remove_patterns = sync_cfg.get("remove_tag_patterns", [r"^RE\d+", r"^#{1,2}\d+(?:\.\d+)+$", r"^AI分类待复核$", r"^无关$"])
    plan = {
        "schema_version": "reviewflow.zotero_update_plan.v1",
        "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": {"ai_table": str(ai_table), "label": source_label or Path(ai_table).name},
        "recommended_apply_method": "zotero7_local_js_api",
        "fallback_apply_method": "zotero7_plugin",
        "settings": {
            "replace_existing_classification_tags": bool(sync_cfg.get("replace_existing_classification_tags", True)),
            "remove_tag_patterns": remove_patterns,
            "write_note": bool(sync_cfg.get("write_note", True)),
            "note_title": str(sync_cfg.get("note_title", "AI章节分类记录")),
        },
        "summary": {
            "total_rows": len(items),
            "missing_zotero_key": sum(1 for item in items if "missing_zotero_key" in item["warnings"]),
            "no_section": sum(1 for item in items if "no_section" in item["warnings"]),
        },
        "items": items,
    }

    out = Path(out_json)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")

    if out_report:
        report_path = Path(out_report)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(report_rows).to_csv(report_path, index=False, encoding="utf-8-sig")
    if out_preview:
        write_preview_html(plan, out_preview)
    return out


def write_preview_html(plan: dict[str, Any], out_preview: str | Path) -> Path:
    rows = []
    for item in plan.get("items", []):
        warn = ", ".join(item.get("warnings", []))
        rows.append(
            "<tr>"
            f"<td>{html.escape(str(item.get('ref_id', '')))}</td>"
            f"<td>{html.escape(str(item.get('zotero_key', '')))}</td>"
            f"<td>{html.escape(str(item.get('title', '')))}</td>"
            f"<td>{html.escape(', '.join(item.get('primary_sections', [])))}</td>"
            f"<td>{html.escape(', '.join(item.get('secondary_sections', [])))}</td>"
            f"<td>{html.escape(', '.join(item.get('add_tags', [])))}</td>"
            f"<td>{html.escape(warn)}</td>"
            "</tr>"
        )
    html_doc = f"""<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8" /><title>ReviewFlow Zotero 写回预览</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin: 32px; color: #1d1d1f; background: #fbfbfd; }}
h1 {{ font-size: 24px; }} .summary {{ background: #fff; border: 1px solid #e5e5ea; border-radius: 12px; padding: 16px; margin-bottom: 20px; }}
table {{ border-collapse: collapse; width: 100%; background: white; }} th, td {{ border-bottom: 1px solid #e5e5ea; padding: 8px 10px; font-size: 13px; vertical-align: top; }} th {{ text-align: left; background: #f2f2f7; position: sticky; top: 0; }} .warning {{ color: #b42318; }}
</style></head>
<body><h1>ReviewFlow Zotero 写回预览</h1>
<div class="summary">
<p><b>生成时间：</b>{html.escape(plan.get('created_at', ''))}</p>
<p><b>总条目：</b>{plan.get('summary', {}).get('total_rows', 0)}；<b>缺少 ZoteroKey：</b><span class="warning">{plan.get('summary', {}).get('missing_zotero_key', 0)}</span>；<b>无章节：</b>{plan.get('summary', {}).get('no_section', 0)}</p>
<p>此文件仅用于人工预览。默认写回请在 Zotero 7 中运行同目录生成的 <code>*_local_apply.js</code>；若需要，也可继续使用 ReviewFlow Zotero Connector 作为备用入口导入 <code>zotero_update_plan.json</code>。</p>
</div>
<table><thead><tr><th>编号</th><th>ZoteroKey</th><th>标题</th><th>主章节</th><th>副章节</th><th>将添加标签</th><th>警告</th></tr></thead><tbody>{''.join(rows)}</tbody></table>
</body></html>"""
    p = Path(out_preview)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html_doc, encoding="utf-8")
    return p
