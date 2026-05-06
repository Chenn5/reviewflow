from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from reviewflow.fulltext.browser_downloader import validate_pdf_file


class PdfValidationTests(unittest.TestCase):
    def test_pdf_header_is_valid_with_small_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "small.pdf"
            path.write_bytes(b"%PDF-1.7\n%%EOF\n")
            result = validate_pdf_file(path, min_size=1024)
            self.assertTrue(result.ok)
            self.assertEqual(result.file_header, "%PDF-")
            self.assertGreater(result.file_size, 0)
            self.assertTrue(any("small" in warning for warning in result.warnings))

    def test_html_xml_and_attachment_payloads_are_invalid(self) -> None:
        payloads = {
            "login.html": b"<html><title>Sign in</title></html>",
            "wrapper.xml": b"<?xml version='1.0'?><root />",
            "attachment.bin": b"<attachment><foo /></attachment>",
        }
        with tempfile.TemporaryDirectory() as tmp:
            for name, body in payloads.items():
                path = Path(tmp) / name
                path.write_bytes(body)
                result = validate_pdf_file(path)
                self.assertFalse(result.ok, name)
                self.assertIn("not_pdf", result.error)

    def test_supporting_information_pdf_is_invalid_by_filename(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "paper_si_001.pdf"
            path.write_bytes(b"%PDF-1.7\nbody\n%%EOF\n")
            result = validate_pdf_file(path)
            self.assertFalse(result.ok)
            self.assertIn("supplementary_pdf", result.error)

    def test_supporting_information_pdf_is_invalid_by_header_text(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "paper.pdf"
            path.write_bytes(b"%PDF-1.7\nSupporting Information for Example Article\nExperimental details\n%%EOF\n")
            result = validate_pdf_file(path)
            self.assertFalse(result.ok)
            self.assertIn("supplementary_pdf", result.error)

    def test_main_article_mentioning_supporting_information_is_not_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "article.pdf"
            path.write_bytes(
                b"%PDF-1.7\nExample Article\nAbstract\nThis article uses high-throughput screening.\n"
                b"Supporting Information is available for additional details.\n%%EOF\n"
            )
            result = validate_pdf_file(path)
            self.assertTrue(result.ok)


if __name__ == "__main__":
    unittest.main()
