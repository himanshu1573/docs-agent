"""
Docs Ingestion — Crawler Component

Crawls kubeflow.org via sitemap.xml to collect documentation pages.
Extracts main content, strips navigation/footer, and outputs structured data.

Features:
  - Sitemap-based crawling (respects URL structure)
  - Retry with exponential backoff (max 3 retries, 2s base delay)
  - Configurable crawl delay to be a good citizen
  - Skips pages with minimal content (< 200 chars)
  - Handles kubeflow.org sitemap URL duplication bug

Environment variables:
  KUBEFLOW_DOCS_URL: Base URL (default: https://www.kubeflow.org)
  CRAWL_DELAY_SECONDS: Delay between requests (default: 1)
"""

import hashlib
import json
import logging
import os
import re
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from xml.etree import ElementTree

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Constants
MIN_CONTENT_LENGTH = 200
MAX_RETRIES = 3
BASE_DELAY = 2.0
SITEMAP_NS = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def get_config() -> Dict[str, Any]:
    """Get crawler configuration from environment.

    Returns:
        Configuration dict with base_url and crawl_delay.
    """
    return {
        "base_url": os.environ.get("KUBEFLOW_DOCS_URL", "https://www.kubeflow.org"),
        "crawl_delay": float(os.environ.get("CRAWL_DELAY_SECONDS", "1")),
    }


def fetch_with_retry(
    url: str,
    max_retries: int = MAX_RETRIES,
    base_delay: float = BASE_DELAY,
) -> Optional[requests.Response]:
    """Fetch a URL with exponential backoff retry.

    Args:
        url: URL to fetch.
        max_retries: Maximum number of retry attempts.
        base_delay: Base delay in seconds for backoff.

    Returns:
        Response object if successful, None if all retries fail.
    """
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=30, headers={
                "User-Agent": "Kubeflow-DocsAgent-Crawler/1.0"
            })
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            wait_time = base_delay * (2 ** attempt)
            logger.warning(
                "Fetch failed for %s (attempt %d/%d): %s. Retrying in %.1fs...",
                url, attempt + 1, max_retries, str(e), wait_time,
            )
            if attempt < max_retries - 1:
                time.sleep(wait_time)
    logger.error("Failed to fetch %s after %d retries.", url, max_retries)
    return None


def fix_sitemap_url(raw_url: str) -> str:
    """Fix the kubeflow.org sitemap URL duplication bug.

    The sitemap contains URLs like:
      https://www.kubeflow.orghttps://www.kubeflow.org/docs/...

    This strips the first prefix to get the correct URL.

    Args:
        raw_url: Raw URL from sitemap XML.

    Returns:
        Corrected URL.
    """
    prefix = "https://www.kubeflow.org"
    if raw_url.startswith(prefix + prefix):
        return raw_url[len(prefix):]
    if raw_url.startswith(prefix + "https://"):
        return raw_url[len(prefix):]
    return raw_url


def parse_sitemap(sitemap_url: str) -> List[str]:
    """Parse the sitemap.xml and extract all page URLs.

    Args:
        sitemap_url: URL to the sitemap.xml file.

    Returns:
        List of cleaned page URLs.
    """
    response = fetch_with_retry(sitemap_url)
    if response is None:
        logger.error("Could not fetch sitemap at %s", sitemap_url)
        return []

    try:
        root = ElementTree.fromstring(response.content)
    except ElementTree.ParseError as e:
        logger.error("Failed to parse sitemap XML: %s", e)
        return []

    urls = []
    for url_elem in root.findall("ns:url", SITEMAP_NS):
        loc = url_elem.find("ns:loc", SITEMAP_NS)
        if loc is not None and loc.text:
            fixed_url = fix_sitemap_url(loc.text.strip())
            # Only include docs pages
            if "/docs/" in fixed_url or fixed_url.endswith("/"):
                urls.append(fixed_url)

    logger.info("Parsed %d URLs from sitemap.", len(urls))
    return urls


def extract_section(url: str) -> str:
    """Extract the top-level docs section from a URL.

    Example: https://www.kubeflow.org/docs/components/pipelines/... -> components

    Args:
        url: Page URL.

    Returns:
        Section name string.
    """
    match = re.search(r"/docs/([^/]+)", url)
    return match.group(1) if match else "root"


