from __future__ import annotations

import argparse
from pathlib import Path

from .online_roundtrip import make_stage5_online_input_pack, merge_stage5_online_output
from .manuscript_language import (
    make_manuscript_language_online_pack,
    make_manuscript_language_workspace,
    merge_manuscript_language_online_output,
    refresh_manuscript_language_progress,
)
from .manuscript_factcheck import (
    make_manuscript_factcheck_workspace,
    merge_manuscript_factcheck_output,
    refresh_manuscript_factcheck_progress,
)
from .workspace import make_stage5_workspace, refresh_stage5_progress


def add_stage5_subparsers(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    ws = sub.add_parser("make-stage5-workspace", help="Create a section-level Step 10 workspace and local fact-check prompt.")
    ws.add_argument("--workspace", required=True, help="Stage4 section workspace, e.g. runs/stage4_sections/2.1")
    ws.add_argument("--target-journal", default="", help="Optional target journal or style label.")
    ws.add_argument("--style-examples", default=None, help="Optional Markdown/TXT file containing target-journal style examples.")
    ws.add_argument("--writing-language", default=None, help="Optional override, e.g. English.")

    pr = sub.add_parser("stage5-progress", help="Refresh Step 10 fact-check and polish progress for one Stage4 section workspace.")
    pr.add_argument("--workspace", required=True, help="Stage4 section workspace.")

    op = sub.add_parser("stage5-make-online-pack", help="Create a Step 10 online input package for language polish after local fact-check.")
    op.add_argument("--workspace", required=True, help="Stage4 section workspace.")
    op.add_argument("--outdir", default=None, help="Optional output directory. Default: <workspace>/10_factcheck_polish/07_online_roundtrip")
    op.add_argument("--target-journal", default="", help="Optional target journal or style label.")
    op.add_argument("--style-examples", default=None, help="Optional Markdown/TXT file containing target-journal style examples.")
    op.add_argument("--writing-language", default=None, help="Optional override, e.g. English.")

    om = sub.add_parser("stage5-merge-online-output", help="Merge a returned Step 10 online language-polish package into 10_factcheck_polish/.")
    om.add_argument("--workspace", required=True, help="Stage4 section workspace.")
    om.add_argument("--input", required=True, help="Online AI returned .zip file or directory.")

    ml = sub.add_parser("make-language-logic-workspace", help="Create a manuscript-level language and logic polishing workspace before sentence-level fact-checking.")
    ml.add_argument("--stage4-root", required=True, help="Root containing Stage4 section workspaces, e.g. runs/stage4_sections")
    ml.add_argument("--outdir", default=None, help="Optional manuscript language workspace. Default: sibling stage5_manuscript_language_logic directory.")
    ml.add_argument("--title", default="", help="Optional manuscript title. Defaults to the Stage4 topic when available.")
    ml.add_argument("--target-journal", default="", help="Optional target journal or style label.")
    ml.add_argument("--style-examples", default=None, help="Optional Markdown/TXT file containing target-journal style examples.")
    ml.add_argument("--writing-language", default="English", help="Writing language for the polished manuscript. Default: English.")
    ml.add_argument("--prefer-stage5", action="store_true", help="Use existing section-level polished/factchecked outputs before raw Stage4 drafts.")

    mp = sub.add_parser("language-logic-progress", help="Refresh manuscript-level language and logic polishing progress.")
    mp.add_argument("--workspace", required=True, help="Manuscript language workspace.")

    mop = sub.add_parser("language-logic-make-online-pack", help="Create an online input package for manuscript-level language and logic polishing.")
    mop.add_argument("--stage4-root", required=True, help="Root containing Stage4 section workspaces, e.g. runs/stage4_sections")
    mop.add_argument("--workspace-outdir", default=None, help="Optional manuscript language workspace. Default: sibling stage5_manuscript_language_logic directory.")
    mop.add_argument("--pack-outdir", default=None, help="Optional online package directory. Default: <workspace>/07_online_roundtrip")
    mop.add_argument("--title", default="", help="Optional manuscript title. Defaults to the Stage4 topic when available.")
    mop.add_argument("--target-journal", default="", help="Optional target journal or style label.")
    mop.add_argument("--style-examples", default=None, help="Optional Markdown/TXT file containing target-journal style examples.")
    mop.add_argument("--writing-language", default="English", help="Writing language for the polished manuscript. Default: English.")
    mop.add_argument("--prefer-stage5", action="store_true", help="Use existing section-level polished/factchecked outputs before raw Stage4 drafts.")

    mom = sub.add_parser("language-logic-merge-online-output", help="Merge a returned manuscript-level language/logic polishing package.")
    mom.add_argument("--workspace", required=True, help="Manuscript language workspace.")
    mom.add_argument("--input", required=True, help="Online AI returned .zip file or directory.")

    fc = sub.add_parser("make-factcheck-workspace", help="Create a manuscript-level sentence fact-check workspace from manuscript_language_polished.md.")
    fc.add_argument("--language-workspace", required=True, help="Manuscript language workspace containing 03_outputs/manuscript_language_polished.md.")
    fc.add_argument("--outdir", default=None, help="Optional manuscript fact-check workspace. Default: sibling stage5_manuscript_factcheck directory.")

    fcp = sub.add_parser("factcheck-progress", help="Refresh manuscript-level sentence fact-check progress.")
    fcp.add_argument("--workspace", required=True, help="Manuscript fact-check workspace.")

    fcm = sub.add_parser("factcheck-merge-output", help="Merge a returned manuscript-level fact-check output package.")
    fcm.add_argument("--workspace", required=True, help="Manuscript fact-check workspace.")
    fcm.add_argument("--input", required=True, help="Local/online AI returned .zip file or directory.")


def handle_stage5_args(args: argparse.Namespace) -> bool:
    if args.cmd == "make-stage5-workspace":
        result = make_stage5_workspace(
            args.workspace,
            target_journal=args.target_journal,
            style_examples=args.style_examples,
            writing_language=args.writing_language,
        )
        print(f"Step 10 workspace written to: {result.stage5_dir}")
        print(f"Local fact-check prompt: {result.local_prompt_file}")
        print(f"Online polish prompt: {result.online_prompt_file}")
        print(f"Manifest: {result.manifest_file}")
        print(f"Paragraphs detected: {result.paragraph_count}")
        return True
    if args.cmd == "stage5-progress":
        progress = refresh_stage5_progress(args.workspace)
        print(f"Step 10 progress: {progress.get('overall_status')}")
        print(f"Paragraphs: {progress.get('paragraph_count', 0)}")
        print(f"Fact-check rows: {progress.get('fact_check_rows', 0)}")
        print(f"Problem rows: {progress.get('problem_fact_check_rows', 0)}")
        print(f"Open claim issues: {progress.get('open_claim_issues', 0)}")
        for action in progress.get("next_actions") or []:
            print(f"- {action}")
        return True
    if args.cmd == "stage5-make-online-pack":
        result = make_stage5_online_input_pack(
            args.workspace,
            outdir=args.outdir,
            target_journal=args.target_journal,
            style_examples=args.style_examples,
            writing_language=args.writing_language,
        )
        print(f"Step 10 online polish input pack written to: {result.zip_file}")
        print(f"Unzipped pack dir: {result.pack_dir}")
        print(f"Prompt: {result.prompt_file}")
        print(f"Output template: {result.output_template_dir}")
        return True
    if args.cmd == "stage5-merge-online-output":
        result = merge_stage5_online_output(args.workspace, args.input)
        print(f"Merged Step 10 online polish output from: {result.source}")
        print(f"Extracted copy: {result.extract_dir}")
        print(f"Markdown outputs copied: {len(result.copied_markdown_outputs)}")
        for rel in result.copied_markdown_outputs:
            print(f"- markdown: {rel}")
        print(f"CSV outputs merged: {len(result.merged_csv_outputs)}")
        for rel in result.merged_csv_outputs:
            print(f"- csv: {rel}")
        print(f"TODO files appended: {len(result.appended_todo_files)}")
        print(f"Step 10 progress: {result.progress.get('overall_status')}")
        return True
    if args.cmd == "make-language-logic-workspace":
        result = make_manuscript_language_workspace(
            args.stage4_root,
            outdir=args.outdir,
            title=args.title,
            target_journal=args.target_journal,
            style_examples=args.style_examples,
            writing_language=args.writing_language,
            prefer_stage5=args.prefer_stage5,
        )
        print(f"Manuscript language/logic workspace written to: {result.workspace}")
        print(f"Merged manuscript: {result.merged_manuscript_file}")
        print(f"Prompt: {result.prompt_file}")
        print(f"Manifest: {result.manifest_file}")
        print(f"Sections merged: {result.section_count}")
        return True
    if args.cmd == "language-logic-progress":
        progress = refresh_manuscript_language_progress(args.workspace)
        print(f"Manuscript language/logic progress: {progress.get('overall_status')}")
        print(f"Sections: {progress.get('section_count', 0)}")
        print(f"Issue rows: {progress.get('language_logic_issue_rows', 0)}")
        print(f"Meaning-change risk rows: {progress.get('meaning_change_risk_rows', 0)}")
        print(f"CJK chars in polished manuscript: {progress.get('cjk_chars_in_polished_manuscript', 0)}")
        for action in progress.get("next_actions") or []:
            print(f"- {action}")
        return True
    if args.cmd == "language-logic-make-online-pack":
        result = make_manuscript_language_online_pack(
            args.stage4_root,
            workspace_outdir=args.workspace_outdir,
            pack_outdir=args.pack_outdir,
            title=args.title,
            target_journal=args.target_journal,
            style_examples=args.style_examples,
            writing_language=args.writing_language,
            prefer_stage5=args.prefer_stage5,
        )
        print(f"Manuscript language/logic online input pack written to: {result.zip_file}")
        print(f"Unzipped pack dir: {result.pack_dir}")
        print(f"Prompt: {result.prompt_file}")
        print(f"Output template: {result.output_template_dir}")
        return True
    if args.cmd == "language-logic-merge-online-output":
        result = merge_manuscript_language_online_output(args.workspace, args.input)
        print(f"Merged manuscript language/logic output from: {result.source}")
        print(f"Extracted copy: {result.extract_dir}")
        print(f"Markdown outputs copied: {len(result.copied_markdown_outputs)}")
        for rel in result.copied_markdown_outputs:
            print(f"- markdown: {rel}")
        print(f"CSV outputs merged: {len(result.merged_csv_outputs)}")
        for rel in result.merged_csv_outputs:
            print(f"- csv: {rel}")
        print(f"TODO files appended: {len(result.appended_todo_files)}")
        print(f"Manuscript language/logic progress: {result.progress.get('overall_status')}")
        return True
    if args.cmd == "make-factcheck-workspace":
        result = make_manuscript_factcheck_workspace(
            args.language_workspace,
            outdir=args.outdir,
        )
        print(f"Manuscript fact-check workspace written to: {result.workspace}")
        print(f"Prompt: {result.prompt_file}")
        print(f"Manifest: {result.manifest_file}")
        print(f"Sentences detected: {result.sentence_count}")
        return True
    if args.cmd == "factcheck-progress":
        progress = refresh_manuscript_factcheck_progress(args.workspace)
        print(f"Manuscript fact-check progress: {progress.get('overall_status')}")
        print(f"Sentences: {progress.get('sentence_count', 0)}")
        print(f"Audit rows: {progress.get('audit_rows', 0)}")
        print(f"Problem audit rows: {progress.get('problem_audit_rows', 0)}")
        print(f"Open claim issues: {progress.get('open_claim_issues', 0)}")
        print(f"Open fulltext follow-ups: {progress.get('open_fulltext_followups', 0)}")
        for action in progress.get("next_actions") or []:
            print(f"- {action}")
        return True
    if args.cmd == "factcheck-merge-output":
        result = merge_manuscript_factcheck_output(args.workspace, args.input)
        print(f"Merged manuscript fact-check output from: {result.source}")
        print(f"Extracted copy: {result.extract_dir}")
        print(f"Markdown outputs copied: {len(result.copied_markdown_outputs)}")
        for rel in result.copied_markdown_outputs:
            print(f"- markdown: {rel}")
        print(f"CSV outputs merged: {len(result.merged_csv_outputs)}")
        for rel in result.merged_csv_outputs:
            print(f"- csv: {rel}")
        print(f"TODO files appended: {len(result.appended_todo_files)}")
        print(f"Manuscript fact-check progress: {result.progress.get('overall_status')}")
        return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser(prog="reviewflow-stage5")
    sub = parser.add_subparsers(dest="cmd", required=True)
    add_stage5_subparsers(sub)
    args = parser.parse_args()
    if not handle_stage5_args(args):
        parser.error(f"Unsupported command: {args.cmd}")


if __name__ == "__main__":
    main()
