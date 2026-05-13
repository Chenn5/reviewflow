from __future__ import annotations

from contextlib import closing

import pandas as pd
import pytest

from reviewflow.zotero.index import _connect, _init_schema
from reviewflow.zotero.library_export import export_zotero_library_table
from reviewflow.step10.promptpack import normalize_library


def _seed_item(index_path, *, key: str, title: str, tag: str | list[str] = "", doi: str = "") -> None:
    with closing(_connect(index_path)) as conn:
        _init_schema(conn)
        conn.execute(
            """
            INSERT OR REPLACE INTO items(
                key, title, authors, year, date, publication, doi, url, abstract, item_type,
                date_added, date_modified, raw_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                key,
                title,
                "A. Author",
                "2025",
                "2025",
                "Journal",
                doi,
                f"zotero://select/library/items/{key}",
                "Abstract text.",
                "journalArticle",
                "2025-01-01",
                "2025-01-02",
                "{}",
            ),
        )
        conn.execute("INSERT OR IGNORE INTO collections(collection_key, name, raw_json) VALUES (?, ?, ?)", ("COLL", "Project", "{}"))
        conn.execute(
            "INSERT OR IGNORE INTO item_collections(item_key, collection_key, collection_name) VALUES (?, ?, ?)",
            (key, "COLL", "Project"),
        )
        tags = [tag] if isinstance(tag, str) else list(tag)
        for one_tag in tags:
            if not one_tag:
                continue
            conn.execute("INSERT OR IGNORE INTO tags(tag, normalized_tag) VALUES (?, ?)", (one_tag, one_tag.casefold()))
            conn.execute("INSERT OR IGNORE INTO item_tags(item_key, tag) VALUES (?, ?)", (key, one_tag))
        conn.commit()


def test_export_zotero_library_table_writes_parseable_excel(tmp_path):
    index_path = tmp_path / "zotero_index.sqlite"
    _seed_item(index_path, key="ABC123", title="First paper", tag=["RE275", "#2.1", "##2.2"], doi="10.1000/test")
    _seed_item(index_path, key="NOREF", title="Skipped paper", tag="")
    out = tmp_path / "library.xlsx"

    result = export_zotero_library_table(out, collection="Project", rebuild=False, index_path=index_path)

    assert result.row_count == 1
    assert result.skipped_without_re_tag == 1
    df = pd.read_excel(out)
    assert list(df.columns)[:4] == ["number", "编号", "Key", "ZoteroKey"]
    assert int(df.loc[0, "number"]) == 275
    assert df.loc[0, "编号"] == "RE275"
    assert str(df.loc[0, "最直接相关章节"]) == "2.1"
    assert str(df.loc[0, "间接相关章节"]) == "2.2"
    normalized = normalize_library(out)
    assert normalized[0]["编号"] == "RE275"
    assert normalized[0]["ZoteroKey"] == "ABC123"


def test_export_zotero_library_table_rejects_duplicate_ref_ids(tmp_path):
    index_path = tmp_path / "zotero_index.sqlite"
    _seed_item(index_path, key="A", title="A", tag="RE001")
    _seed_item(index_path, key="B", title="B", tag="RE001")

    with pytest.raises(RuntimeError, match="Duplicate Zotero RE tags"):
        export_zotero_library_table(tmp_path / "library.xlsx", rebuild=False, index_path=index_path)
