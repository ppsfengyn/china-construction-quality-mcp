"""Data models used by the knowledge store."""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(slots=True)
class SourceMetadata:
    title: str
    source_id: str = ""
    source_type: str = "document"
    issuing_authority: str = ""
    document_number: str = ""
    region: str = ""
    published_on: str = ""
    effective_from: str = ""
    effective_to: str = ""
    status: str = "待核实"
    verification_status: str = "待核实"
    source_url: str = ""
    checked_on: str = ""
    notes: str = ""

    def to_dict(self) -> dict[str, str]:
        return asdict(self)
