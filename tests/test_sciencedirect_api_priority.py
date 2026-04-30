from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reviewflow.library_ops.executor import resolve_doi_and_stage


class ScienceDirectApiPriorityTest(unittest.TestCase):
    def test_sciencedirect_direct_candidate_overrides_prefer_browser(self) -> None:
        resolution = {
            "doi": "10.1016/j.example.2026.01.001",
            "title": "ScienceDirect example",
            "publisher": "elsevier",
            "publisher_route": "elsevier",
            "recommended_route": "sciencedirect_api",
            "landing_url": "https://doi.org/10.1016/j.example.2026.01.001",
            "browser_landing_url": "https://www.sciencedirect.com/science/article/pii/S0000000000000000",
            "browser_candidate_urls": ["https://www.sciencedirect.com/science/article/pii/S0000000000000000/pdfft"],
            "candidates": [
                {
                    "source": "elsevier",
                    "kind": "publisher-pdf",
                    "url": "https://api.elsevier.com/content/article/doi/10.1016/j.example.2026.01.001?httpAccept=application/pdf",
                    "content_type": "application/pdf",
                }
            ],
            "chosen_candidate": None,
        }

        with tempfile.TemporaryDirectory() as td:
            out = Path(td)

            def fake_download(candidate, out_dir, doi, title=""):
                pdf = Path(out_dir) / "elsevier_api.pdf"
                pdf.parent.mkdir(parents=True, exist_ok=True)
                pdf.write_bytes(b"%PDF-1.7\nbody\n%%EOF\n")
                return {"path": str(pdf), "content_type": "application/pdf"}

            with patch("reviewflow.library_ops.executor.resolve_fulltext", return_value=resolution), \
                patch("reviewflow.library_ops.executor.download_candidate", side_effect=fake_download) as direct_mock, \
                patch("reviewflow.library_ops.executor.download_from_attached_browser", side_effect=AssertionError("browser must not be used before ScienceDirect API")), \
                patch("reviewflow.library_ops.executor.BrowserFulltextDownloader.download_by_doi", side_effect=AssertionError("browser must not be used before ScienceDirect API")):
                resolved, downloaded, text_path = resolve_doi_and_stage(
                    "10.1016/j.example.2026.01.001",
                    title="ScienceDirect example",
                    publisher_hint="Elsevier",
                    download_dir=out,
                    prefer_browser=True,
                    browser_cdp_url="",
                    allow_browser_fallback=True,
                )

        self.assertTrue(direct_mock.called)
        self.assertIsNotNone(downloaded)
        self.assertEqual(Path(downloaded).name, "elsevier_api.pdf")
        self.assertTrue(resolved["direct_first_overrode_prefer_browser"])
        self.assertIn("ScienceDirect/Elsevier", resolved["direct_first_reason"])
        self.assertEqual(resolved["download_attempts"][0]["source"], "elsevier")
        self.assertIsNotNone(text_path)


if __name__ == "__main__":
    unittest.main()
