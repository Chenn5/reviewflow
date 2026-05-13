from __future__ import annotations

import csv
import json
import re
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from reviewflow.zotero.index import _connect, _init_schema, rebuild_index, zotero_index_path


EXPORT_COLUMNS = [
    "number",
    "编号",
    "Key",
    "ZoteroKey",
    "Publication Year",
    "Author",
    "Title",
    "Publication Title",
    "DOI",
    "Abstract Note",
    "Tags",
    "最直接相关章节",
    "间接相关章节",
    "Collections",
    "Item Type",
    "Date Added",
    "Date Modified",
    "URL",
]

REF_TAG_RE = re.compile(r"^RE(\d+)$", re.I)
DIRECT_SECTION_TAG_RE = re.compile(r"^#(?!#)(\d+(?:\.\d+)*)$")
INDIRECT_SECTION_TAG_RE = re.compile(r"^##(\d+(?:\.\d+)*)$")


@dataclass(frozen=True)
class ZoteroLibraryTableExportResult:
    output_file: Path
    report_file: Path
    row_count: int
    skipped_without_re_tag: int
    duplicate_ref_ids: dict[str, list[str]]
    index_status: dict[str, Any] | None


def export_zotero_library_table(
    out: str | Path,
    *,
    collection: str = "",
    source: str = "auto",
    require_re_tag: bool = True,
    fail_on_duplicate_ref_ids: bool = True,
    rebuild: bool = True,
    index_path: str | Path | None = None,
) -> ZoteroLibraryTableExportResult:
    """Export the current Zotero project literature table for Step 07/Stage4.

    The exported spreadsheet intentionally includes a numeric `number` column before the
    human-readable `编号` column because ReviewFlow's historical Step 06/07 parser uses
    that numeric field to reconstruct stable `[REXXX]` citation ids.
    """
    idx_status: dict[str, Any] | None = None
    if rebuild:
        idx_status = rebuild_index(
            source=source,
            collection=collection,
            include_notes=True,
            include_attachments=True,
            include_pdf_text=False,
            force=True,
            index_path=index_path,
        )
    idx = zotero_index_path(index_path)
    rows, skipped, duplicate_ref_ids = _rows_from_index(idx, collection=collection, require_re_tag=require_re_tag)
    if fail_on_duplicate_ref_ids and duplicate_ref_ids:
        refs = ", ".join(f"{ref}: {', '.join(keys)}" for ref, keys in sorted(duplicate_ref_ids.items()))
        raise RuntimeError(f"Duplicate Zotero RE tags found; fix before exporting library table. {refs}")
    if require_re_tag and not rows:
        scope = f" in collection '{collection}'" if collection else ""
        raise RuntimeError(f"No Zotero literature items with bare RE tags were found{scope}.")

    output = Path(out).expanduser()
    output.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows, columns=EXPORT_COLUMNS)
    if output.suffix.lower() in {".xlsx", ".xlsm", ".xls"}:
        df.to_excel(output, index=False, sheet_name="library")
    else:
        df.to_csv(output, index=False, encoding="utf-8-sig")

    report_file = output.with_suffix(output.suffix + ".report.json")
    report = {
        "status": "ok",
        "created_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "output_file": str(output),
        "row_count": len(rows),
        "collection": collection,
        "source": source,
        "require_re_tag": require_re_tag,
        "skipped_without_re_tag": skipped,
        "duplicate_ref_ids": duplicate_ref_ids,
        "index_path": str(idx),
        "index_status": idx_status,
    }
    report_file.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return ZoteroLibraryTableExportResult(
        output_file=output,
        report_file=report_file,
        row_count=len(rows),
        skipped_without_re_tag=skipped,
        duplicate_ref_ids=duplicate_ref_ids,
        index_status=idx_status,
    )


