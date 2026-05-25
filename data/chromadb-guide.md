# ChromaDB 使用说明

## 什么是 ChromaDB

ChromaDB 是一个轻量级向量数据库，适合本地开发和原型验证。本项目将其作为 RAG 知识库的持久化存储。

## 主要特点

- **本地持久化**：数据默认保存在 `./chroma_db` 目录，无需独立数据库服务
- **LangChain 集成**：通过 `langchain-chroma` 包与 LangChain 无缝配合
- **SQLite 后端**：底层使用 SQLite，开箱即用，零运维
- **相似度检索**：支持 cosine 相似度搜索，返回与 query 最相近的 chunk

## 配置项

| 环境变量 | 说明 | 默认值 |
|----------|------|--------|
| CHROMA_PERSIST_DIR | 持久化目录 | ./chroma_db |
| COLLECTION_NAME | 集合名称 | rag_docs |

## 常用操作

入库：运行 `python steps/step3_ingest_docs.py`，将 `data/` 下文档加载、分块、向量化后写入 ChromaDB。

检索：通过 `src/vector_store.py` 的 `similarity_search` 或 `retrieve_documents` 查询。

清空重建：删除 `chroma_db/` 目录后重新运行 step3（当前为全量重建模式）。

## 与 BM25 索引的关系

Phase 1 混合检索会在 `chroma_db/bm25_index.json` 保存 BM25 关键词索引。向量库与 BM25 索引应在同一入库流程中同步更新。

## 生产环境迁移

学习阶段 ChromaDB 足够。文档量超过百万 chunk 或需要分布式部署时，可考虑 Milvus、Qdrant 等。迁移时需重新 Embedding 并导入数据。
