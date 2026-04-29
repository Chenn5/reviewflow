from __future__ import annotations

import json
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reviewflow.zotero import index as zi


def _raw_item(
    key: str,
    title: str,
    item_type: str = "journalArticle",
    tags: list[str] | None = None,
    collections: list[str] | None = None,
    doi: str = "",
    year: str = "2023",
    parent: str = "",
    note: str = "",
    content_type: str = "",
) -> dict:
    data = {
        "key": key,
        "itemType": item_type,
        "title": title,
        "date": year,
        "DOI": doi,
        "publicationTitle": "Journal",
        "abstractNote": "Abstract for " + title,
        "creators": [{"firstName": "A.", "lastName": "Author"}],
        "tags": [{"tag": t} for t in (tags or [])],
        "collections": collections or [],
        "dateAdded": f"{year}-01-01T00:00:00Z",
        "dateModified": f"{year}-01-02T00:00:00Z",
    }
    if parent:
        data["parentItem"] = parent
    if note:
        data["note"] = note
    if content_type:
        data["contentType"] = content_type
        data["filename"] = f"{key}.pdf"
        data["path"] = f"storage:{key}.pdf"
    return {"key": key, "data": data}


def _seed_index(path: Path) -> None:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    zi._init_schema(conn)
    conn.execute("INSERT OR REPLACE INTO collections(collection_key, name, raw_json) VALUES (?, ?, ?)", ("C1", "APRreview", "{}"))
    collection_names = {"C1": "APRreview"}
    for raw in [
        _raw_item("K1", "Paper one", tags=["#2.1", "RE001"], collections=["C1"], doi="10.1/one", year="2021"),
        _raw_item("K2", "Paper two", tags=["##2.1", "RE002"], collections=["C1"], doi="10.1/two", year="2022"),
        _raw_item("K3", "Paper three", tags=["#2.1", "##2.1"], collections=["C1"], doi="10.1/three", year="2023"),
        _raw_item("K4", "Paper outside collection", tags=["#2.1"], collections=[], doi="10.1/four", year="2024"),
        _raw_item("N1", "Note child", item_type="note", tags=["#2.1"], collections=["C1"], parent="K1", note="2.1 note"),
        _raw_item("A1", "PDF child", item_type="attachment", tags=["#2.1"], collections=["C1"], parent="K1", content_type="application/pdf"),
    ]:
        zi._insert_raw_item(conn, raw, collection_names)
    zi._set_meta(conn, "updated_at", "2026-04-29T12:00:00Z")
    zi._set_meta(conn, "source", "test")
    conn.commit()
    conn.close()


class ZoteroIndexToolTests(unittest.TestCase):
    def test_count_by_tag_exact_union_excludes_note_attachment(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "zotero_index.sqlite"
            _seed_index(path)
            with patch.dict(os.environ, {"REVIEWFLOW_ZOTERO_INDEX_PATH": str(path)}):
                out = zi.count_by_tag(tag="#2.1", also_tags=["##2.1"], collection="APRreview")
        self.assertEqual(out["total"], 3)
        self.assertEqual(out["by_tag"]["#2.1"], 2)
        self.assertEqual(out["by_tag"]["##2.1"], 2)
        self.assertEqual(out["excluded"]["note"], 1)
        self.assertEqual(out["excluded"]["attachment"], 1)
        self.assertEqual(out["by_item_type"]["journalArticle"], 3)
        self.assertEqual(out["source"], "local_index")

    def test_items_by_tag_pagination_and_fields(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "zotero_index.sqlite"
            _seed_index(path)
            with patch.dict(os.environ, {"REVIEWFLOW_ZOTERO_INDEX_PATH": str(path)}):
                first = zi.items_by_tag(tag="#2.1", also_tags=["##2.1"], collection="APRreview", limit=2, offset=0)
                second = zi.items_by_tag(tag="#2.1", also_tags=["##2.1"], collection="APRreview", limit=2, offset=2)
        self.assertEqual(first["total"], 3)
        self.assertEqual(first["returned"], 2)
        self.assertTrue(first["has_more"])
        self.assertEqual(first["next_offset"], 2)
        self.assertEqual(second["returned"], 1)
        self.assertFalse(second["has_more"])
        first_keys = {x["key"] for x in first["items"]}
        second_keys = {x["key"] for x in second["items"]}
        self.assertFalse(first_keys & second_keys)
        self.assertTrue(all(x["item_type"] != "note" for x in first["items"]))
        self.assertIn("doi", first["items"][0])
        self.assertIn("tags", first["items"][0])

    def test_tag_summary_collection_prefixes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "zotero_index.sqlite"
            _seed_index(path)
            with patch.dict(os.environ, {"REVIEWFLOW_ZOTERO_INDEX_PATH": str(path)}):
                out = zi.tag_summary(collection="APRreview", tag_prefixes=["#", "##"])
        counts = {x["tag"]: x["count"] for x in out["tags"]}
        self.assertEqual(counts["#2.1"], 2)
        self.assertEqual(counts["##2.1"], 2)
        self.assertEqual(out["total_items_counted"], 3)

    def test_batch_fetch_notes_attachments_without_pdf_text(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "zotero_index.sqlite"
            _seed_index(path)
            with patch.dict(os.environ, {"REVIEWFLOW_ZOTERO_INDEX_PATH": str(path)}):
                out = zi.batch_fetch(keys=["K1", "K2", "MISSING"], include_notes=True, include_attachments=True, include_pdf_text=False)
        self.assertEqual(out["requested"], 3)
        self.assertEqual(out["returned"], 2)
        self.assertEqual(out["missing"], ["MISSING"])
        item = next(x for x in out["items"] if x["key"] == "K1")
        self.assertEqual(len(item["notes"]), 1)
        self.assertEqual(len(item["attachments"]), 1)
        self.assertNotIn("pdf_text", json.dumps(item, ensure_ascii=False))


    def test_missing_index_auto_rebuild_failure_returns_structured_error(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "missing.sqlite"
            with patch.dict(os.environ, {"REVIEWFLOW_ZOTERO_INDEX_PATH": str(path)}):
                with patch.object(zi, "rebuild_index", side_effect=RuntimeError("no Zotero available")):
                    count = zi.count_by_tag(tag="#2.1")
                    listing = zi.items_by_tag(tag="#2.1", limit=20, offset=0)
                    summary = zi.tag_summary(tag_prefixes=["#"])
                    batch = zi.batch_fetch(keys=["K1", "K2"])
        self.assertEqual(count["error"], "index_missing")
        self.assertEqual(count["total"], 0)
        self.assertIn("rebuild_error", count)
        self.assertEqual(listing["returned"], 0)
        self.assertFalse(listing["has_more"])
        self.assertEqual(summary["tags"], [])
        self.assertEqual(batch["missing"], ["K1", "K2"])

    def test_missing_collection_returns_zero_warning(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "zotero_index.sqlite"
            _seed_index(path)
            with patch.dict(os.environ, {"REVIEWFLOW_ZOTERO_INDEX_PATH": str(path)}):
                out = zi.count_by_tag(tag="#2.1", collection="NoSuchCollection")
        self.assertEqual(out["total"], 0)
        self.assertTrue(any("collection_not_found" in w for w in out["warnings"]))


if __name__ == "__main__":
    unittest.main()
