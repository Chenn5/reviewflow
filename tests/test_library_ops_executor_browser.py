from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reviewflow.fulltext.browser_downloader import BrowserDownloadResult
from reviewflow.library_ops.executor import execute_plan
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

if __name__ == "__main__":
    unittest.main()
