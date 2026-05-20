from __future__ import annotations

import argparse
from pathlib import Path

from .figures import make_figure_strategy_online_pack, make_figure_workspace, merge_figure_output, refresh_figure_progress


def main() -> None:
    parser = argparse.ArgumentParser(prog=Path(__file__).stem)
    sub = parser.add_subparsers(dest="cmd", required=True)

    make = sub.add_parser("make-figure-workspace", help="Create a Step 11 figure strategy/source/permission workspace.")
    make.add_argument("--outdir", default=None, help="Figure workspace. Default: runs/11_figures")
    make.add_argument("--manuscript", default=None, help="Fact-checked or final manuscript Markdown.")
    make.add_argument("--figure-examples", default=None, help="Markdown/TXT with 1-2 high-quality figure examples.")
    make.add_argument("--figure-example-materials", default=None, help="Folder or file with exemplar PDFs, figure screenshots, and captions for local AI digest.")
    make.add_argument("--reference-map", default=None, help="CSV/Markdown reference map with RE ids, DOI, title, ZoteroKey.")
    make.add_argument("--title", default="", help="Optional manuscript title.")
    make.add_argument("--target-journal", default="", help="Optional target journal or style label.")
    make.add_argument("--figure-requirements", default="", help="Optional inline target-journal figure requirements.")

    progress = sub.add_parser("figure-progress", help="Refresh Step 11 figure progress.")
    progress.add_argument("--workspace", required=True, help="Figure workspace.")

    online = sub.add_parser("make-strategy-online-pack", help="Create a safe online round-trip package for figure strategy analysis.")
    online.add_argument("--workspace", required=True, help="Figure workspace.")
    online.add_argument("--outdir", default=None, help="Optional output directory. Default: <workspace>/07_roundtrip")
    online.add_argument("--include-example-images", action="store_true", help="Include exemplar preview images/screenshots and captions, but still exclude original PDFs.")
    online.add_argument("--include-manuscript", action="store_true", help="Also include manuscript_for_figures.md for an optional strategy-calibration pack. Step 11B roadmap always uses the manuscript.")
    online.add_argument("--no-manuscript", action="store_true", help=argparse.SUPPRESS)

    merge = sub.add_parser("merge-figure-output", help="Merge an AI returned Step 11 figure output zip/folder.")
    merge.add_argument("--workspace", required=True, help="Figure workspace.")
    merge.add_argument("--input", required=True, help="AI returned .zip file or directory.")

    args = parser.parse_args()
    if args.cmd == "make-figure-workspace":
        result = make_figure_workspace(
            outdir=args.outdir,
            manuscript=args.manuscript,
            figure_examples=args.figure_examples,
            figure_example_materials=args.figure_example_materials,
            reference_map=args.reference_map,
            title=args.title,
            target_journal=args.target_journal,
            figure_requirements=args.figure_requirements,
        )
        print(f"Figure workspace written to: {result.workspace}")
        print(f"Example digest prompt: {result.example_digest_prompt_file}")
        print(f"Strategy prompt: {result.strategy_prompt_file}")
        print(f"Execution roadmap prompt: {result.roadmap_prompt_file}")
        print(f"Source trace prompt: {result.source_trace_prompt_file}")
        print(f"Manifest: {result.manifest_file}")
        return
    if args.cmd == "figure-progress":
        status = refresh_figure_progress(args.workspace)
        print(f"Figure progress: {status.get('overall_status')}")
        print(f"Figures: {status.get('figure_rows', 0)}")
        print(f"Source images: {status.get('source_image_rows', 0)}")
        print(f"Permissions: {status.get('permission_rows', 0)}; open={status.get('open_permissions', 0)}")
        for action in status.get("next_actions") or []:
            print(f"- {action}")
        return
    if args.cmd == "make-strategy-online-pack":
        result = make_figure_strategy_online_pack(
            args.workspace,
            outdir=args.outdir,
            include_example_images=args.include_example_images,
            include_manuscript=args.include_manuscript and not args.no_manuscript,
        )
        print(f"Figure strategy online input pack written to: {result.zip_file}")
        print(f"Unzipped pack dir: {result.pack_dir}")
        print(f"Prompt: {result.prompt_file}")
        print(f"Output template: {result.output_template_dir}")
        return
    if args.cmd == "merge-figure-output":
        result = merge_figure_output(args.workspace, args.input)
        print(f"Merged figure output from: {result.source}")
        print(f"Extracted copy: {result.extract_dir}")
        print(f"Markdown outputs copied: {len(result.copied_markdown_outputs)}")
        for rel in result.copied_markdown_outputs:
            print(f"- markdown: {rel}")
        print(f"CSV outputs merged: {len(result.merged_csv_outputs)}")
        for rel in result.merged_csv_outputs:
            print(f"- csv: {rel}")
        print(f"TODO files appended: {len(result.appended_todo_files)}")
        print(f"Figure progress: {result.progress.get('overall_status')}")


if __name__ == "__main__":
    main()
