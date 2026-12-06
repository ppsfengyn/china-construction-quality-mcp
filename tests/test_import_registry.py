import json

from construction_quality_mcp.import_registry import import_registry
from construction_quality_mcp.storage import KnowledgeStore


def test_import_registry_creates_searchable_records(tmp_path):
    registry_path = tmp_path / "registry.json"
    db_path = tmp_path / "knowledge.sqlite3"
    registry_path.write_text(
        json.dumps({
            "records": [{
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
            }]
        }, ensure_ascii=False),
        encoding="utf-8",
    )

    assert import_registry(registry_path, db_path) == 1
    assert import_registry(registry_path, db_path) == 1

    store = KnowledgeStore(db_path)
    assert store.health()["document_count"] == 1
    results = store.search("质量监督")
    assert len(results) == 1
    assert results[0]["source_id"] == "SAMPLE-001"
    assert results[0]["verification_status"] == "元数据已核验"
