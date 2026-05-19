from __future__ import annotations

import json
import os
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

from reviewflow.step07.stage4_introduction import (
    make_stage4_introduction_workspace,
    prepare_stage4_introduction_inputs,
    queue_stage4_introduction_reviews,
    select_stage4_introduction_exemplars,
)
from reviewflow.step07.stage4_online_roundtrip import make_stage4_online_input_pack
from reviewflow.step07.stage4_workspace import make_stage4_workspace, refresh_stage4_progress


class FakeElsevierClient:
    def scopus_search(self, query: str, count: int = 25, start: int = 0):
        return {
            "query": query,
            "entries": [
                {
                    "title": "Top review on solvation interfaces",
                    "authors": "A. Author",
                    "year": "2025",
                    "date": "2025-01-01",
                    "publication": "Nature Reviews Materials",
                    "doi": "10.1000/top-review-1",
                    "eid": "2-s2.0-1",
                    "citedby_count": "100",
                    "document_type": "Review",
                    "source": "scopus",
                },
                {
                    "title": "Chemical review on electrolyte design",
                    "authors": "B. Author",
                    "year": "2024",
                    "date": "2024-01-01",
                    "publication": "Chemical Reviews",
                    "doi": "10.1000/top-review-2",
                    "eid": "2-s2.0-2",
                    "citedby_count": "80",
                    "document_type": "Review",
                    "source": "scopus",
                },
            ][:count],
        }

    def article_by_doi(self, doi: str, max_chars: int = 160000):
        return {
            "text": f"Abstract\nSummary.\n\nIntroduction\nExample introduction text for {doi}.\n\n2. Scope and organization\nBody.",
        }

    def scopus_abstract(self, identifier: str, identifier_type: str = "doi", view: str = "FULL"):
        return {
            "abstracts-retrieval-response": {
                "coredata": {
                    "dc:title": f"Full metadata for {identifier}",
                    "dc:description": f"Full Scopus abstract for {identifier}.",
                    "prism:doi": identifier if identifier_type == "doi" else "",
                    "prism:coverDate": "2025-01-01",
                    "prism:publicationName": "Nature Reviews Materials",
                },
                "authors": {
                    "author": [
                        {"ce:given-name": "Alice", "ce:surname": "Author", "ce:indexed-name": "Author A."},
                        {"ce:given-name": "Bob", "ce:surname": "Writer", "ce:indexed-name": "Writer B."},
                    ]
                },
            }
        }


class EmptyElsevierClient:
    def scopus_search(self, query: str, count: int = 25, start: int = 0):
        return {"query": query, "entries": []}


def _seed_files(root: Path) -> tuple[Path, Path, Path]:
    outline = root / "outline.md"
    outline.write_text("# Demo review\n\n## 2.1 Solvation structure\n", encoding="utf-8")
    library = root / "library.csv"
    pd.DataFrame(
        [
            {
                "number": 1,
                "ZoteroKey": "ABC123",
                "Title": "Existing project paper",
                "DOI": "10.1000/existing",
                "Abstract Note": "Existing abstract.",
                "Tags": "RE001; #2.1",
                "最直接相关章节": "2.1",
                "核心贡献与应用点": "Direct body evidence.",
                "分类理由": "Body section seed.",
            },
            {
                "number": 99,
                "ZoteroKey": "IRRELEVANT",
                "Title": "Irrelevant untagged project paper",
                "DOI": "10.1000/irrelevant",
                "Abstract Note": "This row has no section tag and should not enter the introduction pack.",
            }
        ]
    ).to_csv(library, index=False, encoding="utf-8-sig")
    classification = root / "classification.csv"
    pd.DataFrame(
        [
            {
                "编号": "RE001",
                "ZoteroKey": "ABC123",
                "最直接相关章节": "2.1",
                "间接相关章节": "",
                "核心贡献与应用点": "Direct body evidence.",
                "置信度": "0.9",
                "分类理由": "Body section seed.",
            }
        ]
    ).to_csv(classification, index=False, encoding="utf-8-sig")
    return outline, library, classification


def _many_seed_files(root: Path, count: int = 101) -> tuple[Path, Path]:
    outline = root / "outline_many.md"
    outline.write_text("# Demo review\n\n## 2.1 Solvation structure\n", encoding="utf-8")
    library = root / "library_many.csv"
    rows = []
    for idx in range(1, count + 1):
        rows.append(
            {
                "number": idx,
                "ZoteroKey": f"KEY{idx:03d}",
                "Title": f"Tagged paper {idx:03d}",
                "DOI": f"10.1000/tagged-{idx}",
                "Abstract Note": f"Abstract for tagged paper {idx:03d}.",
                "Tags": f"RE{idx:03d}; #2.1",
                "最直接相关章节": "2.1",
            }
        )
    pd.DataFrame(rows).to_csv(library, index=False, encoding="utf-8-sig")
    return outline, library


