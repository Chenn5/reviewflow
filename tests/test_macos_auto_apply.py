from __future__ import annotations

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reviewflow.zotero.macos_auto_apply import _osascript_source, auto_apply_js_in_zotero


class MacOSAutoApplyTests(unittest.TestCase):
    def test_osascript_reuses_existing_run_javascript_window(self) -> None:
        source = _osascript_source()

        self.assertIn("_raiseExistingRunJavaScriptWindow", source)
        self.assertIn('return "existing-window"', source)
        self.assertIn("_clickRunJavaScriptInMenu", source)
        self.assertIn("_openRunJavaScriptViaHelpSearch", source)
        self.assertIn('return "help-search:"', source)
        self.assertIn("run_js_menu_not_found: ", source)

    def test_auto_apply_retries_and_reports_menu_not_found_tip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            js = Path(tmp) / "local_apply_bundle.js"
            js.write_text("return true;", encoding="utf-8")
            failure = subprocess.CompletedProcess(
                args=["osascript"],
                returncode=1,
                stdout="",
                stderr="execution error: run_js_menu_not_found: Tools>Developer",
            )

            with patch("reviewflow.zotero.macos_auto_apply.platform.system", return_value="Darwin"), \
                patch("reviewflow.zotero.macos_auto_apply.subprocess.run", return_value=failure) as run:
                result = auto_apply_js_in_zotero(js)

        self.assertEqual(run.call_count, 3)
        self.assertFalse(result.ok)
        self.assertIn("run_js_menu_not_found", result.message)
        self.assertIn("already-open runner window", result.message)

    def test_auto_apply_reports_existing_window_strategy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            js = Path(tmp) / "local_apply_bundle.js"
            js.write_text("return true;", encoding="utf-8")
            success = subprocess.CompletedProcess(
                args=["osascript"],
                returncode=0,
                stdout="existing-window\n",
                stderr="",
            )

            with patch("reviewflow.zotero.macos_auto_apply.platform.system", return_value="Darwin"), \
                patch("reviewflow.zotero.macos_auto_apply.subprocess.run", return_value=success):
                result = auto_apply_js_in_zotero(js)

        self.assertTrue(result.ok)
        self.assertIn("Strategy=existing-window", result.message)


if __name__ == "__main__":
    unittest.main()
