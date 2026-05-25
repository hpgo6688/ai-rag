## ADDED Requirements

### Requirement: DeepSeek LLM integration

The system SHALL use DeepSeek API as the sole cloud LLM via OpenAI-compatible interface (langchain-openai ChatOpenAI), configured through environment variables.

#### Scenario: Successful API call

- **WHEN** a prompt is sent to the LLM with valid DEEPSEEK_API_KEY configured
- **THEN** the system returns a text response from DeepSeek

#### Scenario: Missing API key

- **WHEN** DEEPSEEK_API_KEY is not set in `.env`
- **THEN** the system raises a clear configuration error before making any API call

### Requirement: RAG chain with LCEL

The system SHALL build the RAG pipeline using LangChain LCEL (LangChain Expression Language), combining retrieval, prompt formatting, LLM invocation, and output parsing.

#### Scenario: Answer with context

- **WHEN** a user asks a question related to indexed documents
- **THEN** the system retrieves relevant chunks, passes them as context to DeepSeek, and returns an answer grounded in the retrieved content

#### Scenario: Answer without relevant context

- **WHEN** a user asks a question with no relevant indexed content
- **THEN** the system responds indicating it cannot find relevant information in the knowledge base

### Requirement: Source citation in responses

The system SHALL display source document references alongside the generated answer.

#### Scenario: Show source files

- **WHEN** a RAG answer is generated using retrieved chunks
- **THEN** the response includes the source filenames and relevant chunk excerpts used as context

### Requirement: Step-by-step learning scripts

The system SHALL provide five independent scripts under `steps/` for progressive learning validation.

#### Scenario: Step 1 - API test

- **WHEN** user runs `steps/step1_test_deepseek.py`
- **THEN** the script sends a test prompt to DeepSeek and prints the response, confirming API connectivity

#### Scenario: Step 2 - Embedding test

- **WHEN** user runs `steps/step2_test_embedding.py`
- **THEN** the script embeds two sample sentences, computes similarity, and prints scores demonstrating embedding works

#### Scenario: Step 3 - Document ingestion

- **WHEN** user runs `steps/step3_ingest_docs.py`
- **THEN** the script ingests documents from `data/` into ChromaDB and prints chunk count

#### Scenario: Step 4 - Retrieval test

- **WHEN** user runs `steps/step4_test_retrieval.py`
- **THEN** the script queries the vector store with a sample question and prints top-k retrieved chunks

#### Scenario: Step 5 - Full RAG

- **WHEN** user runs `steps/step5_rag_qa.py`
- **THEN** the script performs a complete RAG query and prints answer with source citations

### Requirement: Interactive CLI entry point

The system SHALL provide an interactive command-line interface via `src/main.py` for continuous Q&A against indexed documents.

#### Scenario: Interactive session

- **WHEN** user runs `python -m src.main`
- **THEN** the system enters a loop accepting user questions, returning RAG answers with sources until user exits
