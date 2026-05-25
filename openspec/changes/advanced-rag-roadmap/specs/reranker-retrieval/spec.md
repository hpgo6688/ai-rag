## ADDED Requirements

### Requirement: Cross-Encoder reranking after vector recall

The system SHALL support optional reranking using Qwen3-Reranker-0.6B (CrossEncoder) after initial vector similarity recall.

#### Scenario: Rerank enabled with coarse recall

- **WHEN** `USE_RERANKER=true` and a query is submitted
- **THEN** the system retrieves `RERANK_TOP_N` candidates via vector search, reranks them with CrossEncoder, and returns the top `RETRIEVAL_K` results

#### Scenario: Rerank disabled

- **WHEN** `USE_RERANKER=false` and a query is submitted
- **THEN** the system returns top `RETRIEVAL_K` results from vector search only, matching Naive RAG behavior

#### Scenario: First-time reranker model download

- **WHEN** the reranker is initialized for the first time
- **THEN** the system downloads Qwen3-Reranker-0.6B from Hugging Face (or configured mirror) and loads it into memory
