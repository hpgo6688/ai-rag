## MODIFIED Requirements

### Requirement: Text chunking with configurable parameters

The system SHALL split loaded documents into chunks using format-appropriate splitters: MarkdownHeaderTextSplitter for `.md` files, RecursiveCharacterTextSplitter for other formats, with configurable chunk_size and chunk_overlap.

#### Scenario: Split long document

- **WHEN** a non-Markdown document exceeds 500 characters
- **THEN** the system splits it into multiple chunks with 50-character overlap between adjacent chunks

#### Scenario: Split Markdown by headers

- **WHEN** a Markdown document contains header sections
- **THEN** the system splits by header hierarchy first, then applies character splitting only for oversized sections

#### Scenario: Preserve metadata in chunks

- **WHEN** documents are split into chunks
- **THEN** each chunk retains the source file metadata and header metadata from the original document

### Requirement: Document ingestion pipeline

The system SHALL provide an ingestion function that loads documents from `data/`, splits them, embeds them, and persists to ChromaDB. By default it SHALL use incremental ingestion; full rebuild SHALL be available via `--full` flag.

#### Scenario: Incremental ingestion

- **WHEN** user runs ingestion without `--full` on an existing collection
- **THEN** only added, modified, or deleted files are processed

#### Scenario: Full ingestion rebuild

- **WHEN** user runs ingestion with `--full` flag
- **THEN** all supported files in `data/` are loaded, chunked, embedded, and stored in a fresh ChromaDB collection

#### Scenario: Re-ingestion replaces changed documents only

- **WHEN** incremental ingestion detects a modified file
- **THEN** the system removes old chunks for that source and inserts updated chunks without affecting other documents
