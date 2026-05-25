## Context

项目已完成 Naive RAG 基础链路（`setup-rag-learning`）：DeepSeek LLM + Qwen3-Embedding + ChromaDB + LCEL RAG 链。当前检索为纯向量 Top-K（`k=3`），分块为固定 `RecursiveCharacterTextSplitter`（500/50），入库每次全量 `rmtree` 重建。

用户希望分四个阶段引入生产级 RAG 能力，同时保持学习项目的可读性和各阶段可独立验证。约束不变：Python >= 3.10、LangChain LCEL、API Key 不硬编码、Embedding/Reranker 本地运行。

## Goals / Non-Goals

**Goals:**

- Phase 1：显著提升检索相关性（Reranker + 混合检索），可通过配置开关回退到 Naive 模式
- Phase 2：建立可重复的评估基线，量化每次优化的 Recall@K
- Phase 3：入库支持增量更新与 Markdown 结构化分块，降低维护成本
- Phase 4：支持 Multi-Query 查询改写与 Agent 多轮检索，覆盖复杂多跳问题
- 每阶段提供独立 step 脚本验证，README 更新学习路径

**Non-Goals:**

- Graph RAG / 知识图谱（概念了解，不在本变更范围）
- Web UI、REST API 服务化
- LangSmith / RAGAS 深度集成（评估先用轻量自研脚本）
- 复杂 PDF 版面解析（unstructured 重型依赖）
- Docker 部署、分布式向量库（Milvus 等）
- 生产级监控、限流、多租户

## Decisions

### 1. 分阶段实施，配置开关控制

**选择**: 每个进阶能力通过 `config.py` 环境变量开关（如 `USE_RERANKER=true`），默认 Phase 1 开启 Reranker，其余默认关闭  
**理由**: 学习项目需能对比「开/关」效果；避免一次改动过大难以调试  
**备选**: 全部硬编码开启 — 初学者无法感知每层的贡献

### 2. Reranker：Qwen3-Reranker-0.6B via CrossEncoder

**选择**: `sentence_transformers.CrossEncoder("Qwen/Qwen3-Reranker-0.6B")`  
**理由**: 与现有 Qwen3-Embedding 同生态，轻量、中文友好，HF 镜像可复用  
**流程**: 向量召回 `RERANK_TOP_N=20` → CrossEncoder 打分 → 取 Top-K  
**备选**: Cohere Rerank API — 需额外 API，不符合约束

### 3. 混合检索：BM25 + 向量 EnsembleRetriever

**选择**: LangChain `BM25Retriever` + 现有 Chroma retriever，经 `EnsembleRetriever` 合并（权重各 0.5）  
**理由**: 实现简单，对专有名词/错误码检索改善明显  
**BM25 索引**: 入库时同步构建内存 BM25 索引，持久化 chunk 文本到 `chroma_db/bm25_index.json`  
**备选**: Chroma 原生 hybrid — 版本/API 支持不稳定，BM25 更可控

### 4. 评估：轻量 JSON 评估集 + Recall@K 脚本

**选择**: `eval/questions.json` + `eval/run_eval.py`，输出 Recall@K 和检索结果对比  
**理由**: 无额外依赖，10 条手写 QA 足够学习调参；后续可接 RAGAS  
**指标**: 主要 Recall@K（expected_sources 是否出现在 Top-K）

### 5. 增量入库：文件 hash + source 级 delete/add

**选择**:  
- 入库前扫描 `data/`，计算每个文件的 SHA256  
- 与 `chroma_db/ingest_manifest.json` 对比，识别 new/modified/deleted  
- modified/deleted: `collection.delete(where={"source": filename})` 后重新 add  
- new: 直接 add  
**理由**: Chroma 支持 metadata filter delete，无需 rmtree  
**全量重建**: 保留 `--full` CLI  flag 用于调试

### 6. 结构化分块：MarkdownHeaderTextSplitter + 二次切分

**选择**: Markdown 文件先按 `# / ## / ###` 切分，过长 section 再用 `RecursiveCharacterTextSplitter` 二次切  
**理由**: 保留标题上下文在 chunk metadata（`Header 1`, `Header 2`）  
**非 Markdown**: 保持现有 RecursiveCharacterTextSplitter

### 7. 查询改写：Multi-Query（默认），HyDE 可选

**选择**: Phase 4 先实现 Multi-Query（DeepSeek 生成 3 个检索 query，合并去重）  
**HyDE**: 通过 `USE_HYDE=true` 可选开启  
**理由**: Multi-Query 更直观、调试更容易；HyDE 作为进阶对比

### 8. Agent RAG：LangChain retriever tool + ReAct Agent

**选择**: `create_retriever_tool` 包装现有 retriever，`create_react_agent` + DeepSeek  
**入口**: 新模块 `src/agent_rag.py`，`main.py` 通过 `--agent` flag 切换  
**理由**: 与现有 LCEL 链并存，不破坏 `query()` 接口

### 9. 模块划分

```
src/
├── reranker.py          # CrossEncoder 精排
├── hybrid_retriever.py  # BM25 + Vector Ensemble
├── query_rewrite.py     # Multi-Query / HyDE
├── agent_rag.py         # Agent 模式
├── splitter.py          # 扩展 Markdown 分块
├── vector_store.py      # 增量入库 + 混合 retriever 工厂
├── rag_chain.py         # 集成 rerank + query rewrite
└── config.py            # 新配置项

eval/
├── questions.json
└── run_eval.py

steps/
├── step6_test_reranker.py
├── step7_test_hybrid.py
├── step8_run_eval.py
├── step9_incremental_ingest.py
└── step10_agent_rag.py
```

## Risks / Trade-offs

| 风险 | 缓解 |
|------|------|
| Reranker 增加延迟（CrossEncoder 逐对打分） | 仅对 Top-20 精排；可通过 `USE_RERANKER=false` 关闭 |
| BM25 索引与 Chroma 不同步 | 增量入库时同步更新 BM25 索引文件 |
| 增量入库 manifest 损坏 | 提供 `--full` 全量重建兜底 |
| Multi-Query 增加 LLM 调用成本 | 默认关闭；文档说明 token 开销 |
| Agent 模式不稳定/幻觉 tool call | 限制 max_iterations=3；保留标准 RAG 为默认 |
| Qwen3-Reranker 首次下载慢 | 复用 HF_ENDPOINT 镜像配置 |

## Migration Plan

1. **Phase 1** — 新增 `reranker.py`、`hybrid_retriever.py`，改 `vector_store.get_retriever()` 和 `rag_chain.py`；默认开启 Reranker
2. **Phase 2** — 新增 `eval/`，不影响现有流程
3. **Phase 3** — 改 `splitter.py`、`vector_store.ingest_documents()`；首次运行自动从全量重建迁移到 manifest 模式
4. **Phase 4** — 新增 `query_rewrite.py`、`agent_rag.py`；`main.py` 加 `--agent` 可选入口
5. **回滚**: 所有能力可通过 env 开关关闭，行为回退到 Naive RAG

## Open Questions

- BM25 索引持久化格式：JSON 存 chunk 文本 + metadata，启动时加载到内存（文档量大时需评估，学习项目可接受）
- Agent 模式是否在 step10 用固定 demo 问题而非交互式（建议固定 demo，降低调试难度）
