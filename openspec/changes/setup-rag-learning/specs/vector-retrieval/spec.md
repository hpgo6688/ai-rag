## ADDED Requirements

### Requirement: Local embedding model initialization

The system SHALL initialize Qwen3-Embedding-0.6B via sentence-transformers (HuggingFaceEmbeddings) without requiring any cloud API key.

#### Scenario: First-time model download

- **WHEN** the embedding model is initialized for the first time
- **THEN** the system downloads the model from Hugging Face (or configured mirror) and loads it into memory

#### Scenario: Embedding single text

- **WHEN** a text string is passed to the embedding function
- **THEN** the system returns a vector of fixed dimension (512 for Qwen3-Embedding-0.6B)

### Requirement: ChromaDB vector store persistence

The system SHALL store document embeddings in ChromaDB with SQLite persistence at the path configured in `CHROMA_PERSIST_DIR` (default `./chroma_db`).

#### Scenario: Persist after ingestion

- **WHEN** documents are ingested into the vector store
- **THEN** embeddings are persisted to disk and survive process restart

#### Scenario: Load existing store

- **WHEN** the application starts and `chroma_db/` already exists
- **THEN** the system loads the existing collection without re-ingesting

### Requirement: Similarity search retrieval

The system SHALL retrieve the top-k most similar document chunks for a given query using vector similarity search.

#### Scenario: Retrieve relevant chunks

- **WHEN** a user query is submitted to the retriever with k=3
- **THEN** the system returns up to 3 document chunks ranked by cosine similarity

#### Scenario: No indexed documents

- **WHEN** similarity search is performed on an empty vector store
- **THEN** the system returns an empty result set with a warning log message