def test_introduction_combined_library_splits_seed_context_parts() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline, library = _many_seed_files(root, count=101)
        stage4_root = root / "runs" / "stage4_sections"
        os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(stage4_root)
        os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "queue")
        try:
            intro = make_stage4_introduction_workspace(outline, library, stage4_root, section="1").section_dir
            result = prepare_stage4_introduction_inputs(
                intro,
                scopus_query="DOCTYPE(re)",
                max_reviews=1,
                client=EmptyElsevierClient(),
            )
            assert len(result.combined_library_context_files) == 2
            assert "Tagged paper 001" in result.combined_library_context_files[0].read_text(encoding="utf-8")
            assert "Tagged paper 101" in result.combined_library_context_files[1].read_text(encoding="utf-8")
            index_text = result.combined_library_md.read_text(encoding="utf-8")
            assert "INTRO_combined_library_part_001.md" in index_text
            assert "INTRO_combined_library_part_002.md" in index_text
        finally:
            os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)
            os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)


def test_introduction_prep_writes_combined_library_body_and_exemplars() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline, library, classification = _seed_files(root)
        stage4_root = root / "runs" / "stage4_sections"
        os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(stage4_root)
        os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "queue")
        os.environ["REVIEWFLOW_ZOTERO_INDEX_PATH"] = str(root / "zotero_index.sqlite")
        try:
            body = make_stage4_workspace(outline, library, classification, stage4_root, section="2.1").section_dir
            (body / "03_outputs" / "09_section_draft.md").write_text("# 2.1 Draft\n\nCompleted body section [RE001].\n", encoding="utf-8")
            intro = make_stage4_introduction_workspace(outline, library, stage4_root, section="1").section_dir
            prep_prompt = intro / "02_ai_prompts" / "SECTION_1_INTRO_REVIEW_QUEUE_MCP_PROMPT.md"
            assert prep_prompt.exists()
            prep_text = prep_prompt.read_text(encoding="utf-8")
            assert "FINAL_SCOPUS_QUERY" in prep_text
            assert "stage4_queue_introduction_reviews" in prep_text
            assert "execute_library_ops_plan" in prep_text
            assert "不要调用 `execute_library_ops_plan`" in prep_text
            reselect_prompt = intro / "02_ai_prompts" / "SECTION_1_INTRO_EXEMPLAR_RESELECT_MCP_PROMPT.md"
            assert reselect_prompt.exists()
            reselect_text = reselect_prompt.read_text(encoding="utf-8")
            assert "不要重新检索 Scopus" in reselect_text
            assert "stage4_select_introduction_exemplars" in reselect_text
            step8_prompt = intro / "02_ai_prompts" / "SECTION_1_LOCAL_EVIDENCE_RESOLVER_PROMPT.md"
            step8_text = step8_prompt.read_text(encoding="utf-8")
            assert "ReviewFlow Introduction Step 8 override" in step8_text
            assert "不要仅因为它不是 original research article 就降级" in step8_text

            result = prepare_stage4_introduction_inputs(
                intro,
                scopus_query="DOCTYPE(re)",
                max_reviews=2,
                client=FakeElsevierClient(),
            )

            combined = result.combined_library_csv.read_text(encoding="utf-8-sig")
            assert "Existing project paper" in combined
            assert "Irrelevant untagged project paper" not in combined
            assert "Top review on solvation interfaces" in combined
            assert "scopus_top_review" in combined
            assert "RE002" in combined
            assert result.combined_library_context_files
            context_text = result.combined_library_context_files[0].read_text(encoding="utf-8")
            assert "Existing abstract." in context_text
            assert "Direct sections: 2.1" in context_text
            assert "Full Scopus abstract" in context_text
            assert "Completed body section" in result.merged_body_file.read_text(encoding="utf-8")
            assert len(result.exemplar_files) == 2
            assert "Example introduction text" in result.exemplar_files[0].read_text(encoding="utf-8")

            plan = json.loads((root / "queue" / "plans" / f"{result.library_ops_plan_ids[0]}.json").read_text(encoding="utf-8"))
            assert "AI引言综述" in plan["target_tags"]
            assert "RE002" in plan["target_tags"]
            assert "#1" in plan["target_tags"]
            assert plan["metadata"]["fields"]["abstractNote"].startswith("Full Scopus abstract")
            assert plan["metadata"]["creators"][0]["lastName"] == "Author"

            pack = make_stage4_online_input_pack(intro, phase="AB", prepare_introduction=False)
            with zipfile.ZipFile(pack.zip_file) as zf:
                names = set(zf.namelist())
            assert "section_context/01_inputs/INTRO_combined_library.csv" in names
            assert "section_context/01_inputs/INTRO_combined_library_part_001.md" in names
            assert "section_context/01_inputs/INTRO_review_library.csv" in names
            assert "section_context/01_inputs/INTRO_merged_body_sections.md" in names
            prompt = pack.prompt_file.read_text(encoding="utf-8")
            assert "合并后的全量文献库" in prompt
            assert "引言特殊章节" in prompt
        finally:
            os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)
            os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)
            os.environ.pop("REVIEWFLOW_ZOTERO_INDEX_PATH", None)


