## MODIFIED Requirements

### Requirement: Similarity search retrieval

The system SHALL retrieve document chunks for a given query using a configurable retrieval pipeline: vector similarity search, optional hybrid BM25+vector merge, and optional Cross-Encoder reranking.

#### Scenario: Retrieve relevant chunks with default config

- **WHEN** a user query is submitted to the retriever with k=3 and default Phase 1 config (reranker enabled)
- **THEN** the system returns up to 3 document chunks ranked by reranked relevance score

#### Scenario: Retrieve with reranker disabled

- **WHEN** `USE_RERANKER=false` and a query is submitted with k=3
- **THEN** the system returns up to 3 document chunks ranked by cosine similarity only

#### Scenario: No indexed documents

- **WHEN** similarity search is performed on an empty vector store
- **THEN** the system returns an empty result set with a warning log message
