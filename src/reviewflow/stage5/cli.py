from __future__ import annotations

import argparse
from pathlib import Path

from .online_roundtrip import make_stage5_online_input_pack, merge_stage5_online_output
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
