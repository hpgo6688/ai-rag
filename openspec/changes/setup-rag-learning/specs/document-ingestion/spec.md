## ADDED Requirements

### Requirement: Multi-format document loading

The system SHALL load documents from the `data/` directory supporting TXT, Markdown, PDF, and DOCX formats using LangChain document loaders.

#### Scenario: Load TXT file

- **WHEN** a `.txt` file exists in `data/`
- **THEN** the system loads it and returns a list of LangChain Document objects with page_content and metadata (source filename)

#### Scenario: Load PDF file

- **WHEN** a `.pdf` file exists in `data/`
- **THEN** the system loads it using PyPDFLoader and returns Document objects per page

#### Scenario: Empty data directory

- **WHEN** the `data/` directory contains no supported files
- **THEN** the system raises a clear error indicating no documents found

### Requirement: Text chunking with configurable parameters

The system SHALL split loaded documents into chunks using RecursiveCharacterTextSplitter with default chunk_size=500 and chunk_overlap=50.

#### Scenario: Split long document

- **WHEN** a document exceeds 500 characters
- **THEN** the system splits it into multiple chunks with 50-character overlap between adjacent chunks

#### Scenario: Preserve metadata in chunks

- **WHEN** documents are split into chunks
- **THEN** each chunk retains the source file metadata from the original document

### Requirement: Document ingestion pipeline

The system SHALL provide an ingestion function that loads documents from `data/`, splits them, embeds them, and persists to ChromaDB in a single call.

#### Scenario: Full ingestion

- **WHEN** user runs the ingestion script or calls the ingest function
- **THEN** all supported files in `data/` are loaded, chunked, embedded, and stored in ChromaDB at the configured persist directory

#### Scenario: Re-ingestion replaces collection

- **WHEN** ingestion is run on an existing ChromaDB collection
- **THEN** the system rebuilds the collection with fresh document chunks
