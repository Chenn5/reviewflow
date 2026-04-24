from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from reviewflow.fulltext import browser_downloader as browser_module
from reviewflow.fulltext.browser_downloader import BrowserFulltextDownloader


class BrowserDownloaderMockTests(unittest.TestCase):
    def test_mock_pdf_response_success(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            downloader = BrowserFulltextDownloader(profile_dir=str(Path(tmp) / "profile"), downloads_dir=str(Path(tmp) / "downloads"))
            result = downloader._save_response_payload(
                doi="10.1002/example",
                publisher="wiley",
                url="https://onlinelibrary.wiley.com/doi/pdf/10.1002/example",
                final_url="https://onlinelibrary.wiley.com/doi/pdf/10.1002/example",
                body=b"%PDF-1.7\nbody\n%%EOF\n",
                content_type="application/pdf",
                attempted_candidates=[],
            )
            self.assertTrue(result.ok)
            self.assertTrue(result.downloaded_file)
            self.assertTrue(Path(result.downloaded_file).exists())
            self.assertEqual(result.content_type, "application/pdf")

    def test_mock_html_login_page_needs_login(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            downloader = BrowserFulltextDownloader(profile_dir=str(Path(tmp) / "profile"), downloads_dir=str(Path(tmp) / "downloads"))
            result = downloader._save_response_payload(
                doi="10.1002/example",
                publisher="wiley",
                url="https://onlinelibrary.wiley.com/doi/pdf/10.1002/example",
                final_url="https://onlinelibrary.wiley.com/action/showLogin",
                body=b"<html>Institutional Login OpenAthens Sign in</html>",
                content_type="text/html",
                attempted_candidates=[],
            )
            self.assertFalse(result.ok)
            self.assertTrue(result.needs_login)
            self.assertEqual(result.error, "login_required")

    def test_mock_no_pdf_response(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            downloader = BrowserFulltextDownloader(profile_dir=str(Path(tmp) / "profile"), downloads_dir=str(Path(tmp) / "downloads"))
            result = downloader._save_response_payload(
                doi="10.1002/example",
                publisher="wiley",
                url="https://onlinelibrary.wiley.com/doi/10.1002/example",
                final_url="https://onlinelibrary.wiley.com/doi/10.1002/example",
                body=b"<html><body>Article landing page without a PDF link</body></html>",
                content_type="text/html",
                attempted_candidates=[],
            )
            self.assertFalse(result.ok)
            self.assertFalse(result.needs_login)
            self.assertEqual(result.error, "no_pdf_found")

    def test_open_debug_browser_builds_local_cdp_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            completed = Mock(returncode=0, stdout="", stderr="")
            with patch.object(browser_module.sys, "platform", "darwin"), \
                patch.object(browser_module.subprocess, "run", return_value=completed) as run_mock, \
                patch.object(browser_module, "browser_cdp_status", return_value={"ok": True, "cdp_url": "http://127.0.0.1:9222"}):
                payload = browser_module.open_debug_browser(
                    publisher="acs",
                    doi="10.1021/jacs.6c00787",
                    profile_dir=Path(tmp) / "profile",
                    browser_channel="chrome",
                    cdp_port=9222,
                    wait_seconds=0,
                )
            self.assertTrue(payload["ok"])
            self.assertIn("pubs.acs.org", payload["url"])
            command = run_mock.call_args.args[0]
            self.assertIn("--remote-debugging-port=9222", command)
            self.assertIn("--user-data-dir=" + str((Path(tmp) / "profile").resolve()), command)
            self.assertNotIn("cookie", " ".join(command).lower())

    def test_browser_session_config_uses_reviewflow_default_port(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            cfg = browser_module.browser_session_config(profile_dir="/tmp/reviewflow-profile", browser_channel="chrome")
        self.assertEqual(cfg["cdp_port"], 9224)
        self.assertEqual(cfg["cdp_url"], "http://127.0.0.1:9224")
        self.assertFalse(cfg["enabled"])
        self.assertFalse(cfg["cookie_values_exposed"])

    def test_browser_session_enabled_from_env(self) -> None:
        with patch.dict(os.environ, {"REVIEWFLOW_BROWSER_SESSION_ENABLED": "1", "REVIEWFLOW_BROWSER_CDP_PORT": "9333"}, clear=True):
            self.assertTrue(browser_module.browser_session_enabled())
            self.assertEqual(browser_module.default_browser_cdp_url(), "http://127.0.0.1:9333")

    def test_choose_attached_page_prefers_matching_doi_page(self) -> None:
        page1 = Mock(url="https://pubs.acs.org/action/showLogin")
        page2 = Mock(url="https://pubs.acs.org/doi/10.1021/jacs.6c00787")
        chosen = browser_module._choose_attached_page(
            [page1, page2],
            "10.1021/jacs.6c00787",
            "https://pubs.acs.org/doi/10.1021/jacs.6c00787",
        )
        self.assertIs(chosen, page2)

    def test_choose_attached_page_ignores_same_host_other_article(self) -> None:
        page = Mock(url="https://pubs.rsc.org/en/content/articlelanding/2026/sc/d6sc02232d")
        chosen = browser_module._choose_attached_page(
            [page],
            "10.1039/d5cc03941j",
            "https://pubs.rsc.org/en/content/articlelanding/2025/cc/d5cc03941j",
        )
        self.assertIsNone(chosen)

    def test_extract_wiley_pdfdirect_from_epdf_html(self) -> None:
        html = r'''
        <a href="/doi/epdf/10.1002/adma.202521047">PDF</a>
        <script>var pdf="/doi/pdfdirect/10.1002/adma.202521047?download\u003dtrue";</script>
        '''
        urls = browser_module._extract_pdf_urls_from_html(
            html,
            "https://advanced.onlinelibrary.wiley.com/doi/epdf/10.1002/adma.202521047",
        )
        self.assertIn("https://advanced.onlinelibrary.wiley.com/doi/pdfdirect/10.1002/adma.202521047?download=true", urls)

    def test_filter_pdf_urls_for_doi_excludes_other_rsc_article(self) -> None:
        urls = [
            "https://pubs.rsc.org/en/content/articlepdf/2025/CC/D5CC03941J",
            "https://pubs.rsc.org/en/content/articlepdf/2026/sc/d6sc02232d",
        ]
        filtered = browser_module._filter_pdf_urls_for_doi(urls, "10.1039/d5cc03941j")
        self.assertEqual(filtered, ["https://pubs.rsc.org/en/content/articlepdf/2025/CC/D5CC03941J"])


if __name__ == "__main__":
    unittest.main()
