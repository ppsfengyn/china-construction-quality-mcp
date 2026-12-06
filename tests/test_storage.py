from construction_quality_mcp.storage import KnowledgeStore


def test_add_get_list_and_search(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3")
    document_id = store.add_document({
        "source_id": "TEST-001",
        "title": "建筑工程质量监督示例文件",
        "content": "混凝土结构施工质量与验收要求示例文本",
        "issuing_authority": "示例发布机关",
        "document_number": "示例编号",
        "region": "湖北省襄阳市",
        "status": "官网标注有效",
        "verification_status": "元数据已核验",
        "source_url": "https://example.invalid/source",
    })

    document = store.get_document(document_id)
    assert document is not None
    assert document["title"] == "建筑工程质量监督示例文件"
    assert document["status"] == "官网标注有效"
    assert document["source_id"] == "TEST-001"

    sources = store.list_sources()
    assert len(sources) == 1
    assert sources[0]["document_number"] == "示例编号"
    assert sources[0]["verification_status"] == "元数据已核验"

    results = store.search("混凝土")
    assert len(results) == 1
    assert results[0]["id"] == document_id


def test_registry_import_is_idempotent(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3")
    record = {
        "source_id": "TEST-IDEMPOTENT",
        "title": "测试文件",
        "content": "工程质量监督",
        "status": "有效",
        "verification_status": "已核验",
    }
    first_id = store.add_document(record)
    second_id = store.add_document({**record, "status": "更新后的状态"})
    assert first_id == second_id
    assert store.health()["document_count"] == 1
    assert store.get_document(first_id)["status"] == "更新后的状态"


def test_empty_search_and_health(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3")
    assert store.search("   ") == []
    health = store.health()
    assert health["document_count"] == 0
    assert health["pending_verification_count"] == 0
    assert health["status"] == "ok"
