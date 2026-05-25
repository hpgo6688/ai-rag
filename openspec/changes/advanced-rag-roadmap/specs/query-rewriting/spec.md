## ADDED Requirements

### Requirement: Multi-Query retrieval expansion

The system SHALL support optional Multi-Query rewriting where the LLM generates multiple search queries from the user's original question.

#### Scenario: Multi-Query enabled

- **WHEN** `USE_MULTI_QUERY=true` and a user submits a question
- **THEN** the system generates up to 3 variant queries, retrieves documents for each, merges and deduplicates results - before reranking or formatting context

#### Scenario: Multi-Query disabled

- **WHEN** `USE_MULTI_QUERY=false`
- **THEN** the system uses the original question for retrieval only

### Requirement: Optional HyDE query expansion

The system SHALL support optional HyDE (Hypothetical Document Embeddings) mode where the LLM generates a hypothetical answer used as the retrieval query.

#### Scenario: HyDE enabled

- **WHEN** `USE_HYDE=true` and a user submits a question
- **THEN** the system generates a hypothetical answer via LLM and uses it as the embedding query for vector retrieval
