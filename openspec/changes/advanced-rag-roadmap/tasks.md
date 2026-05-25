## 1. Configuration & Dependencies

- [x] 1.1 Add `rank_bm25` to `requirements.txt`
- [x] 1.2 Extend `src/config.py` with `USE_RERANKER`, `RERANK_TOP_N`, `USE_HYBRID`, `USE_MULTI_QUERY`, `USE_HYDE`, `INCREMENTAL_INGEST`, `RERANKER_MODEL`
- [x] 1.3 Update `.env.example` with new configuration variables and defaults
- [x] 1.4 Update `.gitignore` to exclude `chroma_db/bm25_index.json` and `chroma_db/ingest_manifest.json` if needed

## 2. Phase 1 — Reranker Retrieval

- [x] 2.1 Implement `src/reranker.py` — load Qwen3-Reranker-0.6B CrossEncoder, expose `rerank(query, documents, top_n)` function
- [x] 2.2 Update `src/vector_store.py` — add `retrieve_with_rerank(query, k)` that recalls `RERANK_TOP_N` then reranks
- [x] 2.3 Update `src/rag_chain.py` — integrate reranker into retrieval path when `USE_RERANKER=true`
- [x] 2.4 Create `steps/step6_test_reranker.py` — compare top-k results with and without reranking

## 3. Phase 1 — Hybrid Retrieval

- [x] 3.1 Implement `src/hybrid_retriever.py` — BM25Retriever + vector retriever via EnsembleRetriever
- [x] 3.2 Add BM25 index build/load/save logic in `src/vector_store.py`, persist to `chroma_db/bm25_index.json`
- [x] 3.3 Update `get_retriever()` to return hybrid retriever when `USE_HYBRID=true`
- [x] 3.4 Create `steps/step7_test_hybrid.py` — compare vector-only vs hybrid for keyword-heavy query

## 4. Phase 2 — RAG Evaluation

- [ ] 4.1 Create `eval/questions.json` with at least 10 evaluation entries based on `data/` documents
- [ ] 4.2 Implement `eval/run_eval.py` — compute Recall@K per question and aggregate score
- [ ] 4.3 Create `steps/step8_run_eval.py` — wrapper script calling eval runner with current config
- [ ] 4.4 Add eval usage section to README (how to run baseline vs optimized comparison)

## 5. Phase 3 — Incremental Ingestion

- [ ] 5.1 Implement ingest manifest (`chroma_db/ingest_manifest.json`) with file path → SHA256 mapping
- [ ] 5.2 Refactor `ingest_documents()` — detect new/modified/deleted files, delete by `source` metadata, add new chunks
- [ ] 5.3 Add `--full` CLI flag to `steps/step3_ingest_docs.py` for full rebuild fallback
- [ ] 5.4 Sync BM25 index update on incremental ingestion
- [ ] 5.5 Create `steps/step9_incremental_ingest.py` — demo add/modify/delete without full rebuild

## 6. Phase 3 — Structured Chunking

- [ ] 6.1 Extend `src/splitter.py` — MarkdownHeaderTextSplitter for `.md`, secondary RecursiveCharacterTextSplitter for oversized sections
- [ ] 6.2 Preserve header metadata (`Header 1`, `Header 2`, `Header 3`) in chunk metadata
- [ ] 6.3 Add sample Markdown document to `data/` for testing structured chunking

## 7. Phase 4 — Query Rewriting

- [ ] 7.1 Implement `src/query_rewrite.py` — Multi-Query generation via DeepSeek (3 variant queries)
- [ ] 7.2 Add optional HyDE mode — generate hypothetical answer as retrieval query
- [ ] 7.3 Integrate query rewriting into `src/rag_chain.py` before retrieval when enabled
- [ ] 7.4 Add deduplication utility for merged multi-query results

## 8. Phase 4 — Agent RAG

- [ ] 8.1 Implement `src/agent_rag.py` — retriever tool + ReAct agent with DeepSeek, max_iterations=3
- [ ] 8.2 Update `src/main.py` — add `--agent` flag to switch between standard and agent mode
- [ ] 8.3 Create `steps/step10_agent_rag.py` — fixed multi-hop demo question with source display

## 9. Documentation

- [ ] 9.1 Update README learning path (step1→step10) with Phase 1–4 descriptions
- [ ] 9.2 Document all new env variables, feature flags, and recommended learning order
- [ ] 9.3 Add architecture diagram or section explaining retrieval pipeline (vector → hybrid → rerank → query rewrite)
