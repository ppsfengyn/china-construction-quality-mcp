"""SQLite-backed document metadata and full-text search."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id TEXT NOT NULL DEFAULT '',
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
    verification_status TEXT NOT NULL DEFAULT '待核实',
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
            # Lightweight forward migration for databases created by earlier versions.
            columns = {row["name"] for row in connection.execute("PRAGMA table_info(documents)")}
            migrations = {
                "source_id": "TEXT NOT NULL DEFAULT ''",
                "verification_status": "TEXT NOT NULL DEFAULT '待核实'",
            }
            for name, definition in migrations.items():
                if name not in columns:
                    connection.execute(f"ALTER TABLE documents ADD COLUMN {name} {definition}")
            connection.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_documents_source_id "
                "ON documents(source_id) WHERE source_id <> ''"
            )

    def add_document(self, document: dict[str, Any]) -> int:
        fields = (
            "source_id", "title", "content", "source_type", "issuing_authority",
            "document_number", "region", "published_on", "effective_from",
            "effective_to", "status", "verification_status", "source_url",
            "checked_on", "notes",
        )
        values = [document.get(field, "") for field in fields]
        with self.connect() as connection:
            source_id = document.get("source_id", "")
            if source_id:
                existing = connection.execute(
                    "SELECT id FROM documents WHERE source_id = ?", (source_id,)
                ).fetchone()
                if existing:
                    assignments = ", ".join(f"{field} = ?" for field in fields if field != "source_id")
                    update_values = [document.get(field, "") for field in fields if field != "source_id"]
                    connection.execute(
                        f"UPDATE documents SET {assignments} WHERE id = ?",
                        [*update_values, existing["id"]],
                    )
                    return int(existing["id"])
            cursor = connection.execute(
                f"INSERT INTO documents ({', '.join(fields)}) VALUES ({', '.join('?' for _ in fields)})",
                values,
            )
            return int(cursor.lastrowid)

    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        if not query.strip():
            return []
        safe_limit = max(1, min(limit, 100))
        with self.connect() as connection:
            try:
                rows = connection.execute(
                    """
                    SELECT d.id, d.source_id, d.title, d.document_number,
                           d.issuing_authority, d.region, d.status,
                           d.verification_status, d.source_url,
                           snippet(documents_fts, 1, '[', ']', '…', 16) AS excerpt
                    FROM documents_fts
                    JOIN documents d ON d.id = documents_fts.rowid
                    WHERE documents_fts MATCH ?
                    ORDER BY rank
                    LIMIT ?
                    """,
                    (query, safe_limit),
                ).fetchall()
            except sqlite3.OperationalError:
                rows = []
            if rows:
                return [dict(row) for row in rows]
            # SQLite's default FTS tokenizer does not reliably segment Chinese text.
            # Fall back to literal substring matching so short Chinese terms still work.
            pattern = f"%{query.strip()}%"
            fallback_rows = connection.execute(
                """
                SELECT id, source_id, title, document_number, issuing_authority,
                       region, status, verification_status, source_url,
                       substr(content, 1, 240) AS excerpt
                FROM documents
                WHERE title LIKE ? OR content LIKE ? OR document_number LIKE ?
                   OR issuing_authority LIKE ? OR notes LIKE ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (pattern, pattern, pattern, pattern, pattern, safe_limit),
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
                SELECT id, source_id, title, source_type, issuing_authority,
                       document_number, region, status, verification_status,
                       source_url, checked_on
                FROM documents ORDER BY id DESC LIMIT ?
                """,
                (max(1, min(limit, 200)),),
            ).fetchall()
            return [dict(row) for row in rows]

    def health(self) -> dict[str, Any]:
        with self.connect() as connection:
            count = connection.execute("SELECT COUNT(*) FROM documents").fetchone()[0]
            pending = connection.execute(
                "SELECT COUNT(*) FROM documents WHERE verification_status LIKE '%待核实%'"
            ).fetchone()[0]
        return {
            "database": str(self.path),
            "document_count": count,
            "pending_verification_count": pending,
            "status": "ok",
        }
