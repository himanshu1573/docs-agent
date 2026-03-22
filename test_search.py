import sys
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(message)s')
logger = logging.getLogger(__name__)

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from pipelines.shared.milvus_utils import connect, search
    from pipelines.shared.embedding_utils import EmbeddingClient
    from pymilvus import Collection
except ImportError as e:
    logger.error("Could not import required modules. Ensure you are in the venv: %s", e)
    sys.exit(1)

def quick_search(query_text):
    """Run a quick search across both documentation and code collections."""
    try:
        connect()
        embedder = EmbeddingClient()
        logger.info("Embedding query...")
        query_vec = embedder.embed_texts([query_text])[0]
        
        results = []
        # Search both collections
        for col_name in ["docs_collection", "code_collection"]:
            try:
                col = Collection(col_name)
                col.load()
                
                # Pick fields based on collection schema
                if col_name == "docs_collection":
                    out_fields = ["chunk_text", "source_url", "heading", "page_title"]
                else:
                    out_fields = ["chunk_text", "file_path", "symbol_name"]
                
                hits = search(col, query_vec, top_k=10, output_fields=out_fields)
                for h in hits:
                    h['col'] = col_name
                results.extend(hits)
            except Exception as e:
                logger.debug("Could not search collection %s: %s", col_name, e)
                continue

        # Sort combined results by distance (closest first for COSINE)
        results.sort(key=lambda x: x.get('distance', 0), reverse=True)
        
        print("\n" + "="*80)
        print(f"SEARCH RESULTS FOR: '{query_text}'")
        print("="*80)
        
        if not results:
            print("No results found.")
            return

        for i, res in enumerate(results[:10]): # Show top 10 combined
            col = res['col']
            dist = res.get('distance', 0)
            text = res.get('chunk_text', '')
            
            if col == "docs_collection":
                source = res.get('source_url', 'Unknown URL')
                location = f"{res.get('page_title')} > {res.get('heading')}"
            else:
                source = res.get('file_path', 'Unknown file')
                location = res.get('symbol_name', 'Global')

            is_code = "```" in text
            tag = "💻 CODE BLOCK FOUND" if is_code else "📄 TEXT ONLY"
            
            print(f"\n[{i+1}] {tag} | Score: {dist:.4f}")
            print(f"📍 Location: {location}")
            print(f"🔗 Source:   {source}")
            
            if is_code:
                # Extract and show the first code block
                start = text.find("```")
                end = text.find("```", start + 3) + 3
                if end > start:
                    print("-" * 20)
                    print(text[start:end])
                    print("-" * 20)
                else:
                    print(f"📝 Excerpt: {text[start:start+800]}...")
            else:
                clean_text = text.replace('\n', ' ')
                print(f"📝 Excerpt:  {clean_text[:500]}...")
            print("-" * 40)

    except Exception as e:
        logger.error("Search failed: %s", e)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python test_search.py \"your question here\"")
        sys.exit(1)
    
    query = " ".join(sys.argv[1:])
    quick_search(query)
