"""
Docs Ingestion — Chunker Component

Splits crawled documentation content into retrieval-optimized chunks
using heading-based (H2/H3) splitting with token-aware boundaries.

Chunking strategy:
  1. Split by H2/H3 headings (preserves semantic coherence)
  2. Each chunk includes the heading as context prefix
  3. Token limits: 100-500 tokens per chunk, 50 token overlap
  4. Oversized sections get recursive character splitting

Environment variables:
  CHUNK_SIZE_TOKENS: Max tokens per chunk (default: 500)
  CHUNK_OVERLAP_TOKENS: Overlap between adjacent chunks (default: 50)
"""

import hashlib
import json
import logging
import os
import re
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

# Try to use tiktoken, fall back to simple word-based counting
try:
    import tiktoken
    _ENCODER = tiktoken.get_encoding("cl100k_base")

    def count_tokens(text: str) -> int:
        """Count tokens using tiktoken cl100k_base encoding."""
        return len(_ENCODER.encode(text))
except ImportError:
    logger.warning("tiktoken not available, using approximate word-based token counting.")
    _ENCODER = None

    def count_tokens(text: str) -> int:
        """Approximate token count (words * 1.3)."""
        return int(len(text.split()) * 1.3)


def get_chunk_config() -> Dict[str, int]:
    """Get chunking configuration from environment.

    Returns:
        Dict with chunk_size and chunk_overlap in tokens.
    """
    return {
        "chunk_size": int(os.environ.get("CHUNK_SIZE_TOKENS", "500")),
        "chunk_overlap": int(os.environ.get("CHUNK_OVERLAP_TOKENS", "50")),
    }


def generate_chunk_id(source_url: str, chunk_index: int) -> str:
    """Generate a deterministic chunk ID from URL and index.

    Args:
        source_url: The source page URL.
        chunk_index: Sequential chunk index.

    Returns:
        SHA256 hash string (first 32 chars).
    """
    raw = f"{source_url}::{chunk_index}"
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def split_by_headings(content: str) -> List[Dict[str, str]]:
    """Split markdown-like content by H2, H3, and H4 headings.

    Args:
        content: Full page text content.

    Returns:
        List of dicts with 'heading' and 'text' keys.
    """
    # Match lines that look like H2, H3, or H4 headings
    heading_pattern = re.compile(r"^(#{2,4})\s+(.+)$", re.MULTILINE)

    sections = []
    matches = list(heading_pattern.finditer(content))

    if not matches:
        # No headings found — treat entire content as one section
        return [{"heading": "Overview", "text": content.strip()}]

    # Content before first heading
    pre_heading = content[: matches[0].start()].strip()
    if pre_heading and len(pre_heading) > 30:
        sections.append({"heading": "Introduction", "text": pre_heading})

    # Split by heading boundaries
    for i, match in enumerate(matches):
        heading = match.group(2).strip()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        text = content[start:end].strip()

        if text:
            sections.append({"heading": heading, "text": text})

    return sections


def recursive_split(
    text: str, max_tokens: int, overlap_tokens: int
) -> List[str]:
    """Recursively split text into chunks under the token limit.

    Uses a hierarchy of separators: paragraph -> sentence -> word.

    Args:
        text: Text to split.
        max_tokens: Maximum tokens per chunk.
        overlap_tokens: Number of overlap tokens between chunks.

    Returns:
        List of text chunks.
    """
    if count_tokens(text) <= max_tokens:
        return [text]

    # Try progressively finer separators
    separators = ["\n\n", "\n", ". ", " "]

    for sep in separators:
        parts = text.split(sep)
        if len(parts) <= 1:
            continue

        chunks = []
        current = ""

        for part in parts:
            candidate = current + sep + part if current else part

            if count_tokens(candidate) > max_tokens:
                if current:
                    chunks.append(current.strip())
                    # Overlap: keep tail of current chunk
                    if overlap_tokens > 0:
                        words = current.split()
                        # Approximate overlap by words
                        overlap_words = max(1, int(overlap_tokens / 1.3))
                        overlap_text = " ".join(words[-overlap_words:])
                        current = overlap_text + sep + part
                    else:
                        current = part
                else:
                    # Single part exceeds limit — try finer separator
                    current = part
            else:
                current = candidate

        if current.strip():
            chunks.append(current.strip())

        if chunks:
            return chunks

    # Last resort: hard split by character
    logger.warning("Hard splitting text of %d tokens.", count_tokens(text))
    words = text.split()
    chunks = []
    current_words = []
    for word in words:
        current_words.append(word)
        if count_tokens(" ".join(current_words)) > max_tokens:
            chunks.append(" ".join(current_words[:-1]))
            # Overlap
            overlap_words = max(1, int(overlap_tokens / 1.3))
            current_words = current_words[-overlap_words:]

    if current_words:
        chunks.append(" ".join(current_words))

    return chunks