def _rows_from_index(index_path: Path, *, collection: str, require_re_tag: bool) -> tuple[list[dict[str, str]], int, dict[str, list[str]]]:
    with closing(_connect(index_path)) as conn:
        _init_schema(conn)
        query = "SELECT * FROM items WHERE item_type NOT IN ('note', 'attachment')"
        params: list[Any] = []
        if collection:
            query += " AND key IN (SELECT item_key FROM item_collections WHERE collection_key = ? OR collection_name = ?)"
            params.extend([collection, collection])
        query += " ORDER BY title COLLATE NOCASE, key"
        raw_rows = conn.execute(query, params).fetchall()

        out: list[dict[str, str]] = []
        skipped_without_re_tag = 0
        by_ref: dict[str, list[str]] = {}
        for item in raw_rows:
            tags = _tags_for_item(conn, str(item["key"]))
            ref_id, number = _ref_id_from_tags(tags)
            if not ref_id:
                skipped_without_re_tag += 1
                if require_re_tag:
                    continue
            row = _export_row(conn, item, tags=tags, ref_id=ref_id, number=number)
            out.append(row)
            if ref_id:
                by_ref.setdefault(ref_id, []).append(str(item["key"]))

        duplicate_ref_ids = {ref: keys for ref, keys in by_ref.items() if len(set(keys)) > 1}
        out.sort(key=_sort_key)
        return out, skipped_without_re_tag, duplicate_ref_ids


def _tags_for_item(conn: sqlite3.Connection, key: str) -> list[str]:
    return [
        str(r["tag"])
        for r in conn.execute("SELECT tag FROM item_tags WHERE item_key = ? ORDER BY tag", (key,)).fetchall()
        if str(r["tag"] or "").strip()
    ]


def _collections_for_item(conn: sqlite3.Connection, key: str) -> list[str]:
    rows = conn.execute(
        "SELECT collection_name, collection_key FROM item_collections WHERE item_key = ? ORDER BY collection_name, collection_key",
        (key,),
    ).fetchall()
    values = [str(r["collection_name"] or r["collection_key"] or "").strip() for r in rows]
    return [v for v in dict.fromkeys(values) if v]


def _ref_id_from_tags(tags: list[str]) -> tuple[str, str]:
    hits: list[tuple[int, str]] = []
    for tag in tags:
        match = REF_TAG_RE.match(tag.strip())
        if match:
            number = int(match.group(1))
            hits.append((number, f"RE{number:03d}"))
    if not hits:
        return "", ""
    number, ref_id = sorted(hits)[0]
    return ref_id, str(number)


def _export_row(conn: sqlite3.Connection, item: sqlite3.Row, *, tags: list[str], ref_id: str, number: str) -> dict[str, str]:
    key = str(item["key"] or "")
    direct_sections, indirect_sections = _section_tags_from_tags(tags)
    return {
        "number": number,
        "编号": ref_id,
        "Key": key,
        "ZoteroKey": key,
        "Publication Year": str(item["year"] or ""),
        "Author": str(item["authors"] or ""),
        "Title": str(item["title"] or ""),
        "Publication Title": str(item["publication"] or ""),
        "DOI": str(item["doi"] or ""),
        "Abstract Note": str(item["abstract"] or ""),
        "Tags": "; ".join(tags),
        "最直接相关章节": "; ".join(direct_sections),
        "间接相关章节": "; ".join(indirect_sections),
        "Collections": "; ".join(_collections_for_item(conn, key)),
        "Item Type": str(item["item_type"] or ""),
        "Date Added": str(item["date_added"] or ""),
        "Date Modified": str(item["date_modified"] or ""),
        "URL": str(item["url"] or ""),
    }


def _section_tags_from_tags(tags: list[str]) -> tuple[list[str], list[str]]:
    direct: list[str] = []
    indirect: list[str] = []
    for raw in tags:
        tag = str(raw or "").strip()
        direct_match = DIRECT_SECTION_TAG_RE.match(tag)
        if direct_match:
            direct.append(direct_match.group(1))
            continue
        indirect_match = INDIRECT_SECTION_TAG_RE.match(tag)
        if indirect_match:
            indirect.append(indirect_match.group(1))
    return list(dict.fromkeys(direct)), list(dict.fromkeys(indirect))


def _sort_key(row: dict[str, str]) -> tuple[int, str, str]:
    try:
        number = int(row.get("number") or "999999999")
    except ValueError:
        number = 999999999
    return number, row.get("Title", "").casefold(), row.get("ZoteroKey", "")


def write_csv_copy(rows: list[dict[str, str]], out: str | Path) -> Path:
    """Small helper retained for manual debugging and non-Excel consumers."""
    path = Path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=EXPORT_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({c: row.get(c, "") for c in EXPORT_COLUMNS})
    return path
