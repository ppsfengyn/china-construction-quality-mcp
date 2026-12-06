"""Import the reviewed JSON source registry into the local SQLite database."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .config import database_path
from .storage import KnowledgeStore


def load_registry(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError("Registry JSON must contain a 'records' array.")
    for record in records:
        if not record.get("source_id") or not record.get("title"):
            raise ValueError("Every source record must contain source_id and title.")
    return records


def import_registry(registry_path: Path, db_path: Path | None = None) -> int:
    records = load_registry(registry_path)
    store = KnowledgeStore(db_path or database_path())
    imported = 0

    for record in records:
        topics = record.get("topic", [])
        if isinstance(topics, str):
            topics = [topics]
        content_parts = [
            record.get("document_title", ""),
            "主题：" + "、".join(topics),
            record.get("notes", ""),
        ]
        store.add_document({
            "source_id": record["source_id"],
            "title": record["title"],
            "content": "\n".join(part for part in content_parts if part),
            "source_type": record.get("source_type", "document"),
            "issuing_authority": record.get("issuing_authority", ""),
            "document_number": record.get("document_number", ""),
            "region": record.get("region", ""),
            "published_on": record.get("published_on", ""),
            "effective_from": record.get("effective_from", ""),
            "effective_to": record.get("effective_to", ""),
            "status": record.get("official_page_status", "待核实"),
            "verification_status": record.get("verification_status", "待核实"),
            "source_url": record.get("source_url", ""),
            "checked_on": record.get("checked_on", ""),
            "notes": record.get("notes", ""),
        })
        imported += 1

    return imported


def main() -> None:
    parser = argparse.ArgumentParser(description="Import source_registry.json into SQLite.")
    parser.add_argument(
        "--registry",
        type=Path,
        default=Path("data/source_registry.json"),
        help="Path to the reviewed source registry JSON.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=None,
        help="Optional SQLite database path. Defaults to CQ_MCP_DB_PATH or .data/knowledge.sqlite3.",
    )
    args = parser.parse_args()
    count = import_registry(args.registry, args.db)
    print(f"Imported or updated {count} source records.")


if __name__ == "__main__":
    main()
