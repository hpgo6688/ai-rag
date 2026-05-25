## ADDED Requirements

### Requirement: Incremental document ingestion by file change detection

The system SHALL detect added, modified, and deleted files in `data/` using file hash comparison against a persisted ingest manifest, and only re-process changed files.

#### Scenario: New file added

- **WHEN** a new supported file is added to `data/` and incremental ingestion runs
- **THEN** only the new file is loaded, chunked, embedded, and added to ChromaDB

#### Scenario: Existing file modified

- **WHEN** an existing file's content changes and incremental ingestion runs
- **THEN** the system deletes all chunks with matching `source` metadata and re-ingests the updated file

#### Scenario: File deleted from data directory

- **WHEN** a previously indexed file is removed from `data/` and incremental ingestion runs
- **THEN** the system deletes all chunks with matching `source` metadata from ChromaDB

### Requirement: Full rebuild fallback

The system SHALL support a full rebuild mode that clears the entire collection and re-ingests all files.

#### Scenario: Full rebuild requested

- **WHEN** user runs ingestion with `--full` flag
- **THEN** the system clears the vector store and manifest, then ingests all files from scratch