def extract_page_content(html: str) -> Dict[str, str]:
    """Extract main content from a kubeflow.org HTML page.

    Preserves heading structure by converting HTML headings to Markdown format.
    Strips navigation, footer, sidebar, and script elements.

    Args:
        html: Raw HTML string.

    Returns:
        Dict with 'title' and 'content' keys.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Extract title
    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else "Untitled"
    # Remove common suffix
    title = re.sub(r"\s*[|–-]\s*Kubeflow\s*$", "", title).strip()

    # Remove non-content elements
    for selector in [
        "nav", "footer", "header", "aside",
        ".navbar", ".sidebar", ".toc", ".breadcrumb",
        ".edit-page", ".page-meta", "script", "style",
        ".td-sidebar", ".td-toc", ".td-navbar",
    ]:
        for elem in soup.select(selector):
            elem.decompose()

    # Try to find main content area
    main = soup.find("main") or soup.find("article") or soup.find(
        "div", class_=re.compile(r"content|td-content|docs-content")
    )
    if main is None:
        main = soup.body if soup.body else soup

    # ── CRITICAL: Convert HTML headings to Markdown BEFORE get_text() ──
    # Without this, get_text() strips all heading tags and the chunker
    # cannot split by headings (## / ###), resulting in 1 chunk per page.
    for tag_name, md_prefix in [("h1", "#"), ("h2", "##"), ("h3", "###"), ("h4", "####")]:
        for heading_tag in main.find_all(tag_name):
            heading_text = heading_tag.get_text(strip=True)
            if heading_text:
                heading_tag.replace_with(f"\n\n{md_prefix} {heading_text}\n\n")

    # Convert <code> and <pre> blocks to preserve formatting
    for code_tag in main.find_all(["code", "pre"]):
        code_text = code_tag.get_text()
        code_tag.replace_with(f"`{code_text}`")

    # Get text content with preserved heading markers
    content = main.get_text(separator="\n", strip=False)

    # Clean up
    content = re.sub(r"\n{3,}", "\n\n", content)  # Excessive newlines
    content = re.sub(r"[ \t]+", " ", content)       # Multiple spaces
    content = content.strip()

    return {"title": title, "content": content}


def crawl_kubeflow_docs(
    max_pages: Optional[int] = None,
) -> List[Dict[str, str]]:
    """Crawl kubeflow.org documentation pages.

    Args:
        max_pages: Optional limit on number of pages to crawl (for testing).

    Returns:
        List of dicts with: url, title, content, section, crawled_at.
    """
    config = get_config()
    base_url = config["base_url"]
    crawl_delay = config["crawl_delay"]

    sitemap_url = f"{base_url}/sitemap.xml"
    logger.info("Starting crawl from sitemap: %s", sitemap_url)

    urls = parse_sitemap(sitemap_url)
    if max_pages:
        urls = urls[:max_pages]

    results = []
    skipped = 0
    crawled_at = datetime.now(timezone.utc).isoformat()

    for i, url in enumerate(urls):
        logger.info("Crawling [%d/%d]: %s", i + 1, len(urls), url)

        response = fetch_with_retry(url)
        if response is None:
            skipped += 1
            continue

        extracted = extract_page_content(response.text)

        if len(extracted["content"]) < MIN_CONTENT_LENGTH:
            logger.info(
                "Skipping low-content page (%d chars): %s",
                len(extracted["content"]), url,
            )
            skipped += 1
            continue

        results.append({
            "url": url,
            "title": extracted["title"],
            "content": extracted["content"],
            "section": extract_section(url),
            "crawled_at": crawled_at,
        })

        # Be a good citizen
        if crawl_delay > 0 and i < len(urls) - 1:
            time.sleep(crawl_delay)

    logger.info(
        "Crawl complete: %d pages collected, %d skipped.",
        len(results), skipped,
    )
    return results


def save_results(results: List[Dict[str, str]], output_path: str) -> None:
    """Save crawled results to a JSONL file.

    Args:
        results: List of page data dicts.
        output_path: Path to write the JSONL file.
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for page in results:
            f.write(json.dumps(page, ensure_ascii=False) + "\n")
    logger.info("Saved %d pages to %s", len(results), output_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    # Test with 5 pages
    logger.info("=== Crawler Smoke Test (5 pages) ===")
    pages = crawl_kubeflow_docs(max_pages=5)
    for page in pages:
        logger.info(
            "  [%s] %s — %d chars",
            page["section"], page["title"], len(page["content"]),
        )
    if pages:
        save_results(pages, "/tmp/crawler_test_output.jsonl")
