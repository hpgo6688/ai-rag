## Why

Naive RAG（纯向量 Top-K → LLM）已跑通，但检索精度、分块质量、入库效率和效果评估均停留在学习/demo 水平，无法应对生产场景中的专有名词检索、文档增量更新和可量化调优需求。现在需要在现有项目上分阶段引入进阶 RAG 能力，从「会用」走向「能调、能评、能维护」。

## What Changes

- **Phase 1 — 检索精排**：新增 Qwen3-Reranker 本地精排模块，粗召回 Top-N 后 rerank 取 Top-K 送入 LLM
- **Phase 1 — 混合检索**：新增 BM25 关键词检索，与向量检索通过 EnsembleRetriever 合并
- **Phase 2 — 评估体系**：新增 `eval/` 评估集与对比脚本，支持 Recall@K 及检索前后对比
- **Phase 3 — 增量入库**：入库改为按文件 hash/mtime 检测变更，仅处理新增/修改/删除文件，替代全量 `rmtree` 重建
- **Phase 3 — 结构化分块**：Markdown 文档支持按标题层级分块，保留语义完整性
- **Phase 4 — 查询改写**：支持 Multi-Query 扩展检索（可选 HyDE），提升口语化提问的召回率
- **Phase 4 — Agent RAG**：新增 Agent 模式，由 LLM 决定是否检索、检索几次及 query 内容
- 新增分步学习脚本（step6+）对应各阶段验证
- 更新 README 说明进阶能力与配置项

## Capabilities

### New Capabilities

- `reranker-retrieval`: 粗召回 + Cross-Encoder 精排，提升 Top-K 相关性
- `hybrid-retrieval`: BM25 与向量检索混合，改善专有名词与精确匹配召回
- `rag-evaluation`: 评估集定义、Recall@K 脚本及检索策略 A/B 对比
- `incremental-ingestion`: 基于文件变更检测的增量入库与按 source 删除旧 chunk
- `structured-chunking`: Markdown 标题层级分块及 chunk 参数可配置化
- `query-rewriting`: Multi-Query / HyDE 查询扩展，合并多路检索结果
- `agent-rag`: Agent 驱动的多轮检索问答，适用于多跳复杂问题

### Modified Capabilities

- `vector-retrieval`: 从纯向量 Top-K 扩展为可配置的混合检索 + Reranker 精排链路
- `document-ingestion`: 从全量重建改为默认增量入库；分块策略支持结构化 Markdown
- `rag-qa`: RAG 链支持查询改写与 Agent 模式；分步脚本扩展至 step6+

## Impact

- **修改代码**: `src/vector_store.py`, `src/rag_chain.py`, `src/splitter.py`, `src/config.py`；新增 `src/reranker.py`, `src/hybrid_retriever.py`, `src/query_rewrite.py`, `src/agent_rag.py`, `eval/` 目录
- **新增依赖**: `rank_bm25`（BM25）；Reranker 复用 `sentence-transformers` CrossEncoder
- **新增本地模型**: Qwen3-Reranker-0.6B（与现有 Qwen3-Embedding 同生态，首次运行自动下载）
- **配置扩展**: 新增 `RERANK_TOP_N`, `USE_HYBRID`, `USE_RERANKER`, `INCREMENTAL_INGEST` 等环境变量
- **向后兼容**: 各进阶能力默认可通过配置开关关闭，关闭时行为与当前 Naive RAG 一致
- **无破坏性 API 变更**: `query()` 返回结构不变；`ingest_documents()` 签名保持，内部行为增强
