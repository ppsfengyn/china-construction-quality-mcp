"""MCP server exposing construction quality knowledge tools."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .config import database_path
from .storage import KnowledgeStore

mcp = FastMCP("china-construction-quality")
store = KnowledgeStore(database_path())


@mcp.tool()
def search_quality_knowledge(query: str, limit: int = 10) -> list[dict]:
    """Search indexed construction quality knowledge. Use exact terms or FTS5 syntax."""
    try:
        return store.search(query, limit)
    except Exception as exc:
        return [{"error": str(exc), "hint": "Check query syntax and local database contents."}]


@mcp.tool()
def get_quality_document(document_id: int) -> dict:
    """Get a document and its source/effectiveness metadata by local document ID."""
    result = store.get_document(document_id)
    return result or {"error": f"Document {document_id} was not found."}


@mcp.tool()
def list_quality_sources(limit: int = 50) -> list[dict]:
    """List indexed sources and their verification status."""
    return store.list_sources(limit)


@mcp.tool()
def quality_knowledge_health() -> dict:
    """Return local knowledge database health and document count."""
    return store.health()


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
