## ADDED Requirements

### Requirement: BM25 and vector hybrid retrieval

The system SHALL support optional hybrid retrieval combining BM25 keyword search and vector similarity search via EnsembleRetriever.

#### Scenario: Hybrid retrieval enabled

- **WHEN** `USE_HYBRID=true` and a query is submitted
- **THEN** the system merges results from BM25 and vector retrievers with equal weight and deduplicates before returning

#### Scenario: Hybrid retrieval disabled

- **WHEN** `USE_HYBRID=false`
- **THEN** the system uses vector retrieval only

### Requirement: BM25 index synchronized with ingestion

The system SHALL rebuild or update the BM25 index whenever documents are ingested.

#### Scenario: BM25 index after ingestion

- **WHEN** document ingestion completes successfully
- **THEN** the BM25 index reflects all current chunks and is persisted for reload on next startup
