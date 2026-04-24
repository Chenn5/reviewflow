from __future__ import annotations

import html
import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from rapidfuzz import fuzz

from .common import clean_text, confidence_to_float, pick_col, read_config, read_table, split_sections

ALIASES = {
    "ref_id": ["编号", "RE编号", "ref_id", "Reference ID"],
    "zotero_key": ["ZoteroKey", "Zotero Key", "Key", "item_key", "zotero_item_key"],
    "doi": ["DOI", "doi"],
    "title": ["Title", "标题", "论文标题", "title"],
    "direct": ["最直接相关章节", "直接相关章节", "direct_section", "primary_section"],
    "indirect": ["间接相关章节", "次要相关章节", "indirect_section", "secondary_section"],
    "contribution": ["核心贡献与应用点", "核心贡献", "contribution"],
    "confidence": ["置信度", "confidence", "score"],
    "reason": ["分类理由", "判断依据", "reason", "evidence"],
}


@dataclass
class SyncReportRow:
    ref_id: str
    status: str
    zotero_key: str = ""
    added_tags: str = ""
    removed_tags: str = ""
    message: str = ""


class ZoteroBackend:
    def __init__(self, config: dict[str, Any]):
        try:
            from pyzotero import zotero
        except ImportError as exc:
            raise RuntimeError("pyzotero 未安装：pip install -r requirements.txt") from exc
        zotero_cfg = config.get("zotero", {})
        library_id = str(zotero_cfg.get("library_id", "")).strip()
        library_type = str(zotero_cfg.get("library_type", "user")).strip()
        api_key = zotero_cfg.get("api_key") or os.getenv(str(zotero_cfg.get("api_key_env", "ZOTERO_API_KEY")))
        if not library_id or library_id == "YOUR_ZOTERO_USER_OR_GROUP_ID":
            raise ValueError("config.yaml 中缺少 zotero.library_id")
        if not api_key:
            raise ValueError("缺少 Zotero API key，请设置 ZOTERO_API_KEY 或 config.yaml zotero.api_key")
        self.zot = zotero.Zotero(library_id, library_type, api_key)
        self.config = config

    def get_item(self, key: str) -> dict[str, Any]:
        return self.zot.item(key)

    def find_by_doi(self, doi: str) -> str | None:
        doi_norm = normalize_doi(doi)
        if not doi_norm:
            return None
        try:
            items = self.zot.items(q=doi_norm, qmode="everything", limit=10)
        except Exception:
            return None
        for item in items:
            data = item.get("data", {})
            if normalize_doi(data.get("DOI", "")) == doi_norm:
                return data.get("key") or item.get("key")
        return None

    def find_by_title(self, title: str, threshold: int = 92) -> str | None:
        title_norm = normalize_title(title)
        if not title_norm:
            return None
        try:
            items = self.zot.items(q=title, qmode="titleCreatorYear", limit=15)
        except Exception:
            return None
        best_key = None
        best = 0
        for item in items:
            data = item.get("data", {})
            score = fuzz.ratio(title_norm, normalize_title(data.get("title", "")))
            if score > best:
                best = score
                best_key = data.get("key") or item.get("key")
        return best_key if best_key and best >= threshold else None

    def update_tags(self, item_key: str, add_tags: list[str], dry_run: bool) -> tuple[list[str], list[str]]:
        item = self.get_item(item_key)
        data = item.get("data", item)
        old_tags = [str(t.get("tag", t)).strip() if isinstance(t, dict) else str(t).strip() for t in data.get("tags", [])]
        old_tags = [t for t in old_tags if t]
        sync_cfg = self.config.get("sync", {})
        patterns = [re.compile(p) for p in sync_cfg.get("remove_tag_patterns", [])]
        replace = bool(sync_cfg.get("replace_existing_classification_tags", True))
        kept, removed = [], []
        for tag in old_tags:
            if replace and any(p.search(tag) for p in patterns):
                removed.append(tag)
            else:
                kept.append(tag)
        new_tags = unique(kept + add_tags)
        added = [t for t in new_tags if t not in old_tags]
        if not dry_run:
            data["tags"] = [{"tag": t} for t in new_tags]
            self.zot.update_item(data)
        return added, removed

    def upsert_note(self, item_key: str, row: dict[str, Any], add_tags: list[str], dry_run: bool) -> str:
        marker = f"reviewflow:step10:{clean_text(row.get('编号'))}"
        note_html = build_note(row, add_tags, marker, self.config.get("sync", {}).get("note_title", "AI章节分类记录"))
        if dry_run:
            return "dry-run"
        existing = self.find_note(item_key, marker)
        if existing:
            data = existing.get("data", existing)
            data["note"] = note_html
            self.zot.update_item(data)
            return data.get("key", "updated")
        template = self.zot.item_template("note")
        template["parentItem"] = item_key
        template["note"] = note_html
        return str(self.zot.create_items([template]))

    def find_note(self, item_key: str, marker: str) -> dict[str, Any] | None:
        try:
            children = self.zot.children(item_key)
        except Exception:
            return None
        for child in children:
            data = child.get("data", {})
            if data.get("itemType") == "note" and marker in str(data.get("note", "")):
                return child
        return None


