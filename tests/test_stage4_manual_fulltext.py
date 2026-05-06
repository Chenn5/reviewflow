from __future__ import annotations

import csv
import tempfile
from pathlib import Path

from reviewflow.step07.stage4_workspace import register_stage4_manual_fulltext_pdf


def test_register_manual_fulltext_pdf_keeps_request_pending_for_ai_read() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "2.1"
        audit = ws / "05_audit"
        audit.mkdir(parents=True)
        (ws / "00_overview").mkdir(parents=True)
        register = audit / "fulltext_request_register.csv"
        headers = [
            "request_id",
            "ref_or_doi",
            "zotero_key",
            "title",
            "paragraph_id",
            "status",
            "used_in_current_draft",
            "resolved_file_or_note",
            "library_ops_plan_id",
            "manual_supply_instruction",
        ]
        with register.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerow({
                "request_id": "FT:10.1002/example",
                "ref_or_doi": "10.1002/example",
                "title": "Demo Article",
                "paragraph_id": "P01",
                "status": "failed_needs_manual_supply",
                "used_in_current_draft": "no",
            })

        pdf = Path(tmp) / "main.pdf"
        pdf.write_bytes(b"%PDF-1.7\nDemo Article\nAbstract\nMain text\n%%EOF\n")
        payload = register_stage4_manual_fulltext_pdf(
            ws,
            pdf_path=pdf,
            request_id="FT:10.1002/example",
            ref_or_doi="10.1002/example",
            title="Demo Article",
            paragraph_id="P01",
            library_ops_plan_id="manual_pdf_attach_demo",
            attach_report=str(Path(tmp) / "report.json"),
        )

        assert payload["status"] == "manual_pdf_attached_needs_ai_read"
        with register.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        assert rows[0]["status"] == "manual_pdf_attached_needs_ai_read"
        assert rows[0]["used_in_current_draft"] == "no"
        assert rows[0]["library_ops_plan_id"] == "manual_pdf_attach_demo"
        assert "读取正文" in rows[0]["manual_supply_instruction"]

        progress = ws / "stage4_progress.json"
        assert progress.exists()

from reviewflow.step07.stage4_workspace import refresh_stage4_progress, register_stage4_manual_supplement_sync


def test_evidence_closure_todo_table_exposes_manual_ui_actions() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "2.1"
        audit = ws / "05_audit"
        audit.mkdir(parents=True)
        (ws / "00_overview").mkdir(parents=True)

        ft_register = audit / "fulltext_request_register.csv"
        with ft_register.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "request_id", "ref_or_doi", "zotero_key", "title", "paragraph_id",
                "status", "used_in_current_draft", "blocking_level", "manual_supply_instruction",
            ])
            writer.writeheader()
            writer.writerow({
                "request_id": "FT:10.1002/manual",
                "ref_or_doi": "10.1002/manual",
                "title": "Manual fulltext paper",
                "paragraph_id": "P02",
                "status": "failed_needs_manual_supply",
                "used_in_current_draft": "no",
                "blocking_level": "blocks_step9",
            })

        supp_register = audit / "supplement_candidate_register.csv"
        with supp_register.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "candidate_id", "doi", "title", "paragraph_id", "status",
                "decision", "zotero_sync_status", "blocking_level", "manual_sync_instruction",
                "publication_type", "study_type", "research_article_priority",
            ])
            writer.writeheader()
            writer.writerow({
                "candidate_id": "SUPP:10.1002/supp",
                "doi": "10.1002/supp",
                "title": "Supplemental research article",
                "paragraph_id": "P02",
                "status": "accepted_for_draft",
                "decision": "core_direct_adopt",
                "zotero_sync_status": "queued_for_watcher",
                "blocking_level": "blocks_step9",
                "publication_type": "research_article",
                "research_article_priority": "preferred_research_article",
            })

        refresh_stage4_progress(ws)
        todo_path = audit / "evidence_closure_todo_register.csv"
        rows = list(csv.DictReader(todo_path.open("r", encoding="utf-8-sig", newline="")))
        ft_rows = [r for r in rows if r["task_type"] == "fulltext_fetch_or_read"]
        supp_rows = [r for r in rows if r["task_type"] == "supplement_zotero_sync_or_decision"]
        assert ft_rows and ft_rows[0]["ui_manual_pdf_enabled"] == "yes"
        assert ft_rows[0]["ui_primary_action"] == "manual_pdf"
        assert supp_rows and supp_rows[0]["ui_manual_supp_sync_enabled"] == "yes"
        assert supp_rows[0]["ui_primary_action"] == "manual_supp_sync"

        payload = register_stage4_manual_supplement_sync(
            ws,
            candidate_id="SUPP:10.1002/supp",
            doi="10.1002/supp",
            zotero_key="XYZ123",
            title="Supplemental research article",
            paragraph_id="P02",
            sync_note="Manual remote Zotero sync completed.",
        )
        assert payload["status"] == "manual_zotero_synced"
        rows_after = list(csv.DictReader(todo_path.open("r", encoding="utf-8-sig", newline="")))
        synced = [r for r in rows_after if r["task_id"].startswith("SUPP:")]
        assert synced
        assert synced[0]["status"] == "resolved"
        assert synced[0]["resolved_by"] == "human"
