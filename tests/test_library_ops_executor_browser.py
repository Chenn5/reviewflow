from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reviewflow.fulltext.browser_downloader import BrowserDownloadResult
from reviewflow.library_ops import executor as executor_mod
from reviewflow.library_ops.executor import apply_existing_execution, attach_manual_pdf_to_zotero, execute_plan
from reviewflow.library_ops.queue import create_plan
from reviewflow.zotero.macos_auto_apply import AutoApplyResult


def _resolution() -> dict:
    return {
        "doi": "10.1002/example",
        "title": "Example Wiley Paper",
        "publisher": "wiley",
        "publisher_route": "wiley",
        "recommended_route": "institutional_browser",
        "landing_url": "https://onlinelibrary.wiley.com/doi/10.1002/example",
        "browser_landing_url": "https://onlinelibrary.wiley.com/doi/10.1002/example",
        "browser_candidate_urls": ["https://onlinelibrary.wiley.com/doi/pdf/10.1002/example"],
        "candidates": [],
        "chosen_candidate": None,
    }


class ExecutorBrowserTests(unittest.TestCase):
    def test_ingest_metadata_is_enriched_from_scopus_when_plan_is_sparse(self) -> None:
        scopus_metadata = {
            "itemType": "journalArticle",
            "fields": {
                "title": "Full Scopus Title",
                "DOI": "10.1000/full",
                "date": "2025",
                "publicationTitle": "Nature Reviews Materials",
                "abstractNote": "Full Scopus abstract.",
            },
            "creators": [{"creatorType": "author", "firstName": "A.", "lastName": "Author"}],
            "source": "scopus_abstract",
        }
        with patch("reviewflow.library_ops.executor._scopus_item_metadata", return_value=scopus_metadata), \
            patch("reviewflow.library_ops.executor._crossref_item_metadata", side_effect=AssertionError("Scopus enrichment should be sufficient")):
            metadata = executor_mod._ensure_metadata(
                {
                    "title": "Sparse title",
                    "doi": "10.1000/full",
                    "metadata": {
                        "itemType": "journalArticle",
                        "fields": {
                            "title": "Sparse title",
                            "DOI": "10.1000/full",
                            "abstractNote": "",
                        },
                        "creators": [],
                    },
                }
            )

        self.assertEqual(metadata["fields"]["title"], "Sparse title")
        self.assertEqual(metadata["fields"]["abstractNote"], "Full Scopus abstract.")
        self.assertEqual(metadata["creators"][0]["lastName"], "Author")

    def test_auto_apply_report_timeout_defaults_to_sixty_seconds(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(executor_mod._auto_apply_report_timeout_seconds(), 60.0)

    def test_auto_apply_uses_configurable_lock_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lock_path = root / "locks" / "zotero.lock"
            js = root / "local_apply_bundle.js"
            bundle = root / "local_apply_bundle.json"
            report = root / "local_apply_report.json"
            js.write_text("return true;", encoding="utf-8")
            bundle.write_text(json.dumps({"schema_version": "reviewflow.library_ops_bundle.v1", "operations": []}), encoding="utf-8")
            saw_existing_lock: list[bool] = []

            def fake_auto_apply(js_path):
                saw_existing_lock.append(lock_path.exists())
                report.write_text(
                    json.dumps({"summary": {"total": 1, "ok": 1, "errors": 0}, "report": []}),
                    encoding="utf-8",
                )
                return AutoApplyResult(True, "osascript", f"triggered:{Path(js_path).name}")

            with patch.dict(
                os.environ,
                {
                    "REVIEWFLOW_ZOTERO_AUTO_APPLY_LOCK": str(lock_path),
                    "REVIEWFLOW_AUTO_APPLY_REPORT_TIMEOUT_MS": "0",
                },
            ), patch("reviewflow.library_ops.executor.apply_bundle_via_zotero_connector", return_value=type("BridgeUnavailable", (), {"ok": False, "available": False, "message": "unavailable"})()), \
                patch("reviewflow.library_ops.executor.auto_apply_js_in_zotero", side_effect=fake_auto_apply):
                ok, message = executor_mod._auto_apply_js_and_wait_for_report(js, report, bundle)

            self.assertTrue(ok)
            self.assertTrue(lock_path.exists())
            self.assertEqual(saw_existing_lock, [True])
            self.assertIn("apply report confirmed", message)

    def test_auto_apply_prefers_zotero_connector_bridge(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            js = root / "local_apply_bundle.js"
            bundle = root / "local_apply_bundle.json"
            report = root / "local_apply_report.json"
            js.write_text("return true;", encoding="utf-8")
            bundle.write_text(json.dumps({"schema_version": "reviewflow.library_ops_bundle.v1", "operations": []}), encoding="utf-8")

            class BridgeResult:
                ok = True
                available = True
                message = "bridge applied"

            def fake_bridge(_bundle_path):
                report.write_text(json.dumps({"summary": {"total": 0, "ok": 0, "errors": 0}, "report": []}), encoding="utf-8")
                return BridgeResult()

            with patch.dict(os.environ, {"REVIEWFLOW_AUTO_APPLY_REPORT_TIMEOUT_MS": "0"}), \
                patch("reviewflow.library_ops.executor.apply_bundle_via_zotero_connector", side_effect=fake_bridge), \
                patch("reviewflow.library_ops.executor.auto_apply_js_in_zotero") as auto_mock:
                ok, message = executor_mod._auto_apply_js_and_wait_for_report(js, report, bundle)

            self.assertTrue(ok)
            self.assertIn("bridge applied", message)
            auto_mock.assert_not_called()

    def test_auto_apply_requires_local_apply_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "tag_update",
                {
                    "item_key": "ABC12345",
                    "target_collection": "APRreview",
                    "add_tags": ["#3.1"],
                },
                root=root,
                source="test",
                profile="local",
            )

            with patch.dict(os.environ, {"REVIEWFLOW_AUTO_APPLY_REPORT_TIMEOUT_MS": "0"}), \
                patch(
                    "reviewflow.library_ops.executor.auto_apply_js_in_zotero",
                    return_value=AutoApplyResult(True, "osascript", "triggered"),
                ):
                artifacts = execute_plan(plan, root=root, auto_apply_zotero=True)

            self.assertFalse(artifacts.auto_apply_ok)
            self.assertIn("no apply report appeared", artifacts.auto_apply_message)
            report = json.loads(Path(artifacts.report_json).read_text(encoding="utf-8"))
            self.assertFalse(report["auto_apply_ok"])

    def test_auto_apply_confirms_successful_local_apply_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "tag_update",
                {
                    "item_key": "ABC12345",
                    "target_collection": "APRreview",
                    "add_tags": ["#3.1"],
                },
                root=root,
                source="test",
                profile="local",
            )

            def fake_auto_apply(js_path):
                report = Path(js_path).with_name("local_apply_report.json")
                report.write_text(
                    json.dumps({"summary": {"total": 1, "ok": 1, "errors": 0, "dry_run": False}, "report": []}),
                    encoding="utf-8",
                )
                return AutoApplyResult(True, "osascript", "triggered")

            with patch.dict(os.environ, {"REVIEWFLOW_AUTO_APPLY_REPORT_TIMEOUT_MS": "0"}), \
                patch("reviewflow.library_ops.executor.auto_apply_js_in_zotero", side_effect=fake_auto_apply):
                artifacts = execute_plan(plan, root=root, auto_apply_zotero=True)

            self.assertTrue(artifacts.auto_apply_ok)
            self.assertIn("apply report confirmed", artifacts.auto_apply_message)
            report = json.loads(Path(artifacts.report_json).read_text(encoding="utf-8"))
            self.assertTrue(report["auto_apply_ok"])

    def test_browser_download_success_generates_attach_bundle_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "fulltext_fetch",
                {
                    "doi": "10.1002/example",
                    "title": "Example Wiley Paper",
                    "publisher_hint": "wiley",
                    "target_tags": ["全文已补"],
                    "metadata": {"itemType": "journalArticle", "fields": {"title": "Example Wiley Paper", "DOI": "10.1002/example"}},
                    "browser_fallback": True,
                },
                root=root,
                source="test",
                profile="local",
            )

            def fake_download(self, **_kwargs):
                pdf = Path(self.downloads_dir) / "wiley.pdf"
                pdf.parent.mkdir(parents=True, exist_ok=True)
                pdf.write_bytes(b"%PDF-1.7\nbody\n%%EOF\n")
                return BrowserDownloadResult(
                    ok=True,
                    doi="10.1002/example",
                    publisher="wiley",
                    landing_url="https://onlinelibrary.wiley.com/doi/10.1002/example",
                    final_url="https://onlinelibrary.wiley.com/doi/pdf/10.1002/example",
                    downloaded_file=str(pdf),
                    text_excerpt_file=None,
                    content_type="application/pdf",
                    file_size=pdf.stat().st_size,
                    sha256="abc",
                    route="browser:wiley",
                    attempted_candidates=[{"url": "https://onlinelibrary.wiley.com/doi/pdf/10.1002/example", "status": "downloaded"}],
                    needs_login=False,
                    login_prompted=False,
                    error=None,
                    warnings=[],
                )

            with patch("reviewflow.library_ops.executor.resolve_fulltext", return_value=_resolution()), patch("reviewflow.library_ops.executor.find_best_item", return_value=None), patch("reviewflow.fulltext.browser_downloader.BrowserFulltextDownloader.download_by_doi", fake_download):
                artifacts = execute_plan(plan, root=root, prefer_browser=True, dry_run_js=True, allow_browser_fallback=True)

            bundle = json.loads(Path(artifacts.bundle_json).read_text(encoding="utf-8"))
            self.assertTrue(any(op.get("action") == "attach_pdf" for op in bundle["operations"]))
            report = json.loads(Path(artifacts.report_json).read_text(encoding="utf-8"))
            self.assertTrue(report["browser_used"])
            self.assertTrue(report["download_ok"])
            self.assertTrue(report["pdf_valid"])
            self.assertEqual(report["failure_reason"], "")
            self.assertTrue(report["attempted_candidates"])

    def test_browser_download_failure_does_not_attach_invalid_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "fulltext_fetch",
                {
                    "doi": "10.1002/example",
                    "title": "Example Wiley Paper",
                    "publisher_hint": "wiley",
                    "target_tags": ["全文待补"],
                    "metadata": {"itemType": "journalArticle", "fields": {"title": "Example Wiley Paper", "DOI": "10.1002/example"}},
                    "browser_fallback": True,
                },
                root=root,
                source="test",
                profile="local",
            )

            def fake_download(self, **_kwargs):
                return BrowserDownloadResult(
                    ok=False,
                    doi="10.1002/example",
                    publisher="wiley",
                    landing_url="https://onlinelibrary.wiley.com/doi/10.1002/example",
                    final_url="https://onlinelibrary.wiley.com/action/showLogin",
                    downloaded_file=None,
                    text_excerpt_file=None,
                    content_type="text/html",
                    file_size=None,
                    sha256=None,
                    route="browser:wiley",
                    attempted_candidates=[{"url": "https://onlinelibrary.wiley.com/doi/pdf/10.1002/example", "status": "login_required"}],
                    needs_login=True,
                    login_prompted=False,
                    error="login_required",
                    warnings=[],
                )

            with patch("reviewflow.library_ops.executor.resolve_fulltext", return_value=_resolution()), patch("reviewflow.library_ops.executor.find_best_item", return_value=None), patch("reviewflow.fulltext.browser_downloader.BrowserFulltextDownloader.download_by_doi", fake_download):
                artifacts = execute_plan(plan, root=root, prefer_browser=True, dry_run_js=True, allow_browser_fallback=True, interactive_login=False)

            bundle = json.loads(Path(artifacts.bundle_json).read_text(encoding="utf-8"))
            self.assertFalse(any(op.get("action") == "attach_pdf" for op in bundle["operations"]))
            report = json.loads(Path(artifacts.report_json).read_text(encoding="utf-8"))
            self.assertTrue(report["browser_used"])
            self.assertFalse(report["download_ok"])
            self.assertFalse(report["pdf_valid"])
            self.assertEqual(report["failure_reason"], "login_required")

    def test_browser_download_supporting_information_does_not_attach(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "fulltext_fetch",
                {
                    "doi": "10.1002/example",
                    "title": "Example Wiley Paper",
                    "publisher_hint": "wiley",
                    "metadata": {"itemType": "journalArticle", "fields": {"title": "Example Wiley Paper", "DOI": "10.1002/example"}},
                    "browser_fallback": True,
                },
                root=root,
                source="test",
                profile="local",
            )

            def fake_download(self, **_kwargs):
                pdf = Path(self.downloads_dir) / "example_si_001.pdf"
                pdf.parent.mkdir(parents=True, exist_ok=True)
                pdf.write_bytes(b"%PDF-1.7\nSupporting Information for Example Wiley Paper\n%%EOF\n")
                return BrowserDownloadResult(
                    ok=True,
                    doi="10.1002/example",
                    publisher="wiley",
                    landing_url="https://onlinelibrary.wiley.com/doi/10.1002/example",
                    final_url="https://onlinelibrary.wiley.com/doi/pdf/10.1002/example",
                    downloaded_file=str(pdf),
                    text_excerpt_file=None,
                    content_type="application/pdf",
                    file_size=pdf.stat().st_size,
                    sha256="abc",
                    route="browser:wiley",
                    attempted_candidates=[{"url": "https://onlinelibrary.wiley.com/doi/pdf/10.1002/example", "status": "downloaded"}],
                    needs_login=False,
                    login_prompted=False,
                    error=None,
                    warnings=[],
                )

            with patch("reviewflow.library_ops.executor.resolve_fulltext", return_value=_resolution()), \
                patch("reviewflow.library_ops.executor.find_best_item", return_value=None), \
                patch("reviewflow.fulltext.browser_downloader.BrowserFulltextDownloader.download_by_doi", fake_download):
                artifacts = execute_plan(plan, root=root, prefer_browser=True, dry_run_js=True, allow_browser_fallback=True)

            bundle = json.loads(Path(artifacts.bundle_json).read_text(encoding="utf-8"))
            self.assertFalse(any(op.get("action") == "attach_pdf" for op in bundle["operations"]))
            report = json.loads(Path(artifacts.report_json).read_text(encoding="utf-8"))
            self.assertFalse(report["download_ok"])
            self.assertFalse(report["pdf_valid"])
            self.assertTrue(report["supplementary_pdf_rejected"])
            self.assertIn("supplementary_pdf", report["failure_reason"])

    def test_execute_can_use_attached_debug_browser(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "fulltext_fetch",
                {
                    "doi": "10.1002/example",
                    "title": "Example Wiley Paper",
                    "publisher_hint": "wiley",
                    "metadata": {"itemType": "journalArticle", "fields": {"title": "Example Wiley Paper", "DOI": "10.1002/example"}},
                    "browser_fallback": True,
                },
                root=root,
                source="test",
                profile="local",
            )
            pdf = root / "attached.pdf"
            pdf.write_bytes(b"%PDF-1.7\nbody\n%%EOF\n")
            attached_result = BrowserDownloadResult(
                ok=True,
                doi="10.1002/example",
                publisher="wiley",
                landing_url="https://onlinelibrary.wiley.com/doi/10.1002/example",
                final_url="https://onlinelibrary.wiley.com/doi/pdf/10.1002/example",
                downloaded_file=str(pdf),
                text_excerpt_file=None,
                content_type="application/pdf",
                file_size=pdf.stat().st_size,
                sha256="abc",
                route="browser-cdp",
                attempted_candidates=[{"url": "https://onlinelibrary.wiley.com/doi/pdf/10.1002/example", "source": "cdp_page_fetch", "status": "downloaded"}],
                needs_login=False,
                login_prompted=False,
                error=None,
                warnings=[],
            )

            with patch("reviewflow.library_ops.executor.resolve_fulltext", return_value=_resolution()), \
                patch("reviewflow.library_ops.executor.find_best_item", return_value=None), \
                patch("reviewflow.library_ops.executor.download_from_attached_browser", return_value=attached_result) as attach_mock:
                artifacts = execute_plan(
                    plan,
                    root=root,
                    prefer_browser=True,
                    browser_cdp_url="http://127.0.0.1:9222",
                    dry_run_js=True,
                    allow_browser_fallback=True,
                )

            attach_mock.assert_called_once()
            report = json.loads(Path(artifacts.report_json).read_text(encoding="utf-8"))
            self.assertEqual(report["route"], "browser-cdp")
            self.assertTrue(report["pdf_valid"])

    def test_execute_uses_configured_browser_session_when_enabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "fulltext_fetch",
                {
                    "doi": "10.1002/example",
                    "title": "Example Wiley Paper",
                    "publisher_hint": "wiley",
                    "metadata": {"itemType": "journalArticle", "fields": {"title": "Example Wiley Paper", "DOI": "10.1002/example"}},
                    "browser_fallback": True,
                },
                root=root,
                source="test",
                profile="local",
            )
            pdf = root / "session.pdf"
            pdf.write_bytes(b"%PDF-1.7\nbody\n%%EOF\n")
            session_result = BrowserDownloadResult(
                ok=True,
                doi="10.1002/example",
                publisher="wiley",
                landing_url="https://onlinelibrary.wiley.com/doi/10.1002/example",
                final_url="https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/example",
                downloaded_file=str(pdf),
                text_excerpt_file=None,
                content_type="application/pdf",
                file_size=pdf.stat().st_size,
                sha256="abc",
                route="browser-cdp:wiley",
                attempted_candidates=[{"url": "https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/example", "source": "cdp_page_fetch", "status": "downloaded"}],
                needs_login=False,
                login_prompted=False,
                error=None,
                warnings=[],
            )
            with patch.dict(os.environ, {"REVIEWFLOW_BROWSER_SESSION_ENABLED": "1", "REVIEWFLOW_BROWSER_CDP_URL": "http://127.0.0.1:9444"}), \
                patch("reviewflow.library_ops.executor.resolve_fulltext", return_value=_resolution()), \
                patch("reviewflow.library_ops.executor.find_best_item", return_value=None), \
                patch("reviewflow.library_ops.executor.download_from_attached_browser", return_value=session_result) as attach_mock:
                execute_plan(plan, root=root, prefer_browser=True, dry_run_js=True, allow_browser_fallback=True)
            self.assertEqual(attach_mock.call_args.kwargs["cdp_url"], "http://127.0.0.1:9444")

    def test_apply_existing_execution_replays_bundle_and_marks_processed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan_id = "fulltext_fetch_20260101T000000000000Z_abcd12"
            exec_dir = root / "executions" / plan_id
            exec_dir.mkdir(parents=True)
            (exec_dir / "local_apply_bundle.json").write_text(
                json.dumps(
                    {
                        "schema_version": "reviewflow.library_ops_bundle.v1",
                        "operations": [{"action": "attach_pdf", "doi": "10.1002/example", "file_path": "/tmp/example.pdf"}],
                    }
                ),
                encoding="utf-8",
            )
            (exec_dir / "execution_report.json").write_text(json.dumps({"plan_id": plan_id, "pdf_valid": True}), encoding="utf-8")
            failed_plan = root / "failed" / f"{plan_id}.json"
            failed_plan.parent.mkdir(parents=True)
            failed_plan.write_text(json.dumps({"plan_id": plan_id, "plan_type": "fulltext_fetch"}), encoding="utf-8")
            failed_plan.with_suffix(failed_plan.suffix + ".status.json").write_text(json.dumps({"status": "failed", "plan_id": plan_id}), encoding="utf-8")

            def fake_auto_apply(js_path):
                report = Path(js_path).with_name("local_apply_report.json")
                report.write_text(
                    json.dumps({"summary": {"total": 1, "ok": 1, "errors": 0}, "report": [{"action": "attach_pdf", "status": "attached"}]}),
                    encoding="utf-8",
                )
                return AutoApplyResult(True, "osascript", "triggered")

            with patch("reviewflow.library_ops.executor.auto_apply_js_in_zotero", side_effect=fake_auto_apply), \
                patch.dict(os.environ, {"REVIEWFLOW_AUTO_APPLY_REPORT_TIMEOUT_MS": "0"}):
                payload = apply_existing_execution(plan_id, root=root)

            self.assertTrue(payload["auto_apply_ok"])
            self.assertEqual(payload["status"], "applied")
            self.assertTrue((root / "processed" / f"{plan_id}.json").exists())
            status = json.loads((root / "processed" / f"{plan_id}.json.status.json").read_text(encoding="utf-8"))
            self.assertTrue(status["auto_apply_ok"])
            updated_report = json.loads((exec_dir / "execution_report.json").read_text(encoding="utf-8"))
            self.assertTrue(updated_report["auto_apply_ok"])

    def test_manual_pdf_attach_generates_bundle_without_auto_apply(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf = root / "main_article.pdf"
            pdf.write_bytes(b"%PDF-1.7\nDemo Article\nAbstract\nMain article body\n%%EOF\n")
            with patch("reviewflow.library_ops.executor.find_best_item", return_value=None):
                payload = attach_manual_pdf_to_zotero(
                    pdf_path=pdf,
                    root=root,
                    doi="10.1002/example",
                    title="Demo Article",
                    target_collection="APRreview",
                    target_tags=["#2.1", "全文已补"],
                    dry_run_js=True,
                    auto_apply_zotero=False,
                )
            self.assertEqual(payload["status"], "processed")
            self.assertTrue(payload["pdf_valid"])
            bundle = json.loads(Path(payload["bundle_json"]).read_text(encoding="utf-8"))
            self.assertTrue(any(op.get("action") == "attach_pdf" for op in bundle["operations"]))

    def test_manual_pdf_attach_rejects_supporting_information(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdf = root / "demo_si.pdf"
            pdf.write_bytes(b"%PDF-1.7\nSupporting Information for Demo Article\n%%EOF\n")
            payload = attach_manual_pdf_to_zotero(
                pdf_path=pdf,
                root=root,
                doi="10.1002/example",
                title="Demo Article",
                dry_run_js=True,
                auto_apply_zotero=False,
            )
            self.assertEqual(payload["status"], "failed")
            self.assertFalse(payload["pdf_valid"])
            self.assertTrue(payload["supplementary_pdf_rejected"])



    def test_sciencedirect_direct_resolver_overrides_prefer_browser(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "fulltext_fetch",
                {
                    "doi": "10.1016/j.demo.2024.01.001",
                    "title": "Elsevier demo paper",
                    "publisher_hint": "elsevier",
                    "route_policy": "sciencedirect_mcp_api_first_then_zotero_then_browser",
                    "target_collection": "APRreview",
                    "browser_fallback": True,
                },
                root=root,
                source="test",
                profile="local",
            )
            calls = []

            def fake_resolve_fulltext(doi, title="", publisher_hint=""):
                return {
                    "doi": doi,
                    "title": title,
                    "publisher": "elsevier",
                    "publisher_route": "elsevier",
                    "recommended_route": "sciencedirect_api",
                    "landing_url": f"https://doi.org/{doi}",
                    "browser_landing_url": f"https://doi.org/{doi}",
                    "browser_candidate_urls": ["https://www.sciencedirect.com/science/article/pii/demo"],
                    "candidates": [
                        {
                            "source": "elsevier",
                            "kind": "publisher-pdf",
                            "url": "https://api.elsevier.com/content/article/doi/10.1016/j.demo.2024.01.001?httpAccept=application/pdf",
                            "content_type": "application/pdf",
                        }
                    ],
                    "chosen_candidate": None,
                }

            def fake_download_candidate(candidate, out_dir, *, doi, title):
                calls.append(("direct", candidate["source"]))
                pdf = Path(out_dir) / "elsevier.pdf"
                pdf.parent.mkdir(parents=True, exist_ok=True)
                pdf.write_bytes(b"%PDF-1.7\n1 0 obj <<>> endobj\ntrailer <<>>\n%%EOF\n")
                return {"path": str(pdf), "content_type": "application/pdf"}

            with patch("reviewflow.library_ops.executor.resolve_fulltext", side_effect=fake_resolve_fulltext), \
                patch("reviewflow.library_ops.executor.download_candidate", side_effect=fake_download_candidate), \
                patch("reviewflow.library_ops.executor.download_from_attached_browser", side_effect=AssertionError("browser should not be first")), \
                patch("reviewflow.fulltext.browser_downloader.BrowserFulltextDownloader.download_by_doi", side_effect=AssertionError("browser should not be first")):
                artifacts = execute_plan(plan, root=root, prefer_browser=True, dry_run_js=True, allow_browser_fallback=True)

            self.assertEqual(calls, [("direct", "elsevier")])
            report = json.loads(Path(artifacts.report_json).read_text(encoding="utf-8"))
            self.assertFalse(report["browser_used"])
            self.assertTrue(report["download_ok"])
            self.assertEqual(report["route_policy"], "sciencedirect_mcp_api_first_then_zotero_then_browser")
            self.assertTrue(report["prefer_browser_overridden"])

    def test_direct_download_rejects_supporting_information_and_tries_next_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "fulltext_fetch",
                {
                    "doi": "10.1021/demo.1c00001",
                    "title": "ACS demo paper",
                    "publisher_hint": "acs",
                    "target_collection": "APRreview",
                    "browser_fallback": False,
                },
                root=root,
                source="test",
                profile="local",
            )
            calls: list[str] = []

            def fake_resolve_fulltext(doi, title="", publisher_hint=""):
                return {
                    "doi": doi,
                    "title": title,
                    "publisher": "acs",
                    "publisher_route": "acs",
                    "recommended_route": "crossref_fulltext_link",
                    "landing_url": f"https://doi.org/{doi}",
                    "browser_landing_url": f"https://doi.org/{doi}",
                    "browser_candidate_urls": [],
                    "candidates": [
                        {
                            "source": "crossref",
                            "kind": "publisher-pdf",
                            "url": "https://publisher.example/pdf/first.pdf",
                            "content_type": "application/pdf",
                        },
                        {
                            "source": "crossref",
                            "kind": "publisher-pdf",
                            "url": "https://publisher.example/pdf/main.pdf",
                            "content_type": "application/pdf",
                        },
                    ],
                    "chosen_candidate": None,
                }

            def fake_download_candidate(candidate, out_dir, *, doi, title):
                calls.append(candidate["url"])
                pdf = Path(out_dir) / ("first.pdf" if "first" in candidate["url"] else "main.pdf")
                pdf.parent.mkdir(parents=True, exist_ok=True)
                if "first" in candidate["url"]:
                    pdf.write_bytes(b"%PDF-1.7\nSupporting Information for ACS demo paper\n%%EOF\n")
                else:
                    pdf.write_bytes(b"%PDF-1.7\nACS demo paper\nAbstract\nMain article text\n%%EOF\n")
                return {"path": str(pdf), "content_type": "application/pdf"}

            with patch("reviewflow.library_ops.executor.resolve_fulltext", side_effect=fake_resolve_fulltext), \
                patch("reviewflow.library_ops.executor.download_candidate", side_effect=fake_download_candidate), \
                patch("reviewflow.library_ops.executor.find_best_item", return_value=None):
                artifacts = execute_plan(plan, root=root, dry_run_js=True, allow_browser_fallback=False)

            self.assertEqual(len(calls), 2)
            bundle = json.loads(Path(artifacts.bundle_json).read_text(encoding="utf-8"))
            attach_ops = [op for op in bundle["operations"] if op.get("action") == "attach_pdf"]
            self.assertEqual(len(attach_ops), 1)
            self.assertTrue(attach_ops[0]["file_path"].endswith("main.pdf"))
            report = json.loads(Path(artifacts.report_json).read_text(encoding="utf-8"))
            self.assertTrue(report["pdf_valid"])
            self.assertTrue(any("supplementary_pdf" in str(row.get("error") or row.get("status") or "") for row in report["attempted_candidates"]))

if __name__ == "__main__":
    unittest.main()
