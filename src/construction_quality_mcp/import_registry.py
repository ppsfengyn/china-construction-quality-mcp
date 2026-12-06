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
    if not isinstance(payload, dict):
        raise ValueError("Registry JSON must be an object.")
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError("Registry JSON must contain a 'records' array.")

    seen: set[str] = set()
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"Registry record {index} must be JSON objects.")
        source_id = record.get("source_id")
        title = record.get("title")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError(f"Registry record {index} must contain a non-empty source_id.")
        if not isinstance(title, str) or not title.strip():
            raise ValueError(f"Registry record {index} must contain a non-empty title.")
        if source_id != source_id.strip():
            raise ValueError(f"Registry record {index} source_id must not contain surrounding whitespace.")
        if source_id in seen:
            raise ValueError(f"Duplicate source_id in registry: {source_id}")
        seen.add(source_id)
        topics = record.get("topic", [])
        if not isinstance(topics, (list, str)):
            raise ValueError(f"Registry record {index} topic must be a string or array.")
        if isinstance(topics, list) and any(not isinstance(topic, str) for topic in topics):
            raise ValueError(f"Registry record {index} topic entries must be strings.")
        for field in ("notes", "knowledge_summary"):
            value = record.get(field, "")
            if not isinstance(value, str):
                raise ValueError(f"Registry record {index} {field} must be a string.")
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
            record.get("knowledge_summary", ""),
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
        help="Path to the reviewed JSON source registry.",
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
