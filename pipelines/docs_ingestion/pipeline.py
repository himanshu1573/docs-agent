"""
Docs Ingestion — KFP v2 Pipeline

Orchestrates the complete documentation ingestion flow:
  crawler -> chunker -> embedder -> loader

Uses KFP v2 SDK with @dsl.component decorators.
Each component runs in its own container with specified base image.

Usage:
  # Compile to YAML
  python pipelines/docs_ingestion/pipeline.py

  # Run locally (without KFP)
  python -m pipelines.docs_ingestion.pipeline --local
"""

import os
import sys

import kfp
from kfp import dsl
from kfp.dsl import Dataset, Input, Output


# ─── KFP Components ─────────────────────────────────────────────────────────

@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=[
        "requests==2.31.0",
        "beautifulsoup4==4.12.3",
    ],
)
def crawl_docs(
    base_url: str,
    crawl_delay: float,
    max_pages: int,
    crawled_data: Output[Dataset],
):
    """Crawl kubeflow.org documentation pages via sitemap.xml.

    Args:
        base_url: Base URL for kubeflow docs (e.g., https://www.kubeflow.org).
        crawl_delay: Delay in seconds between requests.
        max_pages: Max pages to crawl (0 = unlimited).
        crawled_data: Output dataset artifact for crawled pages.
    """
    import json
    import logging
    import re
    import time
    from datetime import datetime, timezone
    from xml.etree import ElementTree

    import requests
    from bs4 import BeautifulSoup

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("crawler")

    SITEMAP_NS = {"ns": "http://www.sitemaps.org/schemas/sitemap/0.9"}

    def fetch(url, retries=3):
        for attempt in range(retries):
            try:
                resp = requests.get(url, timeout=30, headers={
                    "User-Agent": "Kubeflow-DocsAgent-Crawler/1.0"
                })
                resp.raise_for_status()
                return resp
            except Exception as e:
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    logger.error("Failed: %s — %s", url, e)
        return None

    def fix_url(raw):
        prefix = "https://www.kubeflow.org"
        if raw.startswith(prefix + prefix):
            return raw[len(prefix):]
        if raw.startswith(prefix + "https://"):
            return raw[len(prefix):]
        return raw

    # Parse sitemap
    resp = fetch(f"{base_url}/sitemap.xml")
    if not resp:
        raise RuntimeError("Cannot fetch sitemap")

    root = ElementTree.fromstring(resp.content)
    urls = []
    for elem in root.findall("ns:url", SITEMAP_NS):
        loc = elem.find("ns:loc", SITEMAP_NS)
        if loc is not None and loc.text:
            url = fix_url(loc.text.strip())
            if "/docs/" in url:
                urls.append(url)

    if max_pages > 0:
        urls = urls[:max_pages]

    logger.info("Found %d docs URLs from sitemap.", len(urls))

    results = []
    crawled_at = datetime.now(timezone.utc).isoformat()

    for i, url in enumerate(urls):
        logger.info("[%d/%d] %s", i + 1, len(urls), url)
        resp = fetch(url)
        if not resp:
            continue

        soup = BeautifulSoup(resp.text, "html.parser")
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else "Untitled"
        title = re.sub(r"\s*[|–-]\s*Kubeflow\s*$", "", title)

        for sel in ["nav", "footer", "header", "aside", "script", "style",
                     ".navbar", ".sidebar", ".toc", ".breadcrumb",
                     ".td-sidebar", ".td-toc", ".td-navbar",
                     ".edit-page", ".page-meta"]:
            for el in soup.select(sel):
                el.decompose()

        main = (
            soup.find("main")
            or soup.find("article")
            or soup.find("div", class_=re.compile(r"content|td-content|docs-content"))
            or soup.body
            or soup
        )

        # Preserve heading structure so downstream chunking can split correctly.
        for tag_name, md_prefix in [("h1", "#"), ("h2", "##"), ("h3", "###"), ("h4", "####")]:
            for heading_tag in main.find_all(tag_name):
                heading_text = heading_tag.get_text(strip=True)
                if heading_text:
                    heading_tag.replace_with(f"\n\n{md_prefix} {heading_text}\n\n")

        # Preserve code blocks as inline fenced text markers instead of flattening them away.
        for code_tag in main.find_all(["code", "pre"]):
            code_text = code_tag.get_text()
            code_tag.replace_with(f"`{code_text}`")

        content = main.get_text(separator="\n", strip=False)
        content = re.sub(r"\n{3,}", "\n\n", content)
        content = re.sub(r"[ \t]+", " ", content).strip()

        if len(content) < 200:
            continue

        section_match = re.search(r"/docs/([^/]+)", url)
        section = section_match.group(1) if section_match else "root"

        results.append({
            "url": url, "title": title.strip(), "content": content.strip(),
            "section": section, "crawled_at": crawled_at,
        })

        if crawl_delay > 0 and i < len(urls) - 1:
            time.sleep(crawl_delay)

    logger.info("Crawled %d pages.", len(results))

    with open(crawled_data.path, "w") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["tiktoken==0.7.0"],
)
def chunk_docs(
    crawled_data: Input[Dataset],
    chunk_size: int,
    chunk_overlap: int,
    chunked_data: Output[Dataset],
):
    """Chunk crawled documentation by headings with token-aware limits.

    Args:
        crawled_data: Input dataset of crawled pages.
        chunk_size: Maximum tokens per chunk.
        chunk_overlap: Token overlap between chunks.
        chunked_data: Output dataset of chunks.
    """
    import hashlib
    import json
    import logging
    import re

    import tiktoken

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("chunker")

    enc = tiktoken.get_encoding("cl100k_base")
    count_tokens = lambda t: len(enc.encode(t))

    def gen_id(url, idx):
        return hashlib.sha256(f"{url}::{idx}".encode()).hexdigest()[:32]

    def split_headings(content):
        pat = re.compile(r"^(#{2,4})\s+(.+)$", re.MULTILINE)
        matches = list(pat.finditer(content))
        if not matches:
            return [{"heading": "Overview", "text": content.strip()}]
        sections = []
        pre = content[:matches[0].start()].strip()
        if pre and len(pre) > 50:
            sections.append({"heading": "Introduction", "text": pre})
        for i, m in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
            text = content[m.end():end].strip()
            if text:
                sections.append({"heading": m.group(2).strip(), "text": text})
        return sections

    def recursive_split(text, max_t, overlap):
        if count_tokens(text) <= max_t:
            return [text]
        for sep in ["\n\n", "\n", ". ", " "]:
            parts = text.split(sep)
            if len(parts) <= 1:
                continue
            chunks, cur = [], ""
            for p in parts:
                cand = cur + sep + p if cur else p
                if count_tokens(cand) > max_t:
                    if cur:
                        chunks.append(cur.strip())
                        words = cur.split()
                        ow = max(1, int(overlap / 1.3))
                        cur = " ".join(words[-ow:]) + sep + p
                    else:
                        cur = p
                else:
                    cur = cand
            if cur.strip():
                chunks.append(cur.strip())
            if chunks:
                return chunks
        words = text.split()
        chunks, cw = [], []
        for w in words:
            cw.append(w)
            if count_tokens(" ".join(cw)) > max_t:
                chunks.append(" ".join(cw[:-1]))
                ow = max(1, int(overlap / 1.3))
                cw = cw[-ow:]
        if cw:
            chunks.append(" ".join(cw))
        return chunks

    pages = []
    with open(crawled_data.path) as f:
        for line in f:
            if line.strip():
                pages.append(json.loads(line))

    all_chunks = []
    for page in pages:
        sections = split_headings(page["content"])
        ci = 0
        context_prefix = f"Page: {page['title']} | Source: {page['url']}"
        for sec in sections:
            prefixed = f"{context_prefix}\n{sec['heading']}\n\n{sec['text']}"
            tc = count_tokens(prefixed)
            if tc <= chunk_size and tc >= 30:
                all_chunks.append({
                    "chunk_id": gen_id(page["url"], ci),
                    "source_url": page["url"], "page_title": page["title"],
                    "heading": sec["heading"][:256], "section": page.get("section", "")[:128],
                    "chunk_text": prefixed[:16384], "token_count": tc,
                    "chunk_index": ci, "crawled_at": page.get("crawled_at", ""),
                })
                ci += 1
            elif tc > chunk_size:
                for sub in recursive_split(prefixed, chunk_size, chunk_overlap):
                    st = count_tokens(sub)
                    if st >= 30:
                        all_chunks.append({
                            "chunk_id": gen_id(page["url"], ci),
                            "source_url": page["url"], "page_title": page["title"],
                            "heading": sec["heading"][:256], "section": page.get("section", "")[:128],
                            "chunk_text": sub[:16384], "token_count": st,
                            "chunk_index": ci, "crawled_at": page.get("crawled_at", ""),
                        })
                        ci += 1

    logger.info("Created %d chunks from %d pages.", len(all_chunks), len(pages))

    with open(chunked_data.path, "w") as f:
        for c in all_chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["sentence-transformers==2.7.0", "torch==2.3.0"],
)
def embed_docs(
    chunked_data: Input[Dataset],
    embedding_model: str,
    embedded_data: Output[Dataset],
):
    """Embed documentation chunks using configurable model.

    Args:
        chunked_data: Input dataset of chunks.
        embedding_model: Model name for embeddings.
        embedded_data: Output dataset with embeddings.
    """
    import json
    import logging

    from sentence_transformers import SentenceTransformer

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("embedder")

    chunks = []
    with open(chunked_data.path) as f:
        for line in f:
            if line.strip():
                chunks.append(json.loads(line))

    logger.info("Embedding %d chunks with %s", len(chunks), embedding_model)
    model = SentenceTransformer(embedding_model)

    texts = [c["chunk_text"] for c in chunks]
    batch_size = 32
    all_embeddings = []

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        embs = model.encode(batch, show_progress_bar=False)
        all_embeddings.extend([e.tolist() for e in embs])
        logger.info("Batch %d/%d done.", i // batch_size + 1,
                     (len(texts) + batch_size - 1) // batch_size)

    for chunk, emb in zip(chunks, all_embeddings):
        chunk["embedding"] = emb

    logger.info("Embedding complete.")

    with open(embedded_data.path, "w") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")


@dsl.component(
    base_image="python:3.11-slim",
    packages_to_install=["pymilvus==2.4.0"],
)
def load_docs(
    embedded_data: Input[Dataset],
    milvus_host: str,
    milvus_port: str,
    collection_name: str,
    embedding_dim: int,
):
    """Load embedded chunks into Milvus docs_collection.

    Args:
        embedded_data: Input dataset with embedded chunks.
        milvus_host: Milvus server host.
        milvus_port: Milvus server port.
        collection_name: Target collection name.
        embedding_dim: Vector dimension.
    """
    import json
    import logging

    from pymilvus import (Collection, CollectionSchema, DataType, FieldSchema,
                          connections, utility)

    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("loader")

    connections.connect("default", host=milvus_host, port=milvus_port)
    logger.info("Connected to Milvus at %s:%s", milvus_host, milvus_port)

    if not utility.has_collection(collection_name):
        fields = [
            FieldSchema("chunk_id", DataType.VARCHAR, max_length=128, is_primary=True),
            FieldSchema("source_url", DataType.VARCHAR, max_length=512),
            FieldSchema("page_title", DataType.VARCHAR, max_length=256),
            FieldSchema("heading", DataType.VARCHAR, max_length=256),
            FieldSchema("section", DataType.VARCHAR, max_length=128),
            FieldSchema("chunk_text", DataType.VARCHAR, max_length=16384),
            FieldSchema("token_count", DataType.INT64),
            FieldSchema("chunk_index", DataType.INT64),
            FieldSchema("crawled_at", DataType.VARCHAR, max_length=64),
            FieldSchema("embedding", DataType.FLOAT_VECTOR, dim=embedding_dim),
        ]
        schema = CollectionSchema(fields, "Kubeflow docs chunks")
        collection = Collection(collection_name, schema)
        collection.create_index("embedding", {
            "metric_type": "COSINE", "index_type": "HNSW",
            "params": {"M": 16, "efConstruction": 200},
        })
        logger.info("Created collection: %s", collection_name)
    else:
        collection = Collection(collection_name)

    collection.load()

    chunks = []
    with open(embedded_data.path) as f:
        for line in f:
            if line.strip():
                chunks.append(json.loads(line))

    rows = []
    for c in chunks:
        rows.append({
            "chunk_id": str(c["chunk_id"])[:128],
            "source_url": str(c.get("source_url", ""))[:512],
            "page_title": str(c.get("page_title", ""))[:256],
            "heading": str(c.get("heading", ""))[:256],
            "section": str(c.get("section", ""))[:128],
            "chunk_text": str(c.get("chunk_text", ""))[:16384],
            "token_count": int(c.get("token_count", 0)),
            "chunk_index": int(c.get("chunk_index", 0)),
            "crawled_at": str(c.get("crawled_at", ""))[:64],
            "embedding": c["embedding"],
        })

    batch_size = 100
    inserted = 0
    for i in range(0, len(rows), batch_size):
        batch = rows[i:i + batch_size]
        collection.upsert(batch)
        inserted += len(batch)
        logger.info("Upserted batch %d/%d", i // batch_size + 1,
                     (len(rows) + batch_size - 1) // batch_size)

    collection.flush()
    logger.info("Loaded %d chunks into %s. Total: %d",
                inserted, collection_name, collection.num_entities)


# ─── Pipeline Definition ────────────────────────────────────────────────────

@dsl.pipeline(
    name="docs-ingestion-pipeline",
    description="Crawl kubeflow.org, chunk by headings, embed, and load into Milvus",
)
def docs_ingestion_pipeline(
    base_url: str = "https://www.kubeflow.org",
    crawl_delay: float = 1.0,
    max_pages: int = 0,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
    milvus_host: str = "localhost",
    milvus_port: str = "19530",
    collection_name: str = "docs_collection",
    embedding_dim: int = 384,
):
    """Full docs ingestion pipeline: crawl -> chunk -> embed -> load."""

    # Step 1: Crawl
    crawl_task = crawl_docs(
        base_url=base_url,
        crawl_delay=crawl_delay,
        max_pages=max_pages,
    )
    crawl_task.set_retry(num_retries=3, backoff_duration="30s", backoff_factor=2.0)

    # Step 2: Chunk
    chunk_task = chunk_docs(
        crawled_data=crawl_task.outputs["crawled_data"],
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunk_task.set_retry(num_retries=3, backoff_duration="30s", backoff_factor=2.0)

    # Step 3: Embed
    embed_task = embed_docs(
        chunked_data=chunk_task.outputs["chunked_data"],
        embedding_model=embedding_model,
    )
    embed_task.set_retry(num_retries=3, backoff_duration="30s", backoff_factor=2.0)

    # Step 4: Load
    load_task = load_docs(
        embedded_data=embed_task.outputs["embedded_data"],
        milvus_host=milvus_host,
        milvus_port=milvus_port,
        collection_name=collection_name,
        embedding_dim=embedding_dim,
    )
    load_task.set_retry(num_retries=3, backoff_duration="30s", backoff_factor=2.0)


# ─── Main ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if "--local" in sys.argv:
        # Local execution mode (no KFP cluster needed)
        print("Running docs ingestion pipeline locally...")
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
        from pipelines.docs_ingestion.components.crawler import crawl_kubeflow_docs, save_results
        from pipelines.docs_ingestion.components.chunker import chunk_all_pages, save_chunks
        from pipelines.docs_ingestion.components.embedder import embed_chunks, save_embedded_chunks
        from pipelines.docs_ingestion.components.loader import load_to_milvus

        import logging
        logging.basicConfig(level=logging.INFO)

        # Support --max_pages 10 locally, else default to 0 (all)
        max_p = 0
        if "--max_pages" in sys.argv:
            try:
                max_p = int(sys.argv[sys.argv.index("--max_pages") + 1])
            except (ValueError, IndexError):
                pass

        pages = crawl_kubeflow_docs(max_pages=max_p)
        chunks = chunk_all_pages(pages)
        embedded = embed_chunks(chunks)
        summary = load_to_milvus(embedded)
        print(f"Pipeline complete: {summary}")
    else:
        # Compile to YAML
        output_path = os.path.join(os.path.dirname(__file__), "pipeline.yaml")
        kfp.compiler.Compiler().compile(
            pipeline_func=docs_ingestion_pipeline,
            package_path=output_path,
        )
        print(f"Compiled docs ingestion pipeline to: {output_path}")
