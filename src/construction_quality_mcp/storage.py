"""SQLite-backed document metadata and full-text search."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    content TEXT NOT NULL DEFAULT '',
    source_type TEXT NOT NULL DEFAULT 'document',
    issuing_authority TEXT NOT NULL DEFAULT '',
    document_number TEXT NOT NULL DEFAULT '',
    region TEXT NOT NULL DEFAULT '',
    published_on TEXT NOT NULL DEFAULT '',
    effective_from TEXT NOT NULL DEFAULT '',
    effective_to TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT '待核实',
    source_url TEXT NOT NULL DEFAULT '',
    checked_on TEXT NOT NULL DEFAULT '',
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts USING fts5(
    title, content, document_number, issuing_authority,
    content='documents', content_rowid='id'
);

CREATE TRIGGER IF NOT EXISTS documents_ai AFTER INSERT ON documents BEGIN
    INSERT INTO documents_fts(rowid, title, content, document_number, issuing_authority)
    VALUES (new.id, new.title, new.content, new.document_number, new.issuing_authority);
END;

CREATE TRIGGER IF NOT EXISTS documents_ad AFTER DELETE ON documents BEGIN
    INSERT INTO documents_fts(documents_fts, rowid, title, content, document_number, issuing_authority)
    VALUES ('delete', old.id, old.title, old.content, old.document_number, old.issuing_authority);
END;

CREATE TRIGGER IF NOT EXISTS documents_au AFTER UPDATE ON documents BEGIN
    INSERT INTO documents_fts(documents_fts, rowid, title, content, document_number, issuing_authority)
    VALUES ('delete', old.id, old.title, old.content, old.document_number, old.issuing_authority);
    INSERT INTO documents_fts(rowid, title, content, document_number, issuing_authority)
    VALUES (new.id, new.title, new.content, new.document_number, new.issuing_authority);
END;
"""


class KnowledgeStore:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(SCHEMA)

    def add_document(self, document: dict[str, Any]) -> int:
        fields = (
            "title", "content", "source_type", "issuing_authority",
            "document_number", "region", "published_on", "effective_from",
            "effective_to", "status", "source_url", "checked_on", "notes",
        )
        values = [document.get(field, "") for field in fields]
        with self.connect() as connection:
            cursor = connection.execute(
                f"INSERT INTO documents ({', '.join(fields)}) VALUES ({', '.join('?' for _ in fields)})",
                values,
            )
            return int(cursor.lastrowid)

    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        if not query.strip():
            return []
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT d.id, d.title, d.document_number, d.issuing_authority,
                       d.region, d.status, d.source_url, snippet(documents_fts, 1, '[', ']', '…', 16) AS excerpt
                FROM documents_fts
                JOIN documents d ON d.id = documents_fts.rowid
                WHERE documents_fts MATCH ?
                ORDER BY rank
                LIMIT ?
                """,
                (query, max(1, min(limit, 100))),
            ).fetchall()
            if rows:
                return [dict(row) for row in rows]
            # SQLite's default FTS tokenizer does not reliably segment Chinese text.
            # Fall back to literal substring matching so short Chinese terms still work.
            pattern = f"%{query.strip()}%"
            fallback_rows = connection.execute(
                """
                SELECT id, title, document_number, issuing_authority, region,
                       status, source_url,
                       substr(content, 1, 240) AS excerpt
                FROM documents
                WHERE title LIKE ? OR content LIKE ? OR document_number LIKE ?
                   OR issuing_authority LIKE ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (pattern, pattern, pattern, pattern, max(1, min(limit, 100))),
            ).fetchall()
            return [dict(row) for row in fallback_rows]

    def get_document(self, document_id: int) -> dict[str, Any] | None:
        with self.connect() as connection:
            row = connection.execute(
                "SELECT * FROM documents WHERE id = ?", (document_id,)
            ).fetchone()
            return dict(row) if row else None

    def list_sources(self, limit: int = 50) -> list[dict[str, Any]]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT id, title, source_type, issuing_authority, document_number,
                       region, status, source_url, checked_on
                FROM documents ORDER BY id DESC LIMIT ?
                """,
                (max(1, min(limit, 200)),),
            ).fetchall()
            return [dict(row) for row in rows]

    def health(self) -> dict[str, Any]:
        with self.connect() as connection:
            count = connection.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
        return {"database": str(self.path), "document_count": count, "status": "ok"}