def chunk_page(page: Dict[str, str]) -> List[Dict[str, Any]]:
    """Chunk a single crawled page into retrieval-ready chunks.

    Args:
        page: Dict with url, title, content, section, crawled_at.

    Returns:
        List of chunk dicts ready for embedding and storage.
    """
    config = get_chunk_config()
    max_tokens = config["chunk_size"]
    overlap = config["chunk_overlap"]
    min_tokens = 30  # Lowered from 100 — short sections often contain critical info

    sections = split_by_headings(page["content"])
    chunks = []
    chunk_index = 0

    # Build a context prefix: "Page: <title> | Source: <url>"
    page_title = page.get("title", "Untitled")
    source_url = page.get("url", "")
    context_prefix = f"Page: {page_title} | Source: {source_url}"

    for section in sections:
        heading = section["heading"]
        text = section["text"]

        # Prepend page context + heading for better embedding specificity
        prefixed_text = f"{context_prefix}\n{heading}\n\n{text}"
        token_count = count_tokens(prefixed_text)

        if token_count <= max_tokens:
            if token_count >= min_tokens:
                chunks.append({
                    "chunk_id": generate_chunk_id(page["url"], chunk_index),
                    "source_url": page["url"],
                    "page_title": page_title,
                    "heading": heading[:256],
                    "section": page.get("section", "unknown")[:128],
                    "chunk_text": prefixed_text[:8192],
                    "token_count": token_count,
                    "chunk_index": chunk_index,
                    "crawled_at": page.get("crawled_at", ""),
                })
                chunk_index += 1
            else:
                logger.debug("Skipping short section (%d tokens): %s", token_count, heading)
        else:
            # Split oversized section
            sub_chunks = recursive_split(prefixed_text, max_tokens, overlap)
            for sub in sub_chunks:
                sub_tokens = count_tokens(sub)
                if sub_tokens >= min_tokens:
                    chunks.append({
                        "chunk_id": generate_chunk_id(page["url"], chunk_index),
                        "source_url": page["url"],
                        "page_title": page_title,
                        "heading": heading[:256],
                        "section": page.get("section", "unknown")[:128],
                        "chunk_text": sub[:8192],
                        "token_count": sub_tokens,
                        "chunk_index": chunk_index,
                        "crawled_at": page.get("crawled_at", ""),
                    })
                    chunk_index += 1

    return chunks


def chunk_all_pages(pages: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """Chunk all crawled pages.

    Args:
        pages: List of crawled page dicts.

    Returns:
        List of all chunk dicts across all pages.
    """
    all_chunks = []
    for i, page in enumerate(pages):
        page_chunks = chunk_page(page)
        all_chunks.extend(page_chunks)
        logger.info(
            "Chunked page [%d/%d] '%s' -> %d chunks",
            i + 1, len(pages), page.get("title", "?")[:50], len(page_chunks),
        )

    logger.info("Total chunks: %d from %d pages.", len(all_chunks), len(pages))
    return all_chunks


def save_chunks(chunks: List[Dict[str, Any]], output_path: str) -> None:
    """Save chunks to a JSONL file.

    Args:
        chunks: List of chunk dicts.
        output_path: Path to write the file.
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    logger.info("Saved %d chunks to %s", len(chunks), output_path)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    # Smoke test with sample content
    sample_page = {
        "url": "https://www.kubeflow.org/docs/started/introduction/",
        "title": "Introduction to Kubeflow",
        "content": (
            "## What is Kubeflow?\n\n"
            "Kubeflow is a cloud-native platform for machine learning operations. "
            "It provides tools for building, training, and deploying ML models on Kubernetes. "
            "The platform integrates with major cloud providers and supports various ML frameworks.\n\n"
            "## Key Components\n\n"
            "Kubeflow includes several key components:\n"
            "- **Kubeflow Pipelines** — for building and deploying ML workflows\n"
            "- **KServe** — for model serving and inference\n"
            "- **Katib** — for hyperparameter tuning\n"
            "- **Notebooks** — for interactive development\n\n"
            "## Getting Started\n\n"
            "To get started with Kubeflow, follow the installation guide. "
            "You can install it on any Kubernetes cluster."
        ),
        "section": "started",
        "crawled_at": "2026-03-20T12:00:00Z",
    }

    chunks = chunk_page(sample_page)
    logger.info("=== Chunker Smoke Test ===")
    for chunk in chunks:
        logger.info(
            "  [%s] heading='%s' tokens=%d",
            chunk["chunk_id"][:8], chunk["heading"], chunk["token_count"],
        )
