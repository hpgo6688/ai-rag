## MODIFIED Requirements

### Requirement: RAG chain with LCEL

The system SHALL build the RAG pipeline using LangChain LCEL, combining configurable retrieval (hybrid, rerank, query rewrite), prompt formatting, LLM invocation, and output parsing.

#### Scenario: Answer with context

- **WHEN** a user asks a question related to indexed documents
- **THEN** the system retrieves relevant chunks via the configured retrieval pipeline, passes them as context to DeepSeek, and returns an answer grounded in the retrieved content

#### Scenario: Answer without relevant context

- **WHEN** a user asks a question with no relevant indexed content
- **THEN** the system responds indicating it cannot find relevant information in the knowledge base

## ADDED Requirements

### Requirement: Extended step-by-step learning scripts

The system SHALL provide additional learning scripts under `steps/` for Phase 1–4 validation (step6 through step10).

#### Scenario: Step 6 - Reranker test

- **WHEN** user runs `steps/step6_test_reranker.py`
- **THEN** the script compares retrieval results with and without reranking for a sample query

#### Scenario: Step 7 - Hybrid retrieval test

- **WHEN** user runs `steps/step7_test_hybrid.py`
- **THEN** the script compares vector-only vs hybrid retrieval for a query containing exact keywords

#### Scenario: Step 8 - Evaluation run

- **WHEN** user runs `steps/step8_run_eval.py`
- **THEN** the script executes the evaluation dataset and prints Recall@K results

#### Scenario: Step 9 - Incremental ingestion test

- **WHEN** user runs `steps/step9_incremental_ingest.py`
- **THEN** the script demonstrates incremental add/modify/delete behavior without full rebuild

#### Scenario: Step 10 - Agent RAG test

- **WHEN** user runs `steps/step10_agent_rag.py`
- **THEN** the script runs a multi-hop demo question through Agent RAG and prints answer with sources

### Requirement: Agent mode CLI entry point

The system SHALL support `--agent` flag on `src/main.py` to switch between standard RAG and Agent RAG mode.

#### Scenario: Standard RAG mode default

- **WHEN** user runs `python -m src.main` without flags
- **THEN** the system uses the standard LCEL RAG chain

#### Scenario: Agent RAG mode

- **WHEN** user runs `python -m src.main --agent`
- **THEN** the system uses Agent RAG with retriever tool for multi-step retrieval
