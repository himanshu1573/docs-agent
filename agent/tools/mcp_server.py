"""FastMCP server exposing the Kubeflow retrieval tools."""

from __future__ import annotations

import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

try:
    from mcp.server.fastmcp import FastMCP
except ImportError:  # pragma: no cover - compatibility fallback
    from fastmcp import FastMCP  # type: ignore

from agent.tools.search_code_tool import CodeSearchTool
from agent.tools.search_docs_tool import DocsSearchTool

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)
logger = logging.getLogger(__name__)

PORT = int(os.environ.get("MCP_SERVER_PORT", "8083"))
TRANSPORT = os.environ.get("MCP_TRANSPORT", "http").lower()

docs_tool = DocsSearchTool()
code_tool = CodeSearchTool()

# FastMCP follows the MCP quickstart pattern: tool schemas are inferred from
# signatures and docstrings, which keeps the exposed tool contract explicit.
mcp = FastMCP("kubeflow-rag-mcp")


@mcp.tool()
def search_kubeflow_docs(query: str, top_k: int = 5) -> dict:
    """Search Kubeflow documentation in the docs_collection."""
    return docs_tool.search(query=query, top_k=top_k)


@mcp.tool()
def search_kubeflow_code(
    query: str,
    top_k: int = 5,
    file_type: str | None = None,
) -> dict:
    """Search Kubeflow manifests and code in the code_collection."""
    return code_tool.search(query=query, top_k=top_k, file_type=file_type)


def main() -> None:
    """Run the MCP server with the configured transport."""
    if TRANSPORT == "stdio":
        logger.info("Starting FastMCP server with stdio transport")
        mcp.run(transport="stdio")
        return

    logger.info(
        "Starting FastMCP server with streamable-http transport on port %d",
        PORT,
    )
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=PORT,
    )


if __name__ == "__main__":
    main()
