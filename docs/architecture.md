# Architecture

## Initial flow

`Official/public source` → `metadata and content review` → `SQLite documents table` → `FTS5 index` → `MCP tools` → `AI assistant`

## Components

- **Source governance:** each item records title, issuing authority, document number, region, dates, status, source URL and verification date.
- **Storage:** SQLite stores source metadata and text. FTS5 provides keyword retrieval.
- **MCP interface:** FastMCP exposes search, document detail, source listing and health tools.
- **Future retrieval:** evaluate chunking, embeddings and RAG only after the source corpus and metadata rules are stable.

## Important boundaries

1. A search result is not a legal conclusion.
2. A source marked `待核实` must not be presented as currently effective.
3. Jurisdiction, applicability, version and effective dates must be checked against authoritative sources.
4. Public repository content must not contain confidential supervision records, personal information or unauthorized project documents.

## Next milestones

1. Add unit tests and run them in a clean Python environment.
2. Add a controlled import format for verified public sources.
3. Add source provenance and duplicate detection.
4. Add document chunking and optional semantic retrieval.
5. Add domain-specific evaluation cases for Hubei and Xiangyang.
