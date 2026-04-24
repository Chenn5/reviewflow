from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlparse


PUBLISHERS = {"elsevier", "springer", "nature", "wiley", "acs", "rsc", "aaas_science", "generic"}
DOI_RE = re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.I)


@dataclass(frozen=True)
class PublisherRoute:
    publisher: str
    landing_url: str
    candidate_urls: list[str]
    selectors: list[str]
    text_labels: list[str]


def _dedupe(values: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for value in values:
        v = (value or "").strip()
        if not v or v in seen:
            continue
        out.append(v)
        seen.add(v)
    return out


def normalize_doi(value: str) -> str:
    raw = (value or "").strip()
    if not raw:
        return ""
    raw = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", raw, flags=re.I)
    raw = re.sub(r"^doi:\s*", "", raw, flags=re.I)
    m = DOI_RE.search(raw)
    return m.group(0) if m else raw


def _hint_to_publisher(hint: str) -> str:
    h = (hint or "").strip().lower().replace("-", "_")
    aliases = {
        "auto": "",
        "": "",
        "aaas": "aaas_science",
        "science": "aaas_science",
        "aaas_science": "aaas_science",
        "springer_nature": "springer",
        "springerlink": "springer",
        "royal_society_of_chemistry": "rsc",
    }
    if h in aliases:
        return aliases[h]
    if h in PUBLISHERS:
        return h
    if "elsevier" in h or "sciencedirect" in h:
        return "elsevier"
    if "springer" in h:
        return "springer"
    if "nature" in h:
        return "nature"
    if "wiley" in h:
        return "wiley"
    if h == "acs" or "american chemical society" in h:
        return "acs"
    if h == "rsc" or "royal society of chemistry" in h:
        return "rsc"
    if "aaas" in h or h == "science":
        return "aaas_science"
    return ""


def _host_to_publisher(landing_url: str) -> str:
    try:
        host = urlparse(landing_url or "").netloc.lower()
    except Exception:
        host = ""
    if not host:
        return ""
    if "sciencedirect.com" in host or "elsevier.com" in host:
        return "elsevier"
    if "link.springer.com" in host or host.endswith("springer.com"):
        return "springer"
    if "nature.com" in host:
        return "nature"
    if "onlinelibrary.wiley.com" in host or host.endswith("wiley.com"):
        return "wiley"
    if "pubs.acs.org" in host or host.endswith("acs.org"):
        return "acs"
    if "pubs.rsc.org" in host or host.endswith("rsc.org"):
        return "rsc"
    if "science.org" in host:
        return "aaas_science"
    return ""


def identify_publisher(doi: str, publisher_hint: str = "", landing_url: str = "") -> str:
    hinted = _hint_to_publisher(publisher_hint)
    if hinted:
        return hinted
    hosted = _host_to_publisher(landing_url)
    if hosted:
        return hosted
    doi_l = normalize_doi(doi or "").lower()
    if doi_l.startswith("10.1016/"):
        return "elsevier"
    if doi_l.startswith("10.1007/"):
        return "springer"
    if doi_l.startswith("10.1038/"):
        return "nature"
    if doi_l.startswith(("10.1002/", "10.1111/")):
        return "wiley"
    if doi_l.startswith("10.1021/"):
        return "acs"
    if doi_l.startswith("10.1039/"):
        return "rsc"
    if doi_l.startswith("10.1126/"):
        return "aaas_science"
    return "generic"


def selectors_for_publisher(publisher: str) -> tuple[list[str], list[str]]:
    p = _hint_to_publisher(publisher) or publisher or "generic"
    if p == "springer":
        return (
            ['a[href*="/content/pdf/"]', 'a[data-track-action*="Download PDF" i]'],
            ["Download PDF"],
        )
    if p == "nature":
        return (
            ['a[href*=".pdf"]', 'a[data-track-action*="download pdf" i]'],
            ["Download PDF"],
        )
    if p == "wiley":
        return (
            ['a[href*="/doi/pdf/"]', 'a[href*="/doi/epdf/"]', 'a[href*="/doi/pdfdirect/"]'],
            ["Download PDF", "PDF"],
        )
    if p == "acs":
        return (
            ['a[href*="/doi/pdf/"]'],
            ["PDF", "Download PDF"],
        )
    if p == "rsc":
        return (
            ['a[href*=".pdf"]', 'a[href*="/content/articlepdf/"]'],
            ["View PDF", "Download PDF"],
        )
    if p == "aaas_science":
        return (
            ['a[href*="/doi/pdf/"]'],
            ["PDF", "Download PDF"],
        )
    return (
        ['a[href$=".pdf"]', 'a[href*="/pdf"]', 'a[href*="download"]'],
        ["PDF", "Download PDF", "View PDF"],
    )


def build_publisher_route(
    doi: str,
    *,
    publisher_hint: str = "",
    landing_url: str | None = None,
    candidate_urls: list[str] | None = None,
) -> PublisherRoute:
    doi_n = normalize_doi(doi or "")
    publisher = identify_publisher(doi_n, publisher_hint=publisher_hint, landing_url=landing_url or "")
    candidates: list[str] = list(candidate_urls or [])
    landing = (landing_url or "").strip()

    if publisher == "springer":
        landing = landing or f"https://link.springer.com/article/{doi_n}"
        candidates.append(f"https://link.springer.com/content/pdf/{doi_n}.pdf")
    elif publisher == "nature":
        if not landing and doi_n.lower().startswith("10.1038/"):
            suffix = doi_n.split("/", 1)[1]
            landing = f"https://www.nature.com/articles/{suffix}"
        landing = landing or f"https://doi.org/{doi_n}"
    elif publisher == "wiley":
        landing = landing or f"https://onlinelibrary.wiley.com/doi/{doi_n}"
        candidates.extend(
            [
                f"https://onlinelibrary.wiley.com/doi/pdf/{doi_n}",
                f"https://onlinelibrary.wiley.com/doi/epdf/{doi_n}",
                f"https://onlinelibrary.wiley.com/doi/pdfdirect/{doi_n}?download=true",
            ]
        )
    elif publisher == "acs":
        landing = landing or f"https://pubs.acs.org/doi/{doi_n}"
        candidates.append(f"https://pubs.acs.org/doi/pdf/{doi_n}")
    elif publisher == "aaas_science":
        landing = landing or f"https://www.science.org/doi/{doi_n}"
        candidates.append(f"https://www.science.org/doi/pdf/{doi_n}")
    elif publisher == "elsevier":
        landing = landing or f"https://doi.org/{doi_n}"
    elif publisher == "rsc":
        landing = landing or f"https://doi.org/{doi_n}"
    else:
        publisher = "generic"
        landing = landing or f"https://doi.org/{doi_n}"

    selectors, text_labels = selectors_for_publisher(publisher)
    return PublisherRoute(
        publisher=publisher,
        landing_url=landing,
        candidate_urls=_dedupe(candidates),
        selectors=selectors,
        text_labels=text_labels,
    )
