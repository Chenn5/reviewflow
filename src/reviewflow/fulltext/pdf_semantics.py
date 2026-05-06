from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse


SUPPLEMENTARY_URL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("url_contains_suppl_file", re.compile(r"/suppl(?:ementary)?[_-]?file/", re.I)),
    ("url_contains_supporting_information", re.compile(r"supporting[-_ ]?information|supporting[-_ ]?info", re.I)),
    ("url_contains_supplementary", re.compile(r"supplementary|supplemental|suppinfo|supplement", re.I)),
    ("url_contains_electronic_supplementary_material", re.compile(r"(?:^|[/_.-])esm(?:[/_.-]|$)|electronic[-_ ]?supplementary", re.I)),
    ("url_contains_elsevier_mmc", re.compile(r"(?:^|[/_.-])mmc\d*(?:[/_.-]|$)|content/object/eid/", re.I)),
    ("filename_contains_si_marker", re.compile(r"(?:^|[/_.-])(?:si|supp|suppl|esm|mmc)\d*(?:[_\-.]|$)", re.I)),
]

SUPPLEMENTARY_LINE_RE = re.compile(
    r"^(?:supporting information|supplementary information|supplemental information|"
    r"supplementary material|supplemental material|electronic supplementary information|"
    r"electronic supplementary material|supplementary data)\b",
    re.I,
)
SUPPLEMENTARY_FOR_RE = re.compile(
    r"\b(?:supporting information|supplementary information|supplemental information|"
    r"supplementary material|supplemental material|electronic supplementary information|"
    r"electronic supplementary material|supplementary data)\s+(?:for|to)\b",
    re.I,
)
MAIN_ARTICLE_MARKER_RE = re.compile(r"\b(abstract|introduction|keywords|article info|highlights)\b", re.I)


def _compact(value: str) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def _plain_pdf_bytes(raw: bytes, limit: int = 300000) -> str:
    # Many publisher PDFs still expose title/header strings in uncompressed
    # literal text. This is only a fallback; real extraction uses pypdf below.
    text = raw[:limit].decode("latin-1", errors="ignore")
    text = re.sub(r"\\[rn]", "\n", text)
    text = re.sub(r"[^\x09\x0a\x0d\x20-\x7e\u4e00-\u9fff]+", " ", text)
    return _compact(text)


def supplementary_url_reason(value: str) -> str:
    hay = unquote(value or "").lower()
    if not hay:
        return ""
    for name, pattern in SUPPLEMENTARY_URL_PATTERNS:
        if pattern.search(hay):
            return name
    return ""


def candidate_supplementary_reason(candidate: dict[str, Any]) -> str:
    parts = [
        str(candidate.get("url") or ""),
        str(candidate.get("title") or ""),
        str(candidate.get("label") or ""),
        str(candidate.get("kind") or ""),
        str(candidate.get("content_type") or ""),
    ]
    reason = supplementary_url_reason(" ".join(parts))
    if reason:
        return reason
    url = str(candidate.get("url") or "")
    try:
        name = Path(unquote(urlparse(url).path)).name
    except Exception:
        name = ""
    return supplementary_url_reason(name)


def _supplementary_text_reason(text: str) -> str:
    if not text:
        return ""
    normalized = _compact(text)
    if not normalized:
        return ""
    head = normalized[:3000]
    first_lines = [
        line.strip()
        for line in re.split(r"[\r\n]+", text[:4000])
        if line.strip() and not line.strip().lower().startswith("[pdf page")
    ][:10]
    for line in first_lines:
        if SUPPLEMENTARY_LINE_RE.search(line):
            return "pdf_title_indicates_supplementary"

    main_match = MAIN_ARTICLE_MARKER_RE.search(head)
    main_pos = main_match.start() if main_match else -1
    for_match = SUPPLEMENTARY_FOR_RE.search(head[:1600])
    if for_match and (main_pos < 0 or for_match.start() < main_pos):
        return "pdf_header_indicates_supplementary"
    prefix = head[:500].lstrip()
    if SUPPLEMENTARY_LINE_RE.search(prefix):
        return "pdf_header_indicates_supplementary"
    return ""


def pdf_supplementary_reasons(
    path: str | Path,
    *,
    source_url: str = "",
    attachment_title: str = "",
    raw_bytes: bytes | None = None,
    max_pages: int = 2,
) -> tuple[list[str], list[str]]:
    """Return semantic reasons that a PDF is supporting information, plus warnings.

    The detector intentionally uses strong signals only: SI-like filenames/URLs,
    or first-page/title text that identifies the document as supplementary. A
    normal article that merely mentions "supporting information available" should
    not be rejected unless that phrase appears as the document heading.
    """
    p = Path(path).expanduser().resolve()
    reasons: list[str] = []
    warnings: list[str] = []

    for value in [str(p.name), source_url, attachment_title]:
        reason = supplementary_url_reason(value)
        if reason and reason not in reasons:
            reasons.append(reason)

    data = raw_bytes
    if data is None:
        try:
            data = p.read_bytes()
        except Exception as exc:
            return reasons, [f"pdf_semantic_probe_read_failed:{exc}"]

    text_samples: list[str] = []
    if len(data) >= 1024:
        try:
            from pypdf import PdfReader

            reader = PdfReader(str(p))
            parts: list[str] = []
            for page in reader.pages[: max(1, max_pages)]:
                try:
                    txt = page.extract_text() or ""
                except Exception:
                    txt = ""
                if txt.strip():
                    parts.append(txt)
            if parts:
                text_samples.append("\n".join(parts))
        except Exception as exc:
            warnings.append(f"pdf_text_probe_failed:{exc}")
    text_samples.append(_plain_pdf_bytes(data))

    for sample in text_samples:
        reason = _supplementary_text_reason(sample)
        if reason and reason not in reasons:
            reasons.append(reason)
    return reasons, warnings
