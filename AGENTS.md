# ReviewFlow Agent Notes

## Project Boundary

ReviewFlow is a local-first AI-assisted review-writing workflow.

- AI handles classification, analysis, writing judgment, and fact checking.
- Local code handles file handoff, validation, synchronization, downloads, and MCP orchestration.
- Humans make final academic decisions and authorize access/writeback.

## Never Do

- Do not commit `.env.local`, API keys, institutional tokens, cookies, Zotero databases, or downloaded full-text PDFs.
- Do not write directly to `zotero.sqlite`.
- Do not expose Zotero Local API port `23119` to the public internet.
- Do not give public MCP tools direct Zotero write/delete capabilities by default.
- Do not replace AI classification/analysis steps with local rule-based classifiers.
- Do not upload commercial full-text content to remote models by default.

## Useful Tests

Run these after code changes:

```bash
python3 -m compileall src
reviewflow-step10 --help
reviewflow-step07 --help
reviewflow-library-ops --help
reviewflow-elsevier --help
```

For macOS GUI changes:

```bash
cd macos/ReviewFlowMac
swift build
```

For DOI/fulltext work, local machine verification may require:

- Zotero 7 running with Local API enabled.
- `ELSEVIER_API_KEY` / `ELSEVIER_INSTTOKEN` loaded from `.env.local`.
- macOS Accessibility permission for Zotero auto-apply.

## Current High-Priority Manual Checks

- Elsevier DOI `10.1016/j.ensm.2024.103842` resolves to a valid PDF.
- `reviewflow-library-ops execute` generates a Zotero apply bundle.
- Auto-apply attaches the PDF to Zotero item `C5RKRJZR`.
- MCP `zotero_fetch(..., include_pdf_text=true)` can read the attachment text.
