from __future__ import annotations

import re
from pathlib import Path
from typing import Any


PDF_PATTERNS = [
    "a[href*='.pdf']",
    "a[title*='PDF' i]",
    "a[aria-label*='PDF' i]",
    "button[title*='PDF' i]",
]
TEXT_PATTERNS = [
    re.compile(r"download\s+pdf", re.I),
    re.compile(r"view\s+pdf", re.I),
    re.compile(r"full\s+text\s+pdf", re.I),
    re.compile(r"pdf", re.I),
]


def download_via_browser(
    landing_url: str,
    out_dir: str | Path,
    *,
    doi: str = "",
    browser_profile_dir: str | Path | None = None,
    browser_channel: str = "chrome",
    headless: bool = False,
    login_timeout: int = 180,
    download_timeout: int = 180,
) -> dict[str, Any]:
    """Best-effort local browser download using a persistent Playwright profile.

    This is intentionally local-only. It is designed for the user's machine,
    where institutional login / CARSI / Shibboleth cookies may already exist.
    """
    try:
        from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "Playwright is required for browser-based institutional full-text fetching. "
            "Install it with: pip install playwright && playwright install chromium"
        ) from exc

    out_root = Path(out_dir).expanduser().resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    profile_dir = Path(browser_profile_dir or (Path.home() / ".reviewflow/.reviewflow-playwright")).expanduser().resolve()
    profile_dir.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        context = p.chromium.launch_persistent_context(
            user_data_dir=str(profile_dir),
            headless=headless,
            accept_downloads=True,
            channel=browser_channel if browser_channel else None,
        )
        try:
            page = context.new_page()
            page.goto(landing_url, wait_until="domcontentloaded", timeout=download_timeout * 1000)
            page.wait_for_load_state("networkidle", timeout=15000)

            # If institutional login is needed, give the user time in the visible browser.
            page.wait_for_timeout(max(0, login_timeout) * 1000)

            # Direct PDF URL already opened.
            if page.url.lower().endswith(".pdf"):
                try:
                    content = page.content().encode("utf-8", errors="ignore")
                    target = out_root / "browser_saved_page.html"
                    target.write_bytes(content)
                    return {"status": "opened_pdf_page", "path": str(target), "url": page.url, "note": "Page opened directly. Use publisher download if this is an embedded viewer."}
                except Exception:
                    pass

            for selector in PDF_PATTERNS:
                try:
                    locator = page.locator(selector)
                    if locator.count() > 0:
                        with page.expect_download(timeout=download_timeout * 1000) as dl_info:
                            locator.first.click()
                        download = dl_info.value
                        save_path = out_root / (download.suggested_filename or "downloaded.pdf")
                        download.save_as(str(save_path))
                        return {"status": "downloaded", "path": str(save_path), "url": page.url, "via": selector}
                except PlaywrightTimeoutError:
                    continue
                except Exception:
                    continue

            texts = page.get_by_role("link")
            count = min(texts.count(), 50)
            for i in range(count):
                try:
                    link = texts.nth(i)
                    txt = (link.inner_text(timeout=1000) or "").strip()
                    if not txt:
                        continue
                    if any(p.search(txt) for p in TEXT_PATTERNS):
                        with page.expect_download(timeout=download_timeout * 1000) as dl_info:
                            link.click()
                        download = dl_info.value
                        save_path = out_root / (download.suggested_filename or "downloaded.pdf")
                        download.save_as(str(save_path))
                        return {"status": "downloaded", "path": str(save_path), "url": page.url, "via": f"text:{txt}"}
                except PlaywrightTimeoutError:
                    continue
                except Exception:
                    continue

            raise RuntimeError(
                "Browser route was opened, but no downloadable PDF control was detected. "
                "If the page requires an institutional login, complete it in the opened browser and rerun."
            )
        finally:
            context.close()
