## ADDED Requirements

### Requirement: Evaluation dataset for retrieval quality

The system SHALL provide an evaluation dataset at `eval/questions.json` with questions, expected source files, and optional expected answer keywords.

#### Scenario: Valid evaluation entry

- **WHEN** an evaluation entry contains `question`, `expected_sources`, and optional `expected_answer_contains`
- **THEN** the evaluation runner can load and execute it without manual configuration

### Requirement: Recall at K metric script

The system SHALL provide `eval/run_eval.py` that computes Recall@K for each question against the current retrieval configuration.

#### Scenario: Run evaluation with indexed documents

- **WHEN** user runs `python eval/run_eval.py` with a non-empty vector store
- **THEN** the script prints per-question Recall@K results and an aggregate score

#### Scenario: Compare retrieval strategies

- **WHEN** user runs evaluation with different config (e.g., reranker on vs off)
- **THEN** the script output allows side-by-side comparison of Recall@K scores
