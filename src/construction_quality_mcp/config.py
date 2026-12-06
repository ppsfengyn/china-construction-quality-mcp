"""Runtime configuration."""

from __future__ import annotations

import os
from pathlib import Path


def database_path() -> Path:
    """Return the configured SQLite path, defaulting to .data/knowledge.sqlite3."""
    configured = os.getenv("CQ_MCP_DB_PATH")
    if configured:
        return Path(configured).expanduser()
    return Path(".data/knowledge.sqlite3")
