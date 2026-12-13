import json
from pathlib import Path

import pytest

from construction_quality_mcp.import_registry import import_registry, load_registry
from construction_quality_mcp.storage import KnowledgeStore


def write_registry(path, records):
    path.write_text(json.dumps({"records": records}, ensure_ascii=False), encoding="utf-8")


def test_import_registry_creates_searchable_records(tmp_path):
    registry_path = tmp_path / "registry.json"
    db_path = tmp_path / "knowledge.sqlite3"
    write_registry(registry_path, [{
        "source_id": "SAMPLE-001",
        "title": "湖北工程质量监督资料示例",
        "document_title": "工程质量监督办法",
        "topic": ["质量监督", "工程验收"],
        "source_type": "行政规范性文件",
        "issuing_authority": "湖北省住房和城乡建设厅",
        "document_number": "鄂建设规〔20XX〕1号",
        "region": "湖北省",
        "official_page_status": "官网标注有效",
        "verification_status": "元数据已核验",
        "source_url": "https://example.invalid/source",
        "checked_on": "2026-12-06",
        "notes": "仅用于测试。",
    }])

    assert import_registry(registry_path, db_path) == 1
    assert import_registry(registry_path, db_path) == 1

    store = KnowledgeStore(db_path)
    assert store.health()["document_count"] == 1
    results = store.search("质量监督")
    assert len(results) == 1
    assert results[0]["source_id"] == "SAMPLE-001"
    assert results[0]["verification_status"] == "元数据已核验"


def test_registry_rejects_missing_source_id_or_title(tmp_path):
    path = tmp_path / "invalid.json"
    write_registry(path, [{"source_id": "MISSING-TITLE"}])
    with pytest.raises(ValueError, match="non-empty title"):
        load_registry(path)


def test_registry_rejects_duplicate_source_ids(tmp_path):
    path = tmp_path / "duplicate.json"
    write_registry(path, [
        {"source_id": "DUP-1", "title": "第一条"},
        {"source_id": "DUP-1", "title": "第二条"},
    ])
    with pytest.raises(ValueError, match="Duplicate source_id"):
        load_registry(path)


def test_registry_rejects_non_object_record(tmp_path):
    path = tmp_path / "bad-record.json"
    write_registry(path, ["not-an-object"])
    with pytest.raises(ValueError, match="must be JSON objects"):
        load_registry(path)


def test_project_source_registry_is_consistent():
    registry_path = Path(__file__).resolve().parents[1] / "data" / "source_registry.json"
    records = load_registry(registry_path)
    source_ids = [record["source_id"] for record in records]
    assert len(source_ids) == len(set(source_ids))
    assert len(records) >= 18
    assert all(record["title"].strip() for record in records)
    # 襄阳市住新局站点 https 证书与域名不匹配，官方页面只能以 http 打开，
    # 故仅对该官方域名放行 http，其余来源仍须 https。
    assert all(
        record.get("source_url", "").startswith("https://")
        or record.get("source_url", "").startswith("http://szjj.xiangyang.gov.cn/")
        for record in records
    )
    assert all(
        isinstance(record.get("topic", []), list)
        and all(isinstance(topic, str) and topic.strip() for topic in record.get("topic", []))
        for record in records
    )


def test_handbook_registry_has_curated_summary():
    registry_path = Path(__file__).resolve().parents[1] / "data" / "source_registry.json"
    records = load_registry(registry_path)
    handbook = next(
        record for record in records
        if record["source_id"] == "HUBEI-RESIDENTIAL-COMMON-ISSUES-MANUAL-2023"
    )
    assert "knowledge_summary" in handbook
    assert "防水层" in handbook["knowledge_summary"]


def test_curated_handbook_summary_is_searchable(tmp_path):
    registry_path = Path(__file__).resolve().parents[1] / "data" / "source_registry.json"
    db_path = tmp_path / "knowledge.sqlite3"
    assert import_registry(registry_path, db_path) >= 18

    store = KnowledgeStore(db_path)
    results = store.search("防水层")
    assert any(
        result["source_id"] == "HUBEI-RESIDENTIAL-COMMON-ISSUES-MANUAL-2023"
        for result in results
    )
