## ADDED Requirements

### Requirement: Agent-driven multi-step retrieval

The system SHALL provide an Agent RAG mode where the LLM decides whether and how to invoke retrieval via a retriever tool.

#### Scenario: Agent mode with multi-hop question

- **WHEN** user runs agent mode with a question requiring multiple retrieval steps
- **THEN** the agent may invoke the retriever tool up to 3 times before producing a final answer

#### Scenario: Agent mode entry point

- **WHEN** user runs `python -m src.main --agent` or `steps/step10_agent_rag.py`
- **THEN** the system uses the Agent RAG pipeline instead of the fixed retrieve-then-generate chain

### Requirement: Agent mode preserves source visibility

The system SHALL display retrieved source documents used during the agent session.

#### Scenario: Show agent retrieval sources

- **WHEN** the agent invokes the retriever tool during a session
- **THEN** the system displays source filenames and chunk previews for retrieved documents
