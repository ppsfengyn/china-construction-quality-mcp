# China Construction Quality MCP

面向中国建筑工程质量监督场景的开源知识检索与 MCP 服务项目，首期聚焦湖北省及襄阳市。

> 本项目用于工程质量知识辅助检索与学习，不替代现行法律法规、工程建设标准、主管部门正式文件及法定监督程序。使用前应核验文件的官方来源、适用地域、版本和现行效力。

## 项目目标

- 汇集可公开获取的工程质量法律法规、工程建设标准信息和住建监管文件。
- 为工程质量监督实务提供可追溯的知识检索入口。
- 通过 Model Context Protocol（MCP）向兼容的 AI 助手提供检索工具。
- 保留来源、发布机关、文件编号、发布日期、实施日期、效力状态和核验记录。

## 首期范围

1. 湖北省工程建设及工程质量相关规范、政策文件。
2. 襄阳市地方规范性文件及公开监管资料。
3. 工程质量监督实务知识与常见质量问题资料。

## 技术路线

首期采用 Python、SQLite 和全文检索（FTS5），先实现轻量、可本地运行、便于核验的数据底座；后续再评估向量检索、RAG 和更丰富的 MCP 工具。

## MCP 工具

- `search_quality_knowledge`：按关键词检索知识条目。
- `get_quality_document`：读取指定文件或知识条目详情。
- `list_quality_sources`：查看知识来源及元数据。
- `quality_knowledge_health`：检查本地知识库状态。

以上工具已在首期 MCP 服务入口中实现。

## 本地安装与运行

需要 Python 3.11 或更高版本。

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m construction_quality_mcp.import_registry
python -m pytest -q
```

默认数据库位置为 `.data/knowledge.sqlite3`，可通过环境变量 `CQ_MCP_DB_PATH` 指定其他位置。重复导入同一 `source_id` 会更新原记录，不会重复新增。

安装后可通过 `construction-quality-mcp` 启动 MCP 服务。服务以本地 SQLite 数据库为检索后端。

## 数据质量与合规原则

- 优先使用政府部门、标准发布机构等权威公开来源。
- 不把未核验的文件编号、发布日期、实施日期或效力状态标记为事实。
- 对已废止、失效、替代或存在适用范围限制的文件明确标注。
- 记录采集日期和原始来源链接，便于复核。
- 不上传涉密材料、内部监管资料、个人信息或未经授权的工程项目数据。
- 尊重法规标准及第三方资料的版权和使用条件。

## 开发状态

首期基础框架、MCP 检索接口、SQLite 存储、来源元数据导入程序和 GitHub Actions 测试流程已建立。来源登记已扩展至21条，新增住宅质量常见问题治理正式通知及2026年11月26日湖北省建设工程质量检测机构资质核准批次公告（仅为该批次名单，不代表全省完整名录）；已基于省住建厅2023年版《住宅工程质量常见问题防治手册》整理现场监督知识摘编，并将摘要纳入SQLite检索索引。已形成现场监督实务清单和梁（板）柱（墙）节点混凝土专项监督要点，明确文件原件、转载线索和待核验内容的区别。已登记湖北省《排水管网数智雨污分流建设技术标准》（DB42/T 2601-2026），2027年1月28日起实施；目前仅核验官方公告元数据，标准全文及条文尚未审阅。尚未导入标准全文；节点技术指引官方附件仍待取得并复核。

## 贡献

欢迎提交问题、修正和经权威来源核验的公开资料。提交资料时请附原始出处及必要的版本信息。

## License

本项目采用 MIT 许可证，详见 [LICENSE](LICENSE)。正式发布前将补充许可证及第三方资料使用说明。

## 首批公开来源目录

- `data/source_registry.json`：首批湖北省和襄阳市公开资料元数据登记表。
- `docs/initial-source-review-2026-12-06.md`：来源核验记录、版本替代提示和襄阳资料缺口。
- `docs/quality-supervision-topic-map.md`：工程质量监督知识分类框架。
- `docs/beam-column-joint-concrete-supervision.md`：梁（板）柱（墙）节点混凝土专项监督要点及来源核验边界。
- `docs/assistant-response-standard.md`：AI 助手证据等级、适用性核对、现场检查与整改闭环回答标准。
- `docs/residential-common-quality-issues-handbook.md`：湖北省2023年版住宅工程质量常见问题防治手册的现场监督知识摘编，含章节页码、核查要点和版本边界。
- `docs/official-source-portals.md`：湖北省、襄阳市和标准信息官方入口及采集顺序。

注意：来源目录记录的是官方页面元数据、核验状态及经整理的检索摘要，不等于已取得、审阅并获准再发布全部标准或文件全文。住宅质量通病摘编依据2023年版官方手册；2026年报道提及的第二版尚未取得全文。襄阳业主查验资料目前仅登记为地方实践报道，等待主管部门原始文件核验。

