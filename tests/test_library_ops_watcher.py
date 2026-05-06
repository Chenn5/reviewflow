from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from reviewflow.library_ops.executor import ExecutionArtifacts, consume_pending_once, watch_pending
from reviewflow.library_ops.queue import create_plan


class LibraryOpsWatcherTests(unittest.TestCase):
    def test_consume_pending_archives_processed_plan_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "tag_update",
                {
                    "item_key": "ABC12345",
                    "target_collection": "APRreview",
                    "add_tags": ["#2.1"],
                },
                root=root,
                source="test",
                profile="local",
            )

            results = consume_pending_once(
                root=root,
                dry_run_js=True,
                auto_apply_zotero=False,
                required_target_collection="APRreview",
            )

            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].status, "processed")
            self.assertFalse(plan.exists())
            archived = root / "processed" / plan.name
            status = archived.with_suffix(archived.suffix + ".status.json")
            self.assertTrue(archived.exists())
            self.assertTrue(status.exists())
            self.assertEqual(json.loads(status.read_text(encoding="utf-8"))["status"], "processed")
            self.assertEqual(consume_pending_once(root=root, dry_run_js=True), [])

    def test_consume_pending_rejects_missing_collection(self) -> None:
        env = {"REVIEWFLOW_TARGET_COLLECTION": "", "REVIEWFLOW_ZOTERO_COLLECTION": ""}
        with patch.dict("os.environ", env, clear=False), tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "tag_update",
                {"item_key": "ABC12345", "add_tags": ["#2.1"]},
                root=root,
                source="test",
                profile="local",
            )

            results = consume_pending_once(root=root, dry_run_js=True)

            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].status, "failed")
            self.assertFalse(plan.exists())
            archived = root / "failed" / plan.name
            status = archived.with_suffix(archived.suffix + ".status.json")
            self.assertTrue(archived.exists())
            payload = json.loads(status.read_text(encoding="utf-8"))
            self.assertEqual(payload["status"], "failed")
            self.assertIn("target_collection_required", payload["error"])

    def test_watch_can_ignore_existing_plans(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "tag_update",
                {"item_key": "ABC12345", "target_collection": "APRreview"},
                root=root,
                source="test",
                profile="local",
            )

            results = watch_pending(
                root=root,
                dry_run_js=True,
                max_iterations=1,
                ignore_existing=True,
                required_target_collection="APRreview",
            )

            self.assertEqual(results, [])
            self.assertTrue(plan.exists())

    def test_auto_apply_failure_archives_plan_as_failed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "tag_update",
                {"item_key": "ABC12345", "target_collection": "APRreview"},
                root=root,
                source="test",
                profile="local",
            )
            report = root / "executions" / plan.stem / "execution_report.json"
            artifact = ExecutionArtifacts(
                execution_dir=report.parent,
                report_json=report,
                auto_apply_ok=False,
                auto_apply_message="Zotero window not available",
            )

            with patch("reviewflow.library_ops.executor.execute_plan", return_value=artifact):
                results = consume_pending_once(
                    root=root,
                    auto_apply_zotero=True,
                    required_target_collection="APRreview",
                )

            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].status, "failed")
            self.assertIn("auto_apply_failed", results[0].message)
            self.assertTrue((root / "failed" / plan.name).exists())

    def test_fulltext_fetch_without_valid_pdf_archives_failed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plan = create_plan(
                "fulltext_fetch",
                {
                    "doi": "10.1002/example",
                    "title": "Example Paper",
                    "target_collection": "APRreview",
                },
                root=root,
                source="test",
                profile="local",
            )
            report = root / "executions" / plan.stem / "execution_report.json"
            report.parent.mkdir(parents=True, exist_ok=True)
            report.write_text(
                json.dumps(
                    {
                        "plan_id": plan.stem,
                        "plan_type": "fulltext_fetch",
                        "route": "institutional_browser",
                        "download_ok": False,
                        "pdf_valid": False,
                        "failure_reason": "login_required",
                        "recommended_next_step": "Complete login and retry.",
                    }
                ),
                encoding="utf-8",
            )
            artifact = ExecutionArtifacts(execution_dir=report.parent, report_json=report)

            with patch("reviewflow.library_ops.executor.execute_plan", return_value=artifact):
                results = consume_pending_once(
                    root=root,
                    required_target_collection="APRreview",
                )

            self.assertEqual(len(results), 1)
            self.assertEqual(results[0].status, "failed")
            self.assertIn("fulltext_fetch_failed:login_required", results[0].message)
            archived = root / "failed" / plan.name
            self.assertTrue(archived.exists())
            status = json.loads(archived.with_suffix(archived.suffix + ".status.json").read_text(encoding="utf-8"))
            self.assertEqual(status["failure_reason"], "login_required")
            self.assertFalse(status["pdf_valid"])


if __name__ == "__main__":
    unittest.main()