def sync_zotero(ai_table: str | Path, config_path: str | Path, out_report: str | Path, dry_run: bool = True) -> Path:
    config = read_config(config_path)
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

    backend = ZoteroBackend(config)
    reports: list[SyncReportRow] = []
    for _, row in df.iterrows():
        ref_id = clean_text(row.get(ref_col, ""))
        try:
            item_key = clean_text(row.get(key_col, "")) if key_col else ""
            if not item_key and doi_col:
                item_key = backend.find_by_doi(clean_text(row.get(doi_col, ""))) or ""
            if not item_key and title_col:
                item_key = backend.find_by_title(clean_text(row.get(title_col, ""))) or ""
            if not item_key:
                raise ValueError("无法定位 Zotero 条目：缺少 ZoteroKey，且 DOI/Title 匹配失败")
            tags = build_tags(row, ref_col, direct_col, indirect_col, confidence_col, sync_cfg)
            added, removed = backend.update_tags(item_key, tags, dry_run=dry_run)
            note_msg = ""
            if bool(sync_cfg.get("write_note", True)):
                note_row = {
                    "编号": ref_id,
                    "最直接相关章节": clean_text(row.get(direct_col, "")),
                    "间接相关章节": clean_text(row.get(indirect_col, "")) if indirect_col else "",
                    "核心贡献与应用点": clean_text(row.get(contribution_col, "")) if contribution_col else "",
                    "置信度": clean_text(row.get(confidence_col, "")) if confidence_col else "",
                    "分类理由": clean_text(row.get(reason_col, "")) if reason_col else "",
                }
                note_msg = backend.upsert_note(item_key, note_row, tags, dry_run=dry_run)
            reports.append(SyncReportRow(ref_id, "dry_run" if dry_run else "synced", item_key, ";".join(added), ";".join(removed), f"tags={tags}; note={note_msg}"))
        except Exception as exc:
            reports.append(SyncReportRow(ref_id, "error", "", "", "", str(exc)))
    out = Path(out_report)
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([r.__dict__ for r in reports]).to_csv(out, index=False, encoding="utf-8-sig")
    return out


def build_tags(row: pd.Series, ref_col: str, direct_col: str, indirect_col: str | None, confidence_col: str | None, sync_cfg: dict[str, Any]) -> list[str]:
    tags: list[str] = []
    ref_id = clean_text(row.get(ref_col, ""))
    if bool(sync_cfg.get("add_ref_id_tag", True)) and ref_id:
        tags.append(ref_id)
    direct_prefix = str(sync_cfg.get("direct_tag_prefix", "#"))
    indirect_prefix = str(sync_cfg.get("indirect_tag_prefix", "##"))
    direct = split_sections(row.get(direct_col, ""))
    indirect = split_sections(row.get(indirect_col, "") if indirect_col else "")
    for sec in direct:
        tags.append(f"{direct_prefix}{sec}")
    for sec in indirect:
        tags.append(f"{indirect_prefix}{sec}")
    conf = confidence_to_float(row.get(confidence_col, "") if confidence_col else "")
    threshold = float(sync_cfg.get("low_confidence_threshold", 0.65))
    if conf is not None and conf < threshold:
        tags.append(str(sync_cfg.get("review_tag", "AI分类待复核")))
    if not direct and not indirect:
        tags.append(str(sync_cfg.get("unrelated_tag", "无关")))
    return unique(tags)


def build_note(row: dict[str, Any], tags: list[str], marker: str, title: str) -> str:
    esc = lambda x: html.escape(clean_text(x))
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    return (
        f"<!-- {esc(marker)} -->"
        f"<h3>{esc(title)}</h3>"
        f"<p><b>更新时间：</b>{ts}</p>"
        f"<p><b>编号：</b>{esc(row.get('编号'))}</p>"
        f"<p><b>最直接相关章节：</b>{esc(row.get('最直接相关章节'))}</p>"
        f"<p><b>间接相关章节：</b>{esc(row.get('间接相关章节'))}</p>"
        f"<p><b>写入标签：</b>{esc(', '.join(tags))}</p>"
        f"<p><b>置信度：</b>{esc(row.get('置信度'))}</p>"
        f"<p><b>核心贡献与应用点：</b>{esc(row.get('核心贡献与应用点'))}</p>"
        f"<p><b>分类理由：</b>{esc(row.get('分类理由'))}</p>"
    )


def normalize_doi(x: str) -> str:
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", clean_text(x).lower()).replace("doi:", "").strip()


def normalize_title(x: str) -> str:
    text = clean_text(x).lower()
    return re.sub(r"[^a-z0-9\u4e00-\u9fff ]", "", text)


def unique(values: list[str]) -> list[str]:
    seen = set()
    out = []
    for value in values:
        value = clean_text(value)
        if value and value not in seen:
            out.append(value)
            seen.add(value)
    return out
