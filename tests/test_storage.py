from construction_quality_mcp.storage import KnowledgeStore


def test_add_get_list_and_search(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3")
    document_id = store.add_document({
        "title": "建筑工程质量监督示例文件",
        "content": "混凝土结构施工质量与验收要求示例文本",
        "issuing_authority": "示例发布机关",
        "document_number": "示例编号",
        "region": "湖北省襄阳市",
        "status": "待核实",
        "source_url": "https://example.invalid/source",
    })

    document = store.get_document(document_id)
    assert document is not None
    assert document["title"] == "建筑工程质量监督示例文件"
    assert document["status"] == "待核实"

    sources = store.list_sources()
    assert len(sources) == 1
    assert sources[0]["document_number"] == "示例编号"

    results = store.search("混凝土")
    assert len(results) == 1
    assert results[0]["id"] == document_id


def test_empty_search_and_health(tmp_path):
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3")
    assert store.search("   ") == []
    health = store.health()
    assert health["document_count"] == 0
    assert health["status"] == "ok"
