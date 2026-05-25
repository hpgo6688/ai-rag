## Why

用户希望系统学习 RAG（检索增强生成），目前仅有 DeepSeek API，没有 OpenAI 或其他云端 AI 服务。需要一个可渐进式学习的本地项目：用 DeepSeek 做答案生成，用本地 Embedding 模型做向量化，避免额外 API 成本，并在 Cursor 中完成从文档入库到问答的完整链路。

## What Changes

- 新建 Python RAG 学习项目骨架（`src/` 模块化结构、`.env` 配置、`requirements.txt`）
- 集成 DeepSeek API（OpenAI 兼容接口）作为唯一云端 LLM
- 集成本地 Qwen3-Embedding-0.6B（via sentence-transformers）做文本向量化，无需额外 AI API
- 集成 ChromaDB 作为本地向量数据库，支持持久化
- 实现文档加载（TXT / Markdown / PDF / DOCX）、文本分块、入库、检索、RAG 问答
- 使用 LangChain LCEL 语法构建 RAG 链（非旧版 RetrievalQA）
- 提供分步学习脚本/入口，支持按阶段验证（API → Embedding → 入库 → 检索 → 完整 RAG）
- 添加 `.env.example`、`.gitignore`、`.cursorrules` 及 README 使用说明
- 附带 `data/` 示例文档，便于开箱体验

## Capabilities

### New Capabilities

- `document-ingestion`: 从多种格式加载文档、分块，并写入向量库
- `vector-retrieval`: 本地 Embedding 向量化与 ChromaDB 相似度检索
- `rag-qa`: 基于 DeepSeek 的 RAG 问答链，返回答案与引用来源

### Modified Capabilities

（无现有 spec，无需修改）

## Impact

- **新增代码**: `src/` 下 config、embeddings、loader、splitter、vector_store、rag_chain、main 及分步学习脚本
- **新增依赖**: langchain、langchain-openai、langchain-community、chromadb、sentence-transformers、pypdf、python-docx、python-dotenv 等
- **外部服务**: 仅 DeepSeek API（需用户自备 API Key）；Embedding 与向量库完全本地运行
- **本地资源**: 首次运行需下载 Qwen3-Embedding 模型（约 1.2GB 内存占用，CPU 可运行）
- **无破坏性变更**: 全新项目，不影响现有代码