def test_introduction_context_review_does_not_create_research_article_blocker() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline, library, _classification = _seed_files(root)
        stage4_root = root / "runs" / "stage4_sections"
        os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(stage4_root)
        try:
            intro = make_stage4_introduction_workspace(outline, library, stage4_root, section="1").section_dir
            pd.DataFrame(
                [
                    {
                        "candidate_id": "INTRO_REVIEW:10.1000/review",
                        "normalized_ref_id": "RE099",
                        "paragraph_id": "INTRO",
                        "title": "Review for introduction framing",
                        "doi": "10.1000/review",
                        "source": "scopus_top_review_search",
                        "publication_type": "review_article",
                        "study_type": "review_context",
                        "research_article_priority": "context_only_review",
                        "non_research_justification": "Introduction background/exemplar review corpus; not used as core experimental evidence.",
                        "decision": "adopted_for_introduction_context",
                        "status": "synced",
                        "zotero_sync_status": "synced_or_applied",
                    }
                ]
            ).to_csv(intro / "05_audit" / "supplement_candidate_register.csv", index=False, encoding="utf-8-sig")

            refresh_stage4_progress(intro)

            todo_text = (intro / "05_audit" / "evidence_closure_todo_register.csv").read_text(encoding="utf-8-sig")
            assert "research_article_type_validation" not in todo_text
            assert "SUPP:INTRO_REVIEW:10.1000/review" in todo_text
        finally:
            os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)


def test_introduction_queue_then_prepare_reuses_review_library() -> None:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        outline, library, classification = _seed_files(root)
        stage4_root = root / "runs" / "stage4_sections"
        os.environ["REVIEWFLOW_STAGE4_ROOT"] = str(stage4_root)
        os.environ["REVIEWFLOW_PLAN_QUEUE_DIR"] = str(root / "queue")
        os.environ["REVIEWFLOW_ZOTERO_INDEX_PATH"] = str(root / "zotero_index.sqlite")
        try:
            intro = make_stage4_introduction_workspace(outline, library, stage4_root, section="1").section_dir
            queued = queue_stage4_introduction_reviews(
                intro,
                scopus_query="DOCTYPE(re)",
                max_reviews=2,
                client=FakeElsevierClient(),
            )
            assert queued.review_count == 2
            assert (intro / "01_inputs" / "INTRO_REVIEW_QUEUE_SUMMARY.json").exists()
            selection = select_stage4_introduction_exemplars(
                intro,
                selections_json=json.dumps(
                    [
                        {"doi": "10.1000/top-review-2", "reason": "Best structure exemplar.", "narrative_function": "Problem-to-scope transition."},
                        {"doi": "10.1000/top-review-1", "reason": "Best background exemplar.", "narrative_function": "Broad field framing."},
                    ]
                ),
                rationale="These two reviews best match the introduction narrative.",
            )
            assert selection.selected_count == 2
            assert (intro / "01_inputs" / "INTRO_EXEMPLAR_SELECTION.json").exists()

            result = prepare_stage4_introduction_inputs(
                intro,
                max_reviews=2,
                client=FakeElsevierClient(),
            )
            assert result.review_count == 2
            assert result.library_ops_plan_ids == queued.library_ops_plan_ids
            assert result.combined_library_csv.exists()
            exemplar_text = result.exemplar_files[0].read_text(encoding="utf-8")
            assert "10.1000/top-review-2" in exemplar_text
            assert "Best structure exemplar." in exemplar_text
        finally:
            os.environ.pop("REVIEWFLOW_STAGE4_ROOT", None)
            os.environ.pop("REVIEWFLOW_PLAN_QUEUE_DIR", None)
            os.environ.pop("REVIEWFLOW_ZOTERO_INDEX_PATH", None)
